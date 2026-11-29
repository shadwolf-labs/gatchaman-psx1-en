"""Stage-select name plates (SELECT.ARC n_NAME.CMP, 4-bit 216x48): the big Japanese name (大鷲の健 ...) becomes the
English name in the same white slanted style; the small English line under it (KEN THE EAGLE ...) stays.
Boss title cards (STAGEnB.ARC nB_A_EV.CMP, 4-bit 256x96): 鉄獣 / タートル・キング ... in English.

  python -X utf8 tools/names.py OUTDIR      previews (4x) of every changed picture, no disc change
As a library: archives() -> {disc path: new archive bytes}.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import cmp
import tim

FONTS = os.path.join(paths.ROOT, "tools", "fonts")
OBLIQUE = os.path.join(FONTS, "DejaVuSans-BoldOblique.ttf")
BOLD = os.path.join(FONTS, "DejaVuSans-Bold.ttf")
GFX = os.path.join(paths.DISCDIR, "DATA", "GRAPHICS")

PLATES = {"1_NAME.CMP": "KEN", "2_NAME.CMP": "JOE", "3_NAME.CMP": "JUN", "4_NAME.CMP": "JINPEI"}
# boss cards: (archive, entry, small top line, big line) - names to be confirmed by the user (docs/GLOSSARY.md)
CARDS = [("STAGE1B.ARC", "1B_A_EV.CMP", "IRON BEAST", "TURTLE KING"),
         ("STAGE2B.ARC", "2B_A_EV.CMP", "SNIPER SQUAD", "HEAVY COBRA"),
         ("STAGE3B.ARC", "3B_A_EV.CMP", "IRON BEAST", "SNAKE 828"),
         ("STAGE4B.ARC", "4B_A_EV.CMP", "IRON BEAST", "MAGNE CHECK")]


def render(txt, font, size, box_w, box_h, scale_x=1.0, pad=3):
    """Text as a float mask 0..1, fitted into box_w x box_h (keeps height, squeezes width if needed)."""
    f = ImageFont.truetype(font, size)
    l, t, r, b = f.getbbox(txt)
    im = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0)
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=f, fill=255)
    w = min(box_w, round(im.size[0] * scale_x))
    im = im.resize((w, box_h), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255


def stamp(idx, mask, x0, y0, light=15, dark=5, grey0=6, outline=2):
    """Draw mask into a 4-bit index array: inside = light..grey ramp, around it `outline` px of `dark`."""
    h, w = mask.shape
    H, W = idx.shape
    solid = mask > 0.35
    ring = np.zeros_like(solid)
    for dy in range(-outline, outline + 1):
        for dx in range(-outline, outline + 1):
            if dx * dx + dy * dy <= outline * outline + 1:
                ring |= np.roll(np.roll(solid, dy, 0), dx, 1)
    for y in range(h):
        for x in range(w):
            Y, X = y0 + y, x0 + x
            if not (0 <= Y < H and 0 <= X < W):
                continue
            if solid[y, x]:
                idx[Y, X] = int(round(grey0 + (light - grey0) * min(1, (mask[y, x] - 0.35) / 0.5)))
            elif ring[y, x]:
                idx[Y, X] = dark


def plate(raw, name):
    t = tim.Tim(raw)
    idx = np.array(t.indices(), np.uint8)
    new = idx.copy()
    new[:32, :] = 0                                    # the big Japanese letters (above the band)
    # rows 32-37: the band; where the old letters covered it, continue the band's own pattern (rows 38-43)
    old_letters = idx[32:38] >= 6
    left = np.arange(216)[None, :] < 24                 # speed lines at the band's left end: copy rows 38-43
    new[32:38] = np.where(old_letters & left, idx[38:44], np.where(old_letters, 5, idx[32:38]))
    # rows 38-39: the old letters' lowest pixels, left of where the small English line starts
    cols = np.where((idx[40:46] >= 8).any(0))[0]
    start = int(cols[cols >= 24].min()) - 3
    low = new[38:40, 24:start]
    low[low >= 6] = 5
    m = render(name, OBLIQUE, 40, 190, 34, scale_x=1.0)
    stamp(new, m, 12, 2, outline=2)
    t.set_indices(new.tolist())
    return t.to_bytes()


def card(raw, small, big):
    t = tim.Tim(raw)
    idx = np.array(t.indices(), np.uint8)
    bg = int(np.bincount(idx.ravel()).argmax())        # the card's background index
    hi = int(idx.max())                                 # white
    new = np.full_like(idx, bg)
    m1 = render(small, BOLD, 30, 230, 34, scale_x=0.8)
    stamp(new, m1, 8, 4, light=hi, dark=bg, grey0=max(bg + 1, hi - 6), outline=0)
    m2 = render(big, OBLIQUE, 40, 244, 50, scale_x=0.78)
    stamp(new, m2, 6, 42, light=hi, dark=bg, grey0=max(bg + 1, hi - 6), outline=0)
    t.set_indices(new.tolist())
    return t.to_bytes()


def archives(previews=None):
    out = {}
    sel = cmp.read_arc(open(os.path.join(GFX, "SELECT.ARC"), "rb").read())
    new = []
    for name, packed in sel:
        if name in PLATES:
            raw = plate(cmp.decode(packed)[0], PLATES[name])
            if previews:
                tim.Tim(raw).image().resize((216 * 4, 48 * 4), Image.NEAREST).save(
                    os.path.join(previews, "plate_" + PLATES[name] + ".png"))
            packed = cmp.encode(raw)
        new.append((name, packed))
    out["/DATA/GRAPHICS/SELECT.ARC"] = cmp.write_arc(new)
    for arc, entry, small, big in CARDS:
        ents = cmp.read_arc(open(os.path.join(GFX, arc), "rb").read())
        new = []
        for name, packed in ents:
            if name == entry:
                raw = card(cmp.decode(packed)[0], small, big)
                if previews:
                    tim.Tim(raw).image().resize((256 * 3, 96 * 3), Image.NEAREST).save(
                        os.path.join(previews, "card_" + arc[:-4] + ".png"))
                packed = cmp.encode(raw)
            new.append((name, packed))
        out["/DATA/GRAPHICS/" + arc] = cmp.write_arc(new)
    return out


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for k, v in archives(sys.argv[1]).items():
        print(k, len(v), "bytes (was", os.path.getsize(os.path.join(paths.DISCDIR, k.lstrip("/"))), ")")
