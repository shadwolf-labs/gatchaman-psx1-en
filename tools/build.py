"""Build a translated test disc: script/en/*.json -> program text -> test_NAME/Gatchaman_NAME.cue

  python -X utf8 tools/build.py NAME [--release] [--jump SCENE]     (no -I: the picture tools use Pillow/numpy)

- Story boxes are word-wrapped with the game's own letter widths (font ARAKAWA, table built at $801EDC48):
  WRAP pixels per line, at most LINES lines (checked on screen, NOTES.md). Every box ends with a new line,
  as the Japanese does.
- Strings are laid out in the original text blocks (story block, memory-card block); identical strings are
  stored once. Pointers in the scene table / memory-card table are changed. Story text that does not fit its
  block continues in the memory-card block; if both are full the build stops (nothing is written past a block).
- --jump SCENE (test discs only): see tools/jump.py.
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import script
import build_disc

WRAP = 224          # pixels per line (the Japanese lines are 14 x 16 px)
MAXBYTES = 36       # bytes per line: the game breaks a line after 36 bytes (ruler test test_t3, 2026-11-29)
LINES = 4           # lines per box (Japanese: 3 lines of 16 px; English lines are 10 px apart)

# advance (pixels) of ASCII 0x20..0x7E in the game's font (table entry +8, read from memory 2026-11-29)
ADV = [4, 3, 6, 10, 6, 13, 9, 3, 5, 5, 6, 6, 3, 4, 3, 6,
       7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 3, 3, 6, 6, 6, 6,
       11, 7, 7, 7, 8, 6, 6, 8, 8, 3, 5, 7, 6, 11, 7, 9,
       7, 9, 7, 6, 6, 8, 7, 10, 6, 6, 7, 5, 6, 5, 6, 7,
       4, 7, 7, 6, 7, 7, 5, 7, 7, 3, 3, 6, 3, 11, 7, 7,
       7, 7, 5, 5, 4, 7, 5, 9, 6, 7, 6, 5, 3, 5, 7]


def width(s):
    w = 0
    for ch in s:
        if ch == "\t":
            w = (w + 0x11) & ~0xF
        elif " " <= ch <= "~":
            w += ADV[ord(ch) - 0x20]
        else:
            w += 16                       # a Shift-JIS character (16 px cell)
    return w


def wrap(text, limit=WRAP):
    out = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            cand = word if not line else line + " " + word
            if (width(cand) <= limit and len(cand.encode("cp932")) <= MAXBYTES) or not line:
                line = cand
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


def encode(s):
    """English text -> bytes (ASCII, or Shift-JIS for full-width characters)."""
    b = s.encode("cp932")
    i = 0
    while i < len(b):                     # check: every byte >= 0x80 is part of a valid 2-byte character
        if b[i] >= 0x80:
            i += 2
        else:
            i += 1
    return b


# A tab moves to the next 16-pixel column (x = (x + 17) & ~15) in 1 byte, where a full-width space takes 2.
YESNO = "\t" * 11 + "Yes\t\t\tNo"      # Yes at x 176 (like はい), No at x 240 (like いいえ)
EXIT = "\t" * 11 + "Press × to exit"   # × = the Shift-JIS character, as in the Japanese


def system_text(s):
    """Memory-card texts: the game moves down 16 px after a line that holds a Shift-JIS character, 10 px after an
    ASCII-only line; these screens are laid out for 16 px (Japanese), so every line that ends with a new line
    gets an invisible full-width space at its end."""
    s = s.replace("{YESNO}", YESNO).replace("{EXIT}", EXIT)
    lines = s.split("\n")
    return "\n".join([ln + "　" if ln else ln for ln in lines[:-1]] + lines[-1:])


class Block:
    def __init__(self, name, lo, hi):
        self.name, self.lo, self.hi, self.pos, self.data, self.where = name, lo, hi, lo, bytearray(), {}

    def put(self, b, spill=None):
        if b in self.where:
            return self.where[b]
        if spill is not None and b in spill.where:
            return spill.where[b]
        a = self.pos
        if a + len(b) + 1 > self.hi:
            if spill is not None:          # the rest goes into the other block (same program, always loaded)
                return spill.put(b)
            raise SystemExit(f"{self.name} block full: {a + len(b) + 1 - self.lo} > {self.hi - self.lo} bytes")
        self.data += b + b"\0"
        self.where[b] = a
        self.pos += len(b) + 1
        return a

    def write(self, d):
        o = self.lo - script.BASE
        d[o:self.hi - script.BASE] = bytes(self.data).ljust(self.hi - self.lo, b"\0")


def load(name):
    p = os.path.join(paths.ROOT, "script", "en", name)
    return {k: v for k, v in json.load(open(p, encoding="utf-8")).items() if not k.startswith("_")}


def translate(d, report=print):
    """Put every English text into the program image d (bytearray). Returns a list of problems."""
    story, system = load("story.json"), load("system.json")
    problems = []
    sb = Block("story", *script.STORY_BLOCK)
    mb = Block("memory card", *script.MC_BLOCK)
    done = 0
    order = sorted(script.items(d), key=lambda it: it[1] == "story")   # memory-card texts first
    for iid, kind, slot, addr, ja in order:
        if kind == "story":
            if iid not in story:
                problems.append(f"{iid}: no English yet")
                continue
            lines = wrap(story[iid])
            if len(lines) > LINES:
                problems.append(f"{iid}: {len(lines)} lines (max {LINES}): {lines}")
            b = encode("\n".join(lines) + "\n")
            struct.pack_into("<I", d, slot - script.BASE, sb.put(b, spill=mb))
        elif kind == "mc":
            if iid not in system:
                problems.append(f"{iid}: no English yet")
                continue
            b = encode(system_text(system[iid]))
            for ln in system_text(system[iid]).split("\n"):
                if width(ln) > 288 or len(ln.encode("cp932")) > MAXBYTES:
                    problems.append(f"{iid}: line {width(ln)} px / {len(ln.encode('cp932'))} bytes: {ln!r}")
            struct.pack_into("<I", d, slot - script.BASE, mb.put(b))
        else:                              # in place (gallery, save title)
            if iid not in system:
                continue
            b = encode(system[iid])
            if len(b) > len(ja):
                problems.append(f"{iid}: {len(b)} bytes, room for {len(ja)}")
                continue
            o = addr - script.BASE
            d[o:o + len(ja)] = b.ljust(len(ja), b"\0")
        done += 1
    sb.write(d)
    mb.write(d)
    report(f"{done} texts in English; story block {sb.pos - sb.lo}/{sb.hi - sb.lo} bytes, "
           f"memory-card block {mb.pos - mb.lo}/{mb.hi - mb.lo} bytes")
    return problems


def build(name, release=False, jump=None, report=print):
    d = script.exe()
    problems = translate(d, report)
    for p in problems:
        report("  PROBLEM " + p)
    if jump is not None:
        assert not release, "jumps are for test discs only"
        import jump as jumpmod
        jumpmod.patch(d, jump)
    files = {"/" + paths.EXE: bytes(d)}
    files.update(pictures(report))
    return build_disc.build(name, files, log=lambda *a: None)


def pictures(report=print):
    """Translated picture archives (Pillow/numpy: run build.py without -I)."""
    import title
    import names
    out = {"/DATA/GRAPHICS/TITLE.ARC": title.title_arc()}
    out.update(names.archives())
    for k, v in out.items():
        report(f"{k}: {len(v)} bytes")
    return out


def main():
    a = sys.argv[1:]
    name = a.pop(0)
    release = "--release" in a
    jump = int(a[a.index("--jump") + 1]) if "--jump" in a else None
    print(build(name, release, jump))


if __name__ == "__main__":
    main()
