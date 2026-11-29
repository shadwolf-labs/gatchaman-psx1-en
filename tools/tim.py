"""PlayStation TIM pictures <-> PNG (Pillow; run without -I).

  python -X utf8 tools/tim.py png FILE.TIM OUT.png [CLUT_ROW]     view (4/8-bit use their palette; 16-bit as is)
  python -X utf8 tools/tim.py survey ARC... OUTDIR               every picture in the archives as PNG + a contact sheet

As a library: t = Tim(bytes); t.image(clut=0) -> RGBA Image; t.indices() -> rows of palette indices;
t.set_indices(rows) / t.to_bytes() to write an edited 4/8-bit picture back with the same palette.
"""
import os
import struct
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def rgb(c):
    r, g, b = (c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3
    a = 0 if c == 0 else 255          # colour 0 = transparent on the PlayStation
    return (r | r >> 5, g | g >> 5, b | b >> 5, a)


class Tim:
    def __init__(self, data):
        assert data[:4] == b"\x10\0\0\0", "not a TIM"
        self.flags = struct.unpack_from("<I", data, 4)[0]
        self.bpp = (4, 8, 16, 24)[self.flags & 3]
        p = 8
        self.clut = None
        if self.flags & 8:
            n, self.cx, self.cy, self.cw, self.ch = struct.unpack_from("<IHHHH", data, p)
            self.clut = [list(struct.unpack_from("<%dH" % self.cw, data, p + 12 + r * self.cw * 2)) for r in range(self.ch)]
            p += n
        n, self.x, self.y, self.w, self.h = struct.unpack_from("<IHHHH", data, p)
        self.pix = bytearray(data[p + 12:p + n])
        self.hdr = bytearray(data[:p + 12])
        self.tail = data[p + n:]

    @property
    def width(self):
        return self.w * {4: 4, 8: 2, 16: 1, 24: 1}[self.bpp] * (2 if self.bpp == 24 else 1) // (3 if self.bpp == 24 else 1)

    def indices(self):
        W, rows = self.width, []
        stride = self.w * 2
        for y in range(self.h):
            line = self.pix[y * stride:(y + 1) * stride]
            if self.bpp == 4:
                rows.append([v for b in line for v in (b & 15, b >> 4)])
            elif self.bpp == 8:
                rows.append(list(line))
            else:
                rows.append(list(struct.unpack("<%dH" % self.w, line)))
        return rows

    def set_indices(self, rows):
        stride = self.w * 2
        for y, row in enumerate(rows):
            if self.bpp == 4:
                b = bytes(row[i] | row[i + 1] << 4 for i in range(0, len(row), 2))
            elif self.bpp == 8:
                b = bytes(row)
            else:
                b = struct.pack("<%dH" % len(row), *row)
            self.pix[y * stride:y * stride + len(b)] = b

    def to_bytes(self):
        out = bytearray(self.hdr[:8])
        if self.clut is not None:
            cl = b"".join(struct.pack("<%dH" % self.cw, *r) for r in self.clut)
            out += struct.pack("<IHHHH", 12 + len(cl), self.cx, self.cy, self.cw, self.ch) + cl
        out += struct.pack("<IHHHH", 12 + len(self.pix), self.x, self.y, self.w, self.h) + self.pix
        return bytes(out) + self.tail

    def image(self, clut=0):
        rows = self.indices()
        im = Image.new("RGBA", (len(rows[0]) if rows else 1, self.h))
        px = im.load()
        pal = [rgb(c) for c in self.clut[clut]] if self.clut else None
        for y, row in enumerate(rows):
            for x, v in enumerate(row):
                px[x, y] = pal[v] if pal and v < len(pal) else rgb(v) if not pal else (255, 0, 255, 255)
        return im


def survey(arcs, outdir):
    import cmp
    os.makedirs(outdir, exist_ok=True)
    thumbs = []
    for f in arcs:
        base = os.path.basename(f).split(".")[0]
        for name, packed in cmp.read_arc(open(f, "rb").read()):
            raw, _ = cmp.decode(packed)
            if raw[:4] != b"\x10\0\0\0":
                continue
            t = Tim(raw)
            im = t.image()
            bg = Image.new("RGBA", im.size, (40, 40, 60, 255))
            bg.alpha_composite(im)
            label = f"{base}/{name.split('.')[0]} {t.bpp}b {im.size[0]}x{im.size[1]} @({t.x},{t.y})"
            bg.convert("RGB").save(os.path.join(outdir, f"{base}_{name.split('.')[0]}.png"))
            thumbs.append((label, bg))
    # contact sheet(s), at most ~40 pictures each
    for k in range(0, len(thumbs), 40):
        part = thumbs[k:k + 40]
        cols, cw, chh = 5, 330, 270
        sheet = Image.new("RGB", (cols * cw, ((len(part) + cols - 1) // cols) * chh), (0, 0, 0))
        d = ImageDraw.Draw(sheet)
        for i, (label, im) in enumerate(part):
            im = im.copy()
            im.thumbnail((cw - 10, chh - 24))
            x, y = i % cols * cw, i // cols * chh
            sheet.paste(im.convert("RGB"), (x + 5, y + 18))
            d.text((x + 5, y + 3), label, fill=(255, 255, 0))
        sheet.save(os.path.join(outdir, f"_sheet{k // 40:02d}.png"))
    return len(thumbs)


def main():
    cmd = sys.argv[1]
    if cmd == "png":
        t = Tim(open(sys.argv[2], "rb").read())
        t.image(int(sys.argv[4]) if len(sys.argv) > 4 else 0).save(sys.argv[3])
    elif cmd == "survey":
        print(survey(sys.argv[2:-1], sys.argv[-1]), "pictures")


if __name__ == "__main__":
    main()
