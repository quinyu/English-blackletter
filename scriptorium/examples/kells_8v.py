"""Kells Hand A (8v, 9r, 9v, 10r) from the fitted skeletons. Run: python examples/kells_8v.py

Writes kells_8v.svg (and kells_8v.png if Pillow is present): every fitted letter form,
the TEST words of the fit composed from the skeletons and the measured spacing, then
blocks of consecutive lines from 8v, 9r, 9v and 10r with the scribe's word grouping,
line pitch and pen; letter forms chosen by the engine from the pooled counts.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from scriptorium.backends import nib
from scriptorium.glyphs import insular
from scriptorium.skeleton import Stroke, sample
from scriptorium.svg import to_svg
from scriptorium.tools import RigidNib

U = 6.0                                   # sheet units per nib width
d = insular.load()
shapes, labels = [], []
tool = RigidNib(U)
ang = d["nib"]["angle_deg"]
order = ["a", "b", "c", "d", "D", "e", "%", "&", "f", "g", "h", "i", "l", "m", "N", "o", "p", "q",
         "R", "S", "$", "t", "u", "x", "z"]
x, y = 30.0, 60.0
for k in order:
    if k not in d["glyphs"]:
        continue
    g = d["glyphs"][k]
    for i, st in enumerate(g["strokes"]):
        pts = [(x + px * U, y + py * U) for px, py in st]
        a = insular.edge_angle(pts) if i in g.get("edge_strokes", []) else ang
        shapes += nib.render(sample(Stroke(pts, angle=[(0, a)] * 2, smooth=len(pts) > 2), a, 0.4), tool)
    labels.append((x, y + 11 * U, k))
    x += (g["measured_advance"] + 3.0) * U
    if x > 860:
        x, y = 30.0, y + 125
y += 150
words = ["dominis", "potest", "seruire", "inimicorum", "portam", "loquendum", "nesciat", "aNte"]
x = 30.0
for w in words:
    st = insular.word(w.lower(), unit=U, origin=(x, y))
    for s in st:
        shapes += nib.render(sample(s, ang, 0.4), tool)
    width = sum(d["glyphs"][k]["measured_advance"] for k in insular.keys_for(w.lower())) * U
    x += width + 6 * U
    if x > 760:
        x, y = 30.0, y + 110
labels.append((30, y + 90, f"Kells Hand A: nib {ang:g} deg, body {d['body_nibs']} nib widths; "
                           "skeletons fitted on the upper lines of 8v, 9r, 9v and 10r; words above are from their lower lines, composed"))

# Blocks of consecutive lines from each fitted page, with the scribe's word groups.
# Line pitch 134.5 px = 14.75 nib widths; gap between word groups 3.5 nib widths
# (8v-10r gaps run 25-40 px). Coloured initials are drawn as plain letters; the bars over
# nomina sacra, the line-end m sign (written out as m) and the line fillers are not
# modelled. d, s and ligature forms are the engine's choices by the pooled counts, so a
# word may differ from the scribe's choice on that line (9r *magister*: round S on the
# page, st ligature here).
PAGE_BLOCKS = [
    ("8v", [
        (1, "ihu exegipto innazareth baptisma"),
        (2, "de babptismo iohannis iniordane"),         # the scribe spells babptismo
        (3, "ubi zabuslus temptat ihm etieiunauit ihs"),  # zabuslus as written; ihm = Iesum
        (4, "xl diebus ubi iohannes traditusest et"),
        (5, "secessit ihs incafarnaum ubi petrum"),      # f, not ph
        (6, "etandream piscatores conuocat"),
        (7, "debeatitudine etcaetera mandata addis"),
        (8, "cipulossuos loquitur qon nouenit ihs so"),   # as written: Q-o-n n-o-u-e-n-i-t
    ]),
    ("9r", [
        (6, "ubi puerum centurionis ihs saluum fecit"),
        (7, "ubi socrum petri afebribus liberauit"),
        (8, "ubi quidam dixit magister sequarte et a"),
        (9, "lio dixit ihs sequereme etinnauicula dormi"),
    ]),
    ("9v", [
        (13, "caeli etterrae quia abscondisti haecasa"),
        (14, "pientibus etreuelasti ea paruulis"),
        (15, "ubi discipuli spicas uellunt sabbatis"),
        (16, "ubi manum aridam sanauit hominem"),
    ]),
    ("10r", [
        (15, "defiliamulieris quam ademonio curauit"),
        (16, "deseptem panibus etpaucis piscibus in"),
        (17, "quattuor miliauirorum etsaducaei petunt"),
        (18, "abihu signum etdefermento farisaeorum"),
        (19, "etdepiscopatu petri superpetram"),
    ]),
]
U2, PITCH, GAP = 4.6, 14.75, 3.5   # the written lines span x 350-2180 px = 200 nib widths
tool2 = RigidNib(U2)
y = y + 190
for page, block in PAGE_BLOCKS:
    first, last = block[0][0], block[-1][0]
    labels.append((30, y - 40, f"{page}, lines {first}-{last}, as the scribe grouped the words "
                               "(initials drawn plain; forms chosen by the engine's counts)"))
    for n, text in block:
        x = 30.0
        for w in text.split():
            for s_ in insular.word(w, unit=U2, origin=(x, y)):
                shapes += nib.render(sample(s_, ang, 0.4), tool2)
            x += (sum(d["glyphs"][k]["measured_advance"] for k in insular.keys_for(w)) + GAP) * U2
        labels.append((x + 4, y + 20, str(n)))
        y += PITCH * U2
    y += 60
H = y + 20
root = pathlib.Path(__file__).resolve().parents[1]
(root / "kells_8v.svg").write_text(to_svg(shapes, 960, H, labels))
try:
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (960 * 2, int(H) * 2), (246, 241, 230))
    dr = ImageDraw.Draw(img)
    for sh in shapes:
        dr.polygon([(px * 2, py * 2) for px, py in sh["points"]], fill=(26, 20, 16))
    for lx, ly, t in labels:
        dr.text((lx * 2, ly * 2), t, fill=(107, 93, 79))
    img.save(root / "kells_8v.png")
except ImportError:
    pass
print("wrote", root / "kells_8v.svg")
