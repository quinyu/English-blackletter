"""Overlay check: fitted skeletons drawn on crops of every training instance of a glyph.

IoU passes structural errors (a stroke in empty parchment, a join left open where the ink
is already covered by another stroke); this sheet is how they are caught, and it is a
required step after every fit. Red lines: the skeleton at the fitted placement. Blue: the
body lines. With --ink, the rendered pen mark (page nib, hairline floor, glyph weight) is
shaded over the crop, to check stroke weight as well as path.

    python calibration/kells/overlay.py KEYS OUT.png [--fit FIT.json] [--ink] [--cols 4]

KEYS is a string of glyph keys ("&%" checks both). The crops are of the manuscript leaves
(copyright The Board of Trinity College Dublin): keep the sheet out of the repository.
"""
from __future__ import annotations
import argparse
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from calibration.kells import fit_8v as F      # noqa: E402
from calibration.kells import fit_kells as K   # noqa: E402
from scriptorium.backends import nib           # noqa: E402
from scriptorium.skeleton import Stroke, sample  # noqa: E402

Z = 4   # zoom


def tiles_for(keys, fit, ink=False):
    glyphs = K.glyphs_of(fit)
    pl = fit["checks"]["placements_train"]
    u = F.W_PX
    tiles = []
    for page, (img, lines, train, _test, nib_px) in K.PAGES.items():
        im = Image.open(K.FULL / img).convert("RGB")
        arr = np.asarray(im)
        ln = json.load(open(K.ROOT / lines))
        for (line, x0, x1, wkeys) in train:
            p = pl.get(f"{page}:{line}:{wkeys}")
            if not p:
                continue
            top, base = F.body_rows(arr, ln, line, x0, x1)
            for i, k in enumerate(wkeys):
                if k not in keys or k not in glyphs:
                    continue
                g = glyphs[k]
                lx = x0 + p["xs"][i] * u
                oy = top + p["dy"] * u
                box = (int(lx - 1.5 * u), int(top - 4 * u), int(lx + 9.5 * u), int(base + 1.5 * u))
                t = im.crop(box).resize(((box[2] - box[0]) * Z, (box[3] - box[1]) * Z), Image.LANCZOS)
                if ink:
                    layer = Image.new("RGBA", t.size, (0, 0, 0, 0))
                    dl = ImageDraw.Draw(layer)
                    tool = F.pen(nib_px, K.FLOOR_PX[page], g.get("weight"))
                    tool.width, tool.flex = tool.width / F.SCALE * Z, tool.flex / F.SCALE * Z
                    for j, st in enumerate(g["strokes"]):
                        pts = [((lx - box[0] + px * u) * Z, (oy - box[1] + py * u) * Z) for px, py in st]
                        a = F.edge_angle(pts) if j in g.get("edge", ()) else F.ANGLE
                        s = Stroke(pts, angle=[(0, a), (1, a)], smooth=len(pts) > 2)
                        for sh in nib.render(sample(s, a, 2.0), tool):
                            dl.polygon(sh["points"], fill=(0, 160, 255, 70))
                    t = Image.alpha_composite(t.convert("RGBA"), layer).convert("RGB")
                d = ImageDraw.Draw(t)
                for y in (top, base):
                    d.line((0, (y - box[1]) * Z, t.width, (y - box[1]) * Z), fill=(60, 90, 255), width=1)
                for st in g["strokes"]:
                    pts = [((lx - box[0] + px * u) * Z, (oy - box[1] + py * u) * Z) for px, py in st]
                    d.line(pts, fill=(255, 0, 0), width=2)
                d.text((4, 4), f"{page} l{line} {wkeys} [{k}]", fill=(255, 0, 0))
                tiles.append(t)
    return tiles


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys")
    ap.add_argument("out")
    ap.add_argument("--fit", default=str(ROOT / "data" / "hands" / "kells_8v_majuscule.json"))
    ap.add_argument("--ink", action="store_true")
    ap.add_argument("--cols", type=int, default=4)
    a = ap.parse_args()
    fit = json.load(open(a.fit))
    F.PEN = fit["nib"].get("pen_model", "segment")      # draw with the pen it was fitted with
    tiles = tiles_for(set(a.keys), fit, a.ink)
    if not tiles:
        sys.exit("no training instances of " + a.keys)
    w = max(t.width for t in tiles); h = max(t.height for t in tiles)
    rows = (len(tiles) + a.cols - 1) // a.cols
    S = Image.new("RGB", (a.cols * w, rows * h), "white")
    for j, t in enumerate(tiles):
        S.paste(t, ((j % a.cols) * w, (j // a.cols) * h))
    S.save(a.out)
    print(len(tiles), "instances", S.size)


if __name__ == "__main__":
    main()
