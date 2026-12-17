"""Kells Hand A (8v, 9r, 9v, 10r, 10v, 11r) from the fitted skeletons. Run: python examples/kells_8v.py

Writes kells_8v.svg (and kells_8v.png if Pillow is present): every fitted letter form,
the TEST words of the fit composed from the skeletons and the measured spacing, then
blocks of consecutive lines from 8v, 9r, 9v and 10r with the scribe's word grouping,
line pitch and pen; letter forms chosen by the engine from the pooled counts; and lines
of 10v and 11r written with the scribe's own forms (glyph keys), minuscule n included.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from scriptorium.glyphs import insular
from scriptorium.svg import to_svg

U = 6.0                                   # sheet units per nib width
d = insular.load()
shapes, labels = [], []
ang = d["nib"]["angle_deg"]
order = ["a", "b", "c", "d", "D", "e", "%", "&", "f", "g", "h", "i", "l", "m", "n", "N", "o", "p", "q",
         "R", "S", "$", "t", "u", "x", "z"]
x, y = 30.0, 60.0
for k in order:
    if k not in d["glyphs"]:
        continue
    shapes += insular.glyph_shapes(d["glyphs"][k], U, (x, y), d)
    labels.append((x, y + 11 * U, k))
    x += (d["glyphs"][k]["measured_advance"] + 3.0) * U
    if x > 860:
        x, y = 30.0, y + 125
y += 150
words = ["dominis", "potest", "seruire", "inimicorum", "portam", "loquendum", "nesciat", "aNte"]
x = 30.0
for w in words:
    sh, width = insular.word_shapes(w.lower(), U, (x, y), data=d)
    shapes += sh
    x += width + 6 * U
    if x > 760:
        x, y = 30.0, y + 110
labels.append((30, y + 90, f"Kells Hand A: nib {ang:g} deg, body {d['body_nibs']} nib widths; "
                           "skeletons fitted on the upper lines of 8v-11r; words above are from their lower lines, composed"))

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
y = y + 190
for page, block in PAGE_BLOCKS:
    first, last = block[0][0], block[-1][0]
    labels.append((30, y - 40, f"{page}, lines {first}-{last}, as the scribe grouped the words "
                               "(initials drawn plain; forms chosen by the engine's counts)"))
    for n, text in block:
        x = 30.0
        for w in text.split():
            sh, width = insular.word_shapes(w, U2, (x, y), data=d)
            shapes += sh
            x += width + GAP * U2
        labels.append((x + 4, y + 20, str(n)))
        y += PITCH * U2
    y += 60
# 10v lines 13-15 with the letter forms the scribe chose (glyph keys as in
# data/kells/f010v_words.json): minuscule n in non and spadoni beside majuscule N in intrabit,
# in, regnum, erunt, nouissimi. Coloured initials (U, D, Et) drawn plain.
# 11r lines 5-6 (keys as in data/kells/f011r_words.json): the minuscule n is now the
# commoner form, and contempnunt has both (N n n); ad se with the uncial d; misos as
# written; line 6 ends with the turn-in cesaris, the end of line 7 carried up.
KEYED = [("10v", 13, 15, "minuscule n in non, spadoni", [
             (13, ["uxoRem", "nondebeRe", "Dimita", "&deSpadoni"]),
             (14, ["DeDite", "quodDeficele", "iNtRabitiNRegNum"]),
             (15, ["caeloRum", "&eRuNtpRimi", "NouiSSimi"])]),
         ("11r", 5, 6, "minuscule n the commoner; N and n in contempnunt; turn-in cesaris", [
             (5, ["coloniS", "ubi", "inteRficiunt", "miSoS", "adSe", "&inuita"]),
             (6, ["ti", "coNtempnuntueNiRe", "adNuptiaS", "ceSaRiS"])])]
for page, first, last, what, lines in KEYED:
    labels.append((30, y - 40, f"{page}, lines {first}-{last}, with the scribe's own letter forms ({what})"))
    for n, groups in lines:
        x = 30.0
        for kk in groups:
            sh, width = insular.word_shapes("", U2, (x, y), data=d, keys=kk)
            shapes += sh
            x += width + GAP * U2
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
