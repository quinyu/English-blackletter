"""Build a specimen sheet exercising both backends. Run: python examples/specimen.py"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from scriptorium import HANDS, Stroke
from scriptorium.hands import Hand
from scriptorium.render import render_strokes
from scriptorium.svg import to_svg
from scriptorium.tools import RigidNib


def ellipse(cx, cy, rx, ry, start=-90, n=16, sweep=360):
    """Counter-clockwise on the page (as an 'o' is usually written), starting at `start` deg."""
    return [(cx + rx * math.cos(math.radians(start - sweep * k / n)),
             cy + ry * math.sin(math.radians(start - sweep * k / n))) for k in range(n + 1)]


shapes, labels = [], []

# Row 1: the same 'o' skeleton at five nib angles: contrast comes purely from geometry.
for i, a in enumerate([0, 30, 45, 70, 90]):
    h = Hand("demo", f"angle{a}", RigidNib(10), a)
    shapes += render_strokes([Stroke(ellipse(70 + i * 110, 75, 30, 34))], h)
    labels.append((48 + i * 110, 135, f"nib {a}°"))

# Row 1b: calibrated Textura (scriptorium.glyphs.textura): the minim, join and dot are
# fitted to the repo's reference drawings; letters are compositions of them.
from scriptorium.glyphs import textura
tx = HANDS["latin_textura"]
U = 13.0                                   # one nib width in sheet units
x = 600
for ch in ["n", "m", "\u0131"]:
    shapes += render_strokes(textura.GLYPHS[ch](unit=U, origin=(x, 40)), Hand("t", "t", RigidNib(U), 36))
    x += U * textura.load()["minim_period"] * ({"n": 2, "m": 3, "\u0131": 1}[ch] - 1) + U * 1.9
shapes += render_strokes(textura.dotted_circle((x + 3.4 * U * 0.6, 84), U * 0.6), Hand("t", "t", RigidNib(U * 0.6), 43))
labels.append((600, 135, "textura n m \u0131 \u25cc (calibrated)"))

# Row 2: Latin foundational 'n' + 'o' and a pointed-pen pressure swell.
lf = HANDS["latin_foundational"]
n_strokes = [Stroke([(60, 185), (60, 245)], smooth=False),
             Stroke([(60, 205), (72, 190), (92, 186), (104, 198), (106, 215), (106, 245)])]
shapes += render_strokes(n_strokes + [Stroke(ellipse(160, 216, 27, 30))], lf)
labels.append((40, 280, "foundational n o, 30°"))
pp = HANDS["latin_pointed"]
shapes += render_strokes([Stroke([(330, 185), (340, 200), (344, 225), (340, 250), (330, 262)],
                                 pressure=[(0, 0), (0.25, 0.2), (0.55, 1), (0.85, 0.15), (1, 0)])], pp)
labels.append((300, 280, "pointed pen: pressure swell"))

# Row 3: an Arabic-style bowl written right-to-left: fixed angle vs twisting nib.
bowl = [(560, 190), (575, 215), (555, 245), (505, 250), (470, 235), (462, 215)]
an = HANDS["arabic_naskh"]
shapes += render_strokes([Stroke(bowl)], an)
labels.append((462, 280, "naskh bowl, fixed 70°"))
shapes += render_strokes([Stroke([(x - 0, y + 120) for x, y in bowl], angle=[(0, 70), (0.6, 55), (1, 20)])], an)
labels.append((448, 400, "same path, nib twisting 70°→20°"))

# Row 4: brush. Kaishu basic strokes with entry press, travel, lift.
br = HANDS["chinese_kaishu"]
heng = Stroke([(40, 340), (55, 336), (110, 330), (150, 326), (158, 332)],
              pressure=[(0, 1.0), (0.15, 0.7), (0.8, 0.65), (0.93, 1.05), (1, 0.6)])
shu = Stroke([(210, 315), (214, 325), (215, 370), (215, 410)],
             pressure=[(0, 1.0), (0.15, 0.75), (0.8, 0.7), (1, 0.05)])
pie = Stroke([(310, 315), (312, 330), (300, 365), (270, 398), (250, 410)],
             pressure=[(0, 1.0), (0.2, 0.8), (1, 0.05)], speed=[(0, 1), (0.5, 1.6), (1, 2.5)])
dian = Stroke([(370, 320), (378, 330), (384, 342)], pressure=[(0, 0.3), (0.6, 1.1), (1, 0.4)])
shapes += render_strokes([heng, shu, pie, dian], br)
labels.append((40, 440, "brush: heng / shu / pie (fast, drying) / dian"))

out = pathlib.Path(__file__).resolve().parents[1] / "specimen.svg"
out.write_text(to_svg(shapes, 900, 460, labels))
print(f"wrote {out} ({len(shapes)} shapes)")
