"""The game's text (all of it is in the program SLPS_034.44) and where it goes back.

  python -X utf8 -I tools/script.py dump        -> work/script_ja.json + a readable list on screen

Text kinds (found 2026-11-29, see NOTES.md):
- story: 15 scenes, table of scene pointers at $80146374; each scene = 8-byte entries {u32 attributes (speaker,
  picture, effects), u32 text pointer}; the scene ends with the entry whose text is "*" ($8014FCC0).
  Text = Shift-JIS and/or ASCII, "\\n" = new line, 0 = end. The story text block $800F0CB4-$800F2147 is only
  reached through these pointers, so English can be laid out there freely.
- mc: 23 memory-card messages, pointer table at $80150298.
- gallery: "added to the gallery" at $800F217C, address built in code at $80107504/$8010750C (lui/addiu).
- savetitle: memory-card save title (Shift-JIS, shown by the PlayStation's own memory card screen), $800F2DEC.

IDs: s00.01 = scene 0 entry 1; mc00..mc22; gallery; savetitle.
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths

BASE = paths.EXE_BASE - 0x800          # file offset = address - BASE
SCENES = 0x80146374
NSCENES = 15
END_TEXT = 0x8014FCC0                  # "*": end of a scene
EMPTY_TEXT = 0x8014FCBC                # "": entry with no text (a picture/effect step)
STORY_BLOCK = (0x800F0CB4, 0x800F2148)
MC_TABLE, MC_COUNT = 0x80150298, 23
MC_BLOCK = (0x800F2690, 0x800F2BFC)   # end checked in dump()
GALLERY = 0x800F217C
SAVETITLE = 0x800F2DEC


def exe():
    return bytearray(open(os.path.join(paths.DISCDIR, paths.EXE), "rb").read())


def u32(d, a):
    return struct.unpack_from("<I", d, a - BASE)[0]


def cstr(d, a):
    o = a - BASE
    return bytes(d[o:d.index(b"\0", o)])


def text(b):
    return b.decode("cp932")


def items(d=None):
    """[(id, kind, pointer slot address or None, text address, bytes)]"""
    d = d or exe()
    out = []
    for s in range(NSCENES):
        a = u32(d, SCENES + 4 * s)
        j = 0
        while True:
            p = u32(d, a + 4)
            if p == END_TEXT:
                break
            if p != EMPTY_TEXT:
                out.append((f"s{s:02d}.{j:02d}", "story", a + 4, p, cstr(d, p)))
            a += 8
            j += 1
    for i in range(MC_COUNT):
        p = u32(d, MC_TABLE + 4 * i)
        out.append((f"mc{i:02d}", "mc", MC_TABLE + 4 * i, p, cstr(d, p)))
    out.append(("gallery", "gallery", None, GALLERY, cstr(d, GALLERY)))
    out.append(("savetitle", "savetitle", None, SAVETITLE, cstr(d, SAVETITLE)))
    return out


def attrs(d=None):
    """{id: attribute word} for story entries (speaker etc.)"""
    d = d or exe()
    out = {}
    for s in range(NSCENES):
        a = u32(d, SCENES + 4 * s)
        j = 0
        while u32(d, a + 4) != END_TEXT:
            out[f"s{s:02d}.{j:02d}"] = u32(d, a)
            a += 8
            j += 1
    return out


def dump():
    d = exe()
    its = items(d)
    at = attrs(d)
    js = {i: text(b) for i, k, slot, p, b in its}
    os.makedirs(os.path.join(paths.ROOT, "work"), exist_ok=True)
    json.dump(js, open(os.path.join(paths.ROOT, "work", "script_ja.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    # block ends: the last byte used by each block's strings
    for name, kinds, blk in (("story", ("story",), STORY_BLOCK), ("mc", ("mc",), MC_BLOCK)):
        ps = [(p, len(b)) for i, k, s, p, b in its if k in kinds]
        lo, hi = min(p for p, _ in ps), max(p + n + 1 for p, n in ps)
        print(f"# {name}: strings {lo:08x}-{hi:08x} ({hi - lo} bytes), block {blk[0]:08x}-{blk[1]:08x}")
    for i, k, s, p, b in its:
        print(i, f"{at.get(i, 0):08x}" if i in at else "", text(b).replace("\n", "|"))
    print(f"# {len(its)} texts, {len({b for *_, b in its})} different, "
          f"{sum(len(text(b).replace(chr(10), '')) for *_, b in its)} characters")


if __name__ == "__main__":
    if sys.argv[1] == "dump":
        dump()
