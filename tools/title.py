"""English title screen: TITLE.ARC / BG_TITLE.CMP (16-bit 320x480 picture, shown at 4:3 so each picture row is
half a screen pixel tall: letters are drawn twice as tall as wide).

  python -X utf8 tools/title.py OUT.png       preview (the picture as it is put on the disc), no disc change
As a library: title_arc() -> new TITLE.ARC bytes.

Changes (user decisions 2026-11-29): the "SIMPLE Characters 2000 Series Vol.08" banner is removed;
THE シューティング -> THE SHOOTING (white); 科学忍者隊 -> SCIENCE NINJA TEAM (small, white); the red ガッチャマン logo
-> GATCHAMAN in the same colours; ©タツノコプロ -> ©TATSUNOKO PRO (whole copyright line redrawn);
"Translation by shadwolf-labs" above the copyright line. Japanese letters are removed by filling them from the
surrounding picture (diffusion), then the English is drawn.
"""
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import cmp
import tim

FONTS = os.path.join(paths.ROOT, "tools", "fonts")
BOLD = os.path.join(FONTS, "DejaVuSans-Bold.ttf")
OBLIQUE = os.path.join(FONTS, "DejaVuSans-BoldOblique.ttf")
ARC = os.path.join(paths.DISCDIR, "DATA", "GRAPHICS", "TITLE.ARC")


def load():
    ents = cmp.read_arc(open(ARC, "rb").read())
    raw, _ = cmp.decode(dict(ents)["BG_TITLE.CMP"])
    t = tim.Tim(raw)
    px = np.array(t.indices(), dtype=np.uint16)          # 480 x 320 raw 15-bit colours
    rgb = np.stack([(px & 31) << 3, (px >> 5 & 31) << 3, (px >> 10 & 31) << 3], -1).astype(np.float32)
    return ents, t, px, rgb


def inpaint(rgb, mask, iters=400):
    """Fill masked pixels from their neighbours (repeated averaging)."""
    out = rgb.copy()
    known = ~mask
    out[mask] = 0
    w = known.astype(np.float32)
    for _ in range(iters):
        s = np.zeros_like(out)
        n = np.zeros(w.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            s += np.roll(np.roll(out * w[..., None], dy, 0), dx, 1)
            n += np.roll(np.roll(w, dy, 0), dx, 1)
        fill = mask & (n > 0)
        out[fill] = s[fill] / n[fill][:, None]
        w = np.where(fill, 1.0, w)
    return out


def dilate(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def text_layer(txt, font, size, scale_x, fill, outline=None, stroke=0, italic_shift=0):
    """RGBA image of the text, drawn at (scale_x, 2) to suit the 320x480 picture."""
    f = ImageFont.truetype(font, size)
    l, t, r, b = f.getbbox(txt, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - l, 2 - t), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=outline)
    w, h = im.size
    return im.resize((max(1, round(w * scale_x)), h * 2), Image.LANCZOS)


def paste_center(base, layer, cx, top):
    base.alpha_composite(layer, (int(round(cx - layer.size[0] / 2)), top))


def build_image():
    ents, t, px, rgb = load()
    H, W = rgb.shape[:2]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    yy, xx = np.mgrid[0:H, 0:W]
    bright = np.minimum(np.minimum(r, g), b) > 70            # white/grey letters
    # 1. banner + THE シューティング (white letters on black, rows 15-78)
    m_top = bright & (yy >= 15) & (yy < 79) & (xx > 40) & (xx < 280)
    # 2. red logo and 科学忍者隊: saturated red, plus the dark outline around it
    red = (r > 120) & (g < 90) & (b < 90) & (r > 2.2 * g)
    zone = (yy >= 80) & (yy < 137) & (xx >= 118) & (xx < 212)
    m_logo = red & zone
    dark = np.maximum(np.maximum(r, g), b) < 70
    m_logo |= dilate(m_logo, 2) & dark & zone
    m_logo |= dilate(m_logo, 1) & zone & ~(b > r)            # anti-aliased edges, not the blue/purple helmets
    grey = (np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b) < 45) & (r > 55) & ~(b > r + 10)
    m_logo |= grey & zone & (yy < 128)                        # light edges of the old letters
    # 3. copyright line (white letters, rows 436-454)
    m_copy = bright & (yy >= 436) & (yy < 455) & (xx > 10) & (xx < 310)
    mask = dilate(m_top | m_copy, 1) | m_logo
    clean = inpaint(rgb, mask)
    clean[m_top & False] = 0
    base = Image.fromarray(np.clip(clean, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    white, red_c, black = (255, 255, 255, 255), (222, 24, 32, 255), (0, 0, 0, 255)
    # THE SHOOTING: where THE シューティング was (x 75-245, rows 40-70)
    paste_center(base, text_layer("THE SHOOTING", BOLD, 18, 0.84, white, white, 1), 160, 38)
    # SCIENCE NINJA TEAM: small, above the logo (where 科学忍者隊 was)
    paste_center(base, text_layer("SCIENCE NINJA TEAM", BOLD, 8, 0.85, white), 163, 81)
    # GATCHAMAN: the red logo
    paste_center(base, text_layer("GATCHAMAN", OBLIQUE, 21, 0.60, red_c, black, 2), 163, 96)
    # copyright line and credit
    paste_center(base, text_layer("©TATSUNOKO PRO  ©BANDAI 2002  ©2002 D3 PUBLISHER / WARASHI",
                                  BOLD, 7, 0.88, white), 160, 437)
    paste_center(base, text_layer("Translation by shadwolf-labs", BOLD, 7, 0.95, white, black, 1), 160, 421)
    return ents, t, px, base.convert("RGB")


def title_arc():
    ents, t, px, im = build_image()
    a = np.array(im).astype(np.uint16)
    new = (a[..., 0] >> 3) | (a[..., 1] >> 3) << 5 | (a[..., 2] >> 3) << 10
    new = np.where(new == (px & 0x7FFF), px, new)            # unchanged pixels keep their original word
    t.set_indices(new.tolist())
    raw = t.to_bytes()
    out = []
    for name, packed in ents:
        out.append((name, cmp.encode(raw) if name == "BG_TITLE.CMP" else packed))
    return cmp.write_arc(out)


def main():
    ents, t, px, im = build_image()
    im.save(sys.argv[1])
    im.resize((640, 480), Image.LANCZOS).save(sys.argv[1][:-4] + "_4x3.png")


if __name__ == "__main__":
    main()
