"""Sixteen Et signs (&) of Kells Hand A, pen-executed. Run: python examples/kells_et.py

Each Et is drawn with the measured pen (16 degrees, the fitted skeleton's nib) from a
skeleton sampled from the scribe's own variation: the Et refitted on each of its 12
instances on 10r (data/kells/et_instances.json, calibration/kells/et_instances.py), its
principal components, and normal scores with the measured variances. Below them, the 12
measured instance shapes themselves. Writes kells_et.svg / kells_et.png.
"""
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scriptorium.backends import nib
from scriptorium.glyphs import insular
from scriptorium.skeleton import Stroke, sample
from scriptorium.svg import to_svg
from scriptorium.tools import RigidNib

U = 18.0                                   # sheet units per nib width
d = insular.load()
ang = d["nib"]["angle_deg"]
var = json.load(open(ROOT / "data" / "kells" / "et_instances.json"))
lens = var["stroke_lengths"]
P = np.array([i["points"] for i in var["instances"]], float)
P = P - P.mean(axis=1, keepdims=True)
mean = P.mean(axis=0)
X = (P - mean).reshape(len(P), -1)
_, s, Vt = np.linalg.svd(X, full_matrices=False)
sd = s / np.sqrt(len(P) - 1)               # component standard deviations
offset = np.array(d["glyphs"]["&"]["strokes"][0][0]) - mean[0]   # back to glyph coordinates
rng = np.random.default_rng(16)


def strokes(flat):
    pts, out, k = flat.reshape(-1, 2) + offset, [], 0
    for n in lens:
        out.append([tuple(p) for p in pts[k:k + n]]); k += n
    return out


def draw(strk, x, y):
    sh = []
    for st in strk:
        pts = [(x + px * U, y + py * U) for px, py in st]
        sh += nib.render(sample(Stroke(pts, angle=[(0, ang)] * 2, smooth=len(pts) > 2), ang, 0.4),
                         RigidNib(U))
    return sh


shapes, labels = [], []
pitch = 10.5 * U
row = 11 * U
top2 = 3 * U + 2 * row + 4 * U
for n in range(16):
    z = rng.normal(0, sd)
    flat = mean.reshape(-1) + z @ Vt
    shapes += draw(strokes(flat), 30 + (n % 8) * pitch, 3 * U + (n // 8) * row)
labels.append((30, 3 * U + 2 * row - 2 * U, "Sixteen Et signs, sampled from the scribe's measured variation "
                        f"(12 instances on 10r; median point sd {var['sd_median']} nib widths)"))
for n, inst in enumerate(var["instances"]):
    flat = (np.array(inst["points"]) - np.array(inst["points"]).mean(axis=0)).reshape(-1)
    x = 30 + (n % 8) * pitch; y = top2 + (n // 8) * row
    shapes += draw(strokes(flat), x, y)
    labels.append((x, y + 7 * U, "10r l" + inst["word"].split(":")[1]))
labels.append((30, top2 + 2 * row - 2 * U, "The 12 measured instances (each Et refitted on its own ink)"))
H = top2 + 2 * row
out = ROOT / "kells_et.svg"
out.write_text(to_svg(shapes, 30 + 8 * pitch, H, labels))
try:
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (int(30 + 8 * pitch), int(H)), (244, 240, 232))
    dr = ImageDraw.Draw(img)
    for sh in shapes:
        dr.polygon(sh["points"], fill=(26, 22, 18))
    for x, y, t in labels:
        dr.text((x, y), t, fill=(110, 100, 90))
    img.save(ROOT / "kells_et.png")
except ImportError:
    pass
print("wrote", out)
