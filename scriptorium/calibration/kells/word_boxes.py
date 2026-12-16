"""Word boxes on a Kells text page: runs of ink columns in each line's body band,
separated by gaps of at least GAP empty columns. Also writes a check sheet with the boxes
numbered, so the text can be read against them by eye.

    python calibration/kells/word_boxes.py PAGE.jpg LINES.json OUT.json [SHEET_PREFIX]
"""
from __future__ import annotations
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from calibration import broadnib  # noqa: E402
from calibration.kells.fit_8v import body_rows  # noqa: E402

GAP, MIN_W, X0, X1 = 10, 12, 350, 2180


# body_rows: the fitter's (one definition of a line's body band).


def boxes(page, lines, line):
    top, base = body_rows(page, lines, line)
    cols = broadnib.ink_mask(page[top - 8:base + 8, X0:X1]).sum(0) > 0
    runs, x, n = [], 0, len(cols)
    while x < n:
        if not cols[x]:
            x += 1
            continue
        s = x
        while x < n:
            if not cols[x]:
                g = x
                while g < n and not cols[g]:
                    g += 1
                if g - x >= GAP:
                    break
                x = g
                continue
            x += 1
        if x - s >= MIN_W:
            runs.append((s + X0, x + X0))
    return runs


def main():
    page = np.asarray(Image.open(sys.argv[1]).convert("RGB"))
    lines = json.load(open(sys.argv[2]))
    segs = {ln: boxes(page, lines, ln) for ln in range(1, len(lines) + 1)}
    json.dump(segs, open(sys.argv[3], "w"))
    if len(sys.argv) > 4:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
        imgs = []
        for ln, runs in segs.items():
            top, base = body_rows(page, lines, ln)
            pic = Image.fromarray(page[top - 60:base + 60, X0:X1]).copy()
            dr = ImageDraw.Draw(pic)
            for k, (a, b) in enumerate(runs):
                dr.rectangle([a - X0, 2, b - X0, pic.height - 3], outline=(255, 0, 0), width=2)
                dr.text((a - X0 + 3, 0), str(k), fill=(0, 0, 255), font=f)
            dr.text((2, pic.height - 26), f"L{ln}", fill=(0, 140, 0), font=f)
            imgs.append(pic.resize((pic.width // 2, pic.height // 2)))
        for g in range(0, len(imgs), 5):
            grp = imgs[g:g + 5]
            out = Image.new("RGB", (grp[0].width, sum(i.height + 3 for i in grp)), "white")
            y = 0
            for i in grp:
                out.paste(i, (0, y)); y += i.height + 3
            out.save(f"{sys.argv[4]}_{g // 5}.png")


if __name__ == "__main__":
    main()
