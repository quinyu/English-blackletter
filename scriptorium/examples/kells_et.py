"""Sixteen Et signs (&) of Kells Hand A, pen-executed. Run: python examples/kells_et.py [VARIATION.json OUT.svg]

Each Et is drawn with the hand's pen at its measured weight (insular.pen: nib angle, hairline
floor, and the Et's own heavier width and floor) from a skeleton sampled from the scribe's
variation: the Et refitted on each of its instances in the word lists, the fit's own noise
subtracted (data/kells/et_instances.json, calibration/kells/et_instances.py), normal
scores on the remaining principal directions. Below them, the measured instance shapes
themselves (these still carry the fit noise). Writes kells_et.svg / kells_et.png.
"""
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scriptorium.glyphs import insular
from scriptorium.svg import to_svg

U = 18.0                                   # sheet units per nib width
d = insular.load()
g0 = d["glyphs"]["&"]
var = json.load(open(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "kells" / "et_instances.json"))
lens = var["stroke_lengths"]
mean = np.array(var["mean_centred"])
ev = np.array(var["scribe_cov_eigenvalues"])
evec = np.array(var["scribe_cov_eigenvectors"])
offset = np.array(g0["strokes"][0][0]) - mean[0]      # centred shape back to glyph coordinates
rng = np.random.default_rng(16)


def strokes(flat):
    pts, out, k = np.asarray(flat).reshape(-1, 2) + offset, [], 0
    for n in lens:
        out.append([tuple(p) for p in pts[k:k + n]]); k += n
    return out


def draw(flat, x, y):
    return insular.glyph_shapes(dict(g0, strokes=strokes(flat)), U, (x, y), d)


shapes, labels = [], []
pitch, row = 10.5 * U, 11 * U
for n in range(16):
    flat = mean.reshape(-1) + evec @ (rng.normal(size=len(ev)) * np.sqrt(ev))
    shapes += draw(flat, 30 + (n % 8) * pitch, 3 * U + (n // 8) * row)
labels.append((30, 3 * U + 2 * row - 2 * U,
               f"Sixteen Et signs, sampled from the scribe's variation ({len(var['instances'])} "
               "instances; median "
               f"point sd {var['sd_median_scribe']} nib widths after removing the fit's own noise, "
               f"{var['sd_median_fit_noise']})"))
top2 = 3 * U + 2 * row + 4 * U
for n, inst in enumerate(var["instances"]):
    P = np.array(inst["points"])
    x, y = 30 + (n % 8) * pitch, top2 + (n // 8) * row
    shapes += draw(P - P.mean(axis=0), x, y)
    page, line = inst["word"].split(":")[:2]
    labels.append((x, y + 7 * U, f"{page} l{line}"))
labels.append((30, top2 + 2 * row - 2 * U,
               f"The {len(var['instances'])} measured instances (each Et refitted on its own ink)"))
H = top2 + 2 * row
W = 30 + 8 * pitch
out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "kells_et.svg"
out.write_text(to_svg(shapes, W, H, labels))
try:
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (int(W), int(H)), (244, 240, 232))
    dr = ImageDraw.Draw(img)
    for sh in shapes:
        dr.polygon(sh["points"], fill=(26, 22, 18))
    for x, y, t in labels:
        dr.text((x, y), t, fill=(110, 100, 90))
    img.save(out.with_suffix(".png"))
except ImportError:
    pass
print("wrote", out)
