"""Decode the XA audio file (XA.XA: Form 2 sectors, 8 interleaved channels) into one WAV per channel.

  python -X utf8 -I tools/xa.py OUTDIR      -> OUTDIR/xa_chN.wav (+ a list of lengths)

XA ADPCM: each sector = 18 sound groups of 128 bytes (16 header bytes + 28 x 4 data bytes). 4-bit: 8 sound
units per group, unit i uses header byte 4 + i (shift = low nibble, filter = high nibble); stereo: even units
left, odd units right. Coding byte (subheader +3): bit 0 stereo, bit 2 18.9 kHz (else 37.8 kHz).
"""
import os
import struct
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import disc as discmod

K = [(0, 0), (60, 0), (115, -52), (98, -55), (122, -60)]


def decode_sector(data, stereo, state):
    out_l, out_r = [], []
    for g in range(18):
        grp = data[g * 128:(g + 1) * 128]
        for unit in range(8):
            param = grp[4 + unit]
            shift, filt = 12 - (param & 15), min(param >> 4, 4)
            k0, k1 = K[filt]
            ch = unit & 1 if stereo else 0
            s1, s2 = state[ch]
            dst = (out_r if ch else out_l) if stereo else out_l
            for j in range(28):
                n = (grp[16 + j * 4 + (unit >> 1)] >> ((unit & 1) * 4)) & 15
                if n >= 8:
                    n -= 16
                v = (n << shift if shift >= 0 else n >> -shift) + ((s1 * k0 + s2 * k1 + 32) >> 6)
                v = max(-32768, min(32767, v))
                dst.append(v)
                s2, s1 = s1, v
            state[ch] = (s1, s2)
    return out_l, out_r


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    d = discmod.Disc(paths.BIN)
    rec = [r for r in d.walk() if r[0].startswith("/XA.XA")][0]
    lba, size = rec[1], rec[2]
    chans = {}
    for i in range(size // 2048):
        raw = d.raw(lba + i)
        f, ch, sub, coding = raw[16:20]
        if not sub & 4:                       # not audio
            continue
        c = chans.setdefault(ch, {"stereo": coding & 1, "rate": 18900 if coding & 4 else 37800,
                                  "state": [(0, 0), (0, 0)], "pcm": []})
        l, r = decode_sector(raw[24:24 + 2304], c["stereo"], c["state"])
        if c["stereo"]:
            c["pcm"] += [x for pair in zip(l, r) for x in pair]
        else:
            c["pcm"] += l
    for ch, c in sorted(chans.items()):
        p = os.path.join(out, f"xa_ch{ch}.wav")
        with wave.open(p, "wb") as w:
            w.setnchannels(2 if c["stereo"] else 1)
            w.setsampwidth(2)
            w.setframerate(c["rate"])
            w.writeframes(struct.pack("<%dh" % len(c["pcm"]), *c["pcm"]))
        secs = len(c["pcm"]) / (2 if c["stereo"] else 1) / c["rate"]
        print(f"channel {ch}: {secs:.1f} s, {'stereo' if c['stereo'] else 'mono'} {c['rate']} Hz -> {p}")


if __name__ == "__main__":
    main()
