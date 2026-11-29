"""Debug the game in DuckStation through its GDB server (PCSX-Redux stalls on this game's loading, 2026-11-29).

As a library:
    with ds_gdb.Session(disc=None, port=2345) as g:   # starts DuckStation (window), connects, game paused
        g.cont(seconds=30)                             # run 30 s (then pause)
        g.bp(0x80123456); hit = g.cont(seconds=60)     # run until the breakpoint (or timeout): registers or None
        g.read(0x80100000, 64); g.write(addr, bytes); g.dump("captures/x/ram.bin")   # 2 MB main memory
        g.keys("Return")                               # press keys in the window (tools/ds_keys.ps1 names)
Registers: dict with r0..r31 names (zero, at, v0 ... ra), sr, lo, hi, bad, cause, pc.

The shared settings.ini (..\\..\\Space Griffon\\tools\\ext\\duckstation) gets [Debug] EnableGDBServer for this run
only and is restored as soon as DuckStation has started. Uses the Japanese BIOS setting already in that ini.
"""
import os
import socket
import struct
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

NAMES = ("zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra "
         "sr lo hi bad cause pc").split()
INI = os.path.join(paths.EXT, "duckstation", "settings.ini")


class Session:
    def __init__(self, disc=None, port=2345, state=None):
        self.disc = os.path.abspath(disc or paths.DISC)
        self.port = port
        self.state = state

    # --- launching -------------------------------------------------------------------------------------
    def __enter__(self):
        backup = open(INI, "rb").read()
        try:
            with open(INI, "wb") as f:   # binary: keep the file's own line endings
                f.write(backup.rstrip() + b"\r\n\r\n[Debug]\r\nEnableGDBServer = true\r\nGDBServerPort = %d\r\n" % self.port)
            args = [paths.DUCKSTATION, "-batch"]
            if self.state:
                args += ["-statefile", os.path.abspath(self.state)]
            self.proc = subprocess.Popen(args + ["--", self.disc])
            deadline = time.time() + 30
            while True:
                try:
                    self.s = socket.create_connection(("127.0.0.1", self.port), timeout=2)
                    break
                except OSError:
                    if time.time() > deadline:
                        raise
                    time.sleep(0.3)
        finally:
            time.sleep(1)
            with open(INI, "wb") as f:
                f.write(backup)
        self.s.settimeout(None)
        self.buf = b""
        self.interrupt()
        return self

    def __exit__(self, *exc):
        try:
            self.s.close()
        finally:
            self.proc.terminate()
            try:
                self.proc.wait(20)
            except subprocess.TimeoutExpired:
                self.proc.kill()

    # --- GDB remote protocol ---------------------------------------------------------------------------
    def _send(self, body):
        pkt = b"$" + body + b"#%02x" % (sum(body) & 0xFF)
        self.s.sendall(pkt)

    def _recv(self, timeout=None):
        self.s.settimeout(timeout)
        try:
            while True:
                i = self.buf.find(b"$")
                j = self.buf.find(b"#", i + 1) if i >= 0 else -1
                if i >= 0 and j >= 0 and len(self.buf) >= j + 3:
                    body = self.buf[i + 1:j]
                    self.buf = self.buf[j + 3:]
                    self.s.sendall(b"+")
                    return body
                chunk = self.s.recv(65536)
                if not chunk:
                    raise ConnectionError("DuckStation closed the connection")
                self.buf += chunk
        finally:
            self.s.settimeout(None)

    def cmd(self, body, timeout=10):
        self._send(body.encode() if isinstance(body, str) else body)
        return self._recv(timeout)

    def interrupt(self):
        self.s.sendall(b"\x03")
        try:
            return self._recv(5)
        except socket.timeout:
            return None

    def regs(self):
        txt = self.cmd("g").decode()
        r = bytes.fromhex("".join(c if c in "0123456789abcdefABCDEF" else "0" for c in txt))  # 'xx' = unknown
        vals = struct.unpack_from("<%dI" % (len(r) // 4), r)
        return dict(zip(NAMES, vals))

    def read(self, addr, n):
        out = b""
        while len(out) < n:
            k = min(0x800, n - len(out))
            out += bytes.fromhex(self.cmd("m%x,%x" % (addr + len(out), k)).decode())
        return out

    def write(self, addr, data):
        for o in range(0, len(data), 0x400):
            part = data[o:o + 0x400]
            assert self.cmd("M%x,%x:%s" % (addr + o, len(part), part.hex())) == b"OK"

    def dump(self, path, base=0x80000000, size=0x200000):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        data = self.read(base, size)
        open(path, "wb").write(data)
        return data

    def bp(self, addr, kind=0):
        """kind 0 = execute; 2/3/4 = write/read/access watchpoints (if DuckStation supports them)."""
        return self.cmd("Z%d,%x,4" % (kind, addr))

    def unbp(self, addr, kind=0):
        return self.cmd("z%d,%x,4" % (kind, addr))

    def cont(self, seconds=None):
        """Run. Returns the registers when a breakpoint stops the game, or None after `seconds` (then paused)."""
        self._send(b"c")
        try:
            self._recv(seconds)
        except socket.timeout:
            self.interrupt()
            return None
        return self.regs()

    def step(self):
        self._send(b"s")
        self._recv(5)
        return self.regs()

    def keys(self, *names, hold_ms=150):
        """Press keys (game running). Pause/continue around it is up to the caller."""
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        os.path.join(paths.ROOT, "tools", "ds_keys.ps1"), "-ProcessId", str(self.proc.pid),
                        "-HoldMs", str(hold_ms), "-Keys", ",".join(names)], capture_output=True)

    def run_keys(self, plan):
        """plan: list of (seconds_to_run, key or None). Runs the game, pressing keys in between."""
        for secs, key in plan:
            self._send(b"c")
            if key:
                time.sleep(0.2)
                self.keys(key)
            try:
                self._recv(secs)
                return self.regs()           # stopped at a breakpoint
            except socket.timeout:
                self.interrupt()
        return None


def fmt(r):
    return " ".join("%s=%08x" % (k, r[k]) for k in ("pc", "ra", "a0", "a1", "a2", "a3", "v0", "v1",
                                                    "s0", "s1", "s2", "s3", "sp"))


if __name__ == "__main__":
    # quick self-test: run 40 s, print registers, dump memory
    with Session() as g:
        print(fmt(g.regs()))
        g.cont(40)
        print(fmt(g.regs()))
        g.dump(os.path.join(paths.ROOT, "captures", "gdbtest", "ram.bin"))
        print("ok")
