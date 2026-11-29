"""The game's .ARC archives and .CMP compression (decoder = the program's own at $800FECD8, read 2026-11-29).

  python -X utf8 -I tools/cmp.py list  ARC...                list entries (name, packed and unpacked size)
  python -X utf8 -I tools/cmp.py unpack ARC OUTDIR           every entry unpacked (TIM pictures etc.)
  python -X utf8 -I tools/cmp.py test  ARC...                unpack + pack again + unpack: must be identical

ARC: entries one after another: u32 packed size, u8 padding count (0-3: zero bytes after the data so the
next entry starts on 4 bytes), 15-byte name (zero-filled), data. A zero size word (or the end) ends the file.

CMP: a byte stream, destination-only back-references.
  00-7F            that byte
  80 + n (n 0-15)  extended command n:
     0 cnt8 v        fill        1 cnt16 v      fill        2 cnt32 v      fill
     3 cnt8 a b      ab x cnt    4 cnt16 a b    ab x cnt    5 cnt32 a b    ab x cnt
     6 len8 rep8 p   pattern p (len bytes) x rep       7 len8 rep16 p     8 len8 rep32 p
     9 cnt8 off8     copy cnt bytes from (out - off)   10 cnt8 off16      11 cnt16 off16
    12 cnt8 data     literal     13 cnt16 data  literal     14 cnt32 data  literal
    15               end of data
  90 + n           one byte n*17 (nibble doubled, e.g. 9F -> FF)
  A0 + n off8      copy n bytes from (out - off)
  B0 + n off16     copy n bytes from (out - off)
  C0 + n v         fill n bytes of v
  D0 + n cnt8      fill cnt bytes of n*17
  E0 + n cnt16     fill cnt bytes of n*17
  F0 + n data      n literal bytes
The program refuses output past $800DFFFF (buffer limit; the destination address decides the room).
"""
import os
import struct
import sys


def decode(src, pos=0):
    out = bytearray()
    s = src

    def u(k):
        nonlocal pos
        v = int.from_bytes(s[pos:pos + k], "little")
        pos += k
        return v

    def copy(cnt, off):
        start = len(out) - off
        for i in range(cnt):            # byte by byte: overlapping copies repeat, as in the game
            out.append(out[start + i])

    while True:
        b = u(1)
        if b < 0x80:
            out.append(b)
            continue
        t, n = b & 0x70, b & 0x0F
        if t == 0x00:
            if n in (0, 1, 2):
                cnt = u((1, 2, 4)[n]); v = u(1); out += bytes((v,)) * cnt
            elif n in (3, 4, 5):
                cnt = u((1, 2, 4)[n - 3]); a = u(1); c = u(1); out += bytes((a, c)) * cnt
            elif n in (6, 7, 8):
                ln = u(1); rep = u((1, 2, 4)[n - 6]); p = s[pos:pos + ln]; pos += ln; out += p * rep
            elif n in (9, 10, 11):
                cnt = u(2 if n == 11 else 1); off = u(1 if n == 9 else 2); copy(cnt, off)
            elif n in (12, 13, 14):
                cnt = u((1, 2, 4)[n - 12]); out += s[pos:pos + cnt]; pos += cnt
            else:
                return bytes(out), pos
        elif t == 0x10:
            out.append(n * 17)
        elif t == 0x20:
            copy(n, u(1))
        elif t == 0x30:
            copy(n, u(2))
        elif t == 0x40:
            out += bytes((u(1),)) * n
        elif t == 0x50:
            out += bytes((n * 17,)) * u(1)
        elif t == 0x60:
            out += bytes((n * 17,)) * u(2)
        else:
            out += s[pos:pos + n]; pos += n


def encode(data):
    """Greedy LZ: back-references (up to 65535 bytes back, length up to 65535), fills, literals.
    Output decodes exactly to `data` (checked by the caller with decode)."""
    data = bytes(data)
    n = len(data)
    out = bytearray()
    lit = bytearray()
    heads = {}
    WINDOW, MAXLEN, CHAIN = 0xFFFF, 0xFFFF, 48

    def flush():
        i = 0
        while i < len(lit):
            k = min(len(lit) - i, 0xFFFF)
            chunk = lit[i:i + k]
            if k == 1 and chunk[0] < 0x80:
                out.append(chunk[0])
            elif k <= 15:
                out.append(0xF0 + k); out.extend(chunk)
            elif k <= 255:
                out.extend(bytes((0x8C, k)) + chunk)
            else:
                out.extend(bytes((0x8D,)) + struct.pack("<H", k) + chunk)
            i += k
        lit.clear()

    def add_literal(b):
        lit.append(b)

    i = 0
    while i < n:
        # fill (run of one byte)
        run = 1
        while i + run < n and data[i + run] == data[i] and run < 0xFFFF:
            run += 1
        # back-reference
        best_len, best_off = 0, 0
        if i + 3 <= n:
            key = data[i:i + 3]
            cands = heads.get(key, ())
            for j in reversed(cands[-CHAIN:]):
                off = i - j
                if off > WINDOW:
                    break
                ln = 3
                lim = min(MAXLEN, n - i)
                while ln < lim and data[j + ln] == data[i + ln]:
                    ln += 1
                if ln > best_len:
                    best_len, best_off = ln, off
                    if ln == lim:
                        break
        if run >= 3 and run >= best_len:
            flush()
            v = data[i]
            if v % 17 == 0 and run > 15:
                out += bytes((0xD0 + v // 17, run)) if run <= 255 else bytes((0xE0 + v // 17,)) + struct.pack("<H", run)
            elif run <= 15:
                out += bytes((0xC0 + run, v))
            elif run <= 255:
                out += bytes((0x80, run, v))
            else:
                out += bytes((0x81,)) + struct.pack("<H", run) + bytes((v,))
            step = run
        elif best_len >= 3:
            flush()
            ln, off = best_len, best_off
            if ln <= 15 and off <= 255:
                out += bytes((0xA0 + ln, off))
            elif ln <= 15:
                out += bytes((0xB0 + ln,)) + struct.pack("<H", off)
            elif ln <= 255 and off <= 255:
                out += bytes((0x89, ln, off))
            elif ln <= 255:
                out += bytes((0x8A, ln)) + struct.pack("<H", off)
            else:
                out += bytes((0x8B,)) + struct.pack("<HH", ln, off)
            step = ln
        else:
            b = data[i]
            if b >= 0x80 and b % 17 == 0 and not lit:
                out.append(0x90 + b // 17)
            else:
                add_literal(b)
            step = 1
        for k in range(i, min(i + step, n - 2)):
            heads.setdefault(data[k:k + 3], []).append(k)
        i += step
    flush()
    out.append(0x8F)
    return bytes(out)


def read_arc(data):
    """[(name, packed bytes)]"""
    out, p = [], 0
    while p + 20 <= len(data):
        size = struct.unpack_from("<I", data, p)[0]
        if size == 0:
            break
        name = data[p + 5:p + 20].split(b"\0")[0].decode("ascii")
        out.append((name, data[p + 20:p + 20 + size]))
        p += 20 + size
        p = (p + 3) & ~3
    return out


def write_arc(entries):
    out = bytearray()
    for name, packed in entries:
        pad = -len(packed) % 4
        out += struct.pack("<IB", len(packed), pad) + name.encode("ascii").ljust(15, b"\0") + packed + b"\0" * pad
    return bytes(out)


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "list":
        for f in args:
            for name, packed in read_arc(open(f, "rb").read()):
                raw, used = decode(packed)
                print(f"{os.path.basename(f)} {name:15s} packed {len(packed):7d} (used {used:7d})  unpacked {len(raw):7d}  "
                      f"{raw[:8].hex(' ')}")
    elif cmd == "unpack":
        f, outdir = args
        os.makedirs(outdir, exist_ok=True)
        for name, packed in read_arc(open(f, "rb").read()):
            raw, _ = decode(packed)
            open(os.path.join(outdir, name.rsplit(".", 1)[0] + (".TIM" if raw[:4] == b"\x10\0\0\0" else ".BIN")),
                 "wb").write(raw)
    elif cmd == "test":
        for f in args:
            d = open(f, "rb").read()
            ents = read_arc(d)
            same = write_arc(ents) == d[:len(write_arc(ents))]
            ok = 0
            for name, packed in ents:
                raw, used = decode(packed)
                again = encode(raw)
                if decode(again)[0] == raw:
                    ok += 1
                else:
                    print("  MISMATCH", name)
                print(f"  {name:15s} {len(raw):7d} bytes: original {len(packed):7d} packed, ours {len(again):7d}")
            print(f"{f}: archive rewrite identical {same}; {ok}/{len(ents)} entries pack+unpack correctly")


if __name__ == "__main__":
    main()
