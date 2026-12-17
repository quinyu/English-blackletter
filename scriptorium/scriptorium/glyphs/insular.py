"""Insular majuscule after the main hand (Hand A) of the Book of Kells, fols 8v-10v.

Skeletons are fitted to whole words of those pages (calibration/kells/fit_kells.py) and
stored in data/hands/kells_8v_majuscule.json. Units are nib widths, y down, the body
running from y=0 to y=body_nibs; the nib angle is the one measured on the pages.

Letter forms vary freely in this hand. The choice of d and s forms follows the counts
observed on 8v, 9r, 9v, 10r and 10v (data/kells/f0*_variants.json): a tendency,
not a rule. mode="majority" takes the more frequent form in each context, mode="sample"
draws forms with the observed frequencies (seeded), mode="none" gives one form per letter.

    from scriptorium.glyphs import insular
    strokes = insular.word("dominis", unit=10, origin=(0, 50))
"""
from __future__ import annotations
import json
import math
import pathlib
import random

from ..backends import nib
from ..skeleton import Stroke, sample
from ..tools import RigidNib

DATA = pathlib.Path(__file__).resolve().parents[2] / "data" / "hands" / "kells_8v_majuscule.json"
ROUND = set("aeo")

# Observed counts, 8v + 9r + 9v + 10r + 10v: (uses of the first form, instances).
D_UNCIAL_BEFORE_ROUND = (28, 60)   # uncial d before a, e, o (8v 5/5, 9r 4/7, 9v 4/6, 10r 3/10,
                                   # 10v 7/17, 11r 5/15): below half from 11r, so "majority"
                                   # now draws the upright d here too
D_UNCIAL_IN_AD = (8, 8)            # the word "ad" (8v 1, 9r 1, 9v 3, 10r 1, 11r 2): always uncial
D_UNCIAL_ELSEWHERE = (19, 49)      # other contexts, "ad" left out (8v-10r upright 19 of 33 after
                                   # 8v adimplere was recounted as uncial, 10v 7 of 10, 11r 4 of 6;
                                   # word-final quod uncial)
LONG_S_BEFORE_T = (12, 16)         # st ligature "$" (long s joined to t; 8v 4/5, 9r 0/2, 9v 5/5,
                                   # 10r 0/1, 10v 2/2, 11r 1/1); round S elsewhere, standing apart from t
# Minuscule n ("n", two minims and an arch) beside the majuscule N: first seen on 10v (10 of
# 21 in the word boxes there), the commoner form on 11r (16 of 28); N only on 8v-10r. Counted
# over the n's of the fit's word boxes, 8v-11r: 26 of 137. Below half, so "majority" keeps N;
# "sample" draws the minuscule n at that rate. The form is gaining page by page.
N_MINUSCULE = (26, 137)
# The Et sign ("&") stands for the word et ("and"), never for the letters e+t inside a word
# (the user's correction after 10r; "p&&" for petet would be wrong). The scribe writes et
# run together with the next word, so "et" at the start of a written group is taken as the
# word. Inside a word the e is joined to the t's crossbar instead ("%"). At the END of a
# word 10v has it twice (appar&, seder&: the user's reading); that is an option
# (final_et=True, e.g. for spacing), not the default (the user's decision).
ET_WORD = (41, 41)                 # the word et as the Et sign (10r 13/13, 10v 15/15, 11r 13/13)
ET_WORD_FINAL = (2, 2)             # word-final -et as the Et sign: 10v appar&, seder& (opt-in)
ET_JOINED_IN_WORD = (18, 22)       # e joined to t inside a word, 8v-11r: nazareth, petrum,
                                   # caetera, superpetram, petri, de te(loneo), bethsaida,
                                   # petunt, petram, petrum, petunt, petri, superpetram, petro,
                                   # de templo, profetarum, profetas, profetis;
                                   # plain in cauete, profetae, rete, meretricibus


def load() -> dict:
    return json.loads(DATA.read_text())


def keys_for(text: str, mode: str = "majority", seed: int = 0, final_et: bool = False) -> list[str]:
    """Map text to glyph keys. r is always R; n is N or, sampled, the minuscule n;
    "et" opening the text is the word et, written with the Et sign "&"; e+t inside a word
    may be joined ("%"); s+t may become the st ligature "$". With final_et, a word ending
    in -et ends in the Et sign (petet -> p%&; 10v appar&, seder&); off by default. A word
    that merely begins with et (etiam, etenim) would be taken for the conjunction; none is
    seen in this hand yet, so that case is not modelled."""
    rng = random.Random(seed)

    def pick(counts):
        k, n = counts
        return rng.random() < k / n if mode == "sample" else (mode == "majority" and k / n > 0.5)

    out = []
    t = text.lower()
    skip = False
    for i, ch in enumerate(t):
        nxt = t[i + 1] if i + 1 < len(t) else ""
        if skip:
            skip = False
            continue
        if ch == "e" and nxt == "t" and i == 0 and mode != "none" and pick(ET_WORD):
            out.append("&")
            skip = True
        elif (ch == "e" and nxt == "t" and i > 0 and i + 2 == len(t) and final_et
              and mode != "none" and pick(ET_WORD_FINAL)):
            out.append("&")
            skip = True
        elif ch == "e" and nxt == "t" and i > 0 and mode != "none" and pick(ET_JOINED_IN_WORD):
            out.append("%")
            skip = True
        elif ch == "s" and nxt == "t" and mode != "none" and pick(LONG_S_BEFORE_T):
            out.append("$")
            skip = True
        elif ch == "n":
            out.append("n" if mode != "none" and pick(N_MINUSCULE) else "N")
        elif ch == "r":
            out.append("R")
        elif ch == "s":
            out.append("S")
        elif ch == "d":
            c = (D_UNCIAL_IN_AD if t == "ad" else
                 D_UNCIAL_BEFORE_ROUND if nxt in ROUND else D_UNCIAL_ELSEWHERE)
            out.append("d" if (mode == "none" or pick(c)) else "D")
        else:
            out.append(ch)
    return out


def edge_angle(pts) -> float:
    """An edge-on stroke: the nib turned into the stroke's own direction (a hairline)."""
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    return math.degrees(math.atan2(-(y1 - y0), x1 - x0))


def glyph(key: str, data: dict | None = None) -> dict:
    d = data or load()
    if key not in d["glyphs"]:
        raise KeyError(f"no fitted glyph for {key!r} (no instance in the training words)")
    return d["glyphs"][key]


def pen(unit: float = 1.0, data: dict | None = None, g: dict | None = None,
        disc_points: int = 12) -> RigidNib:
    """The rigid nib of the hand at `unit` sheet units per nib width.

    The pen is the one the shapes were fitted with (data["nib"]["pen_model"]): an elliptical
    nib W along the edge and f across it (the installed fit23), or, in fits without a record,
    a segment of W - f swelled by a disc of diameter f. f is the hairline floor,
    data["nib"]["floor_nibs"] (0 in fits made before the floor), so a stroke along the nib
    edge is f wide and one across it W. A glyph with a measured "weight" (written heavier
    than the text, e.g. the Et sign) uses its own width and floor."""
    d = data or load()
    w, f = 1.0, d["nib"].get("floor_nibs", 0.0)
    if g and g.get("weight"):
        w, f = g["weight"]["width_nibs"], g["weight"]["floor_nibs"]
    if d["nib"].get("pen_model") == "ellipse":       # the pen the shapes were fitted with
        return RigidNib(w * unit, thickness=f * unit, ellipse_points=32)
    return RigidNib((w - f) * unit, flex=f * unit, disc_points=disc_points)


def glyph_strokes(g: dict, unit: float = 1.0, origin=(0.0, 0.0), angle: float | None = None,
                  data: dict | None = None) -> list[Stroke]:
    """A glyph's strokes placed at `origin` (its left edge on the body top line)."""
    a0 = angle if angle is not None else (data or load())["nib"]["angle_deg"]
    out = []
    for i, st in enumerate(g["strokes"]):
        pts = [(px * unit + origin[0], py * unit + origin[1]) for px, py in st]
        a = edge_angle(pts) if i in g.get("edge_strokes", []) else a0
        out.append(Stroke(pts, angle=[(0, a)] * 2, smooth=len(pts) > 2))
    return out


def glyph_shapes(g: dict, unit: float = 1.0, origin=(0.0, 0.0), data: dict | None = None,
                 step: float = 0.4) -> list[dict]:
    """Rendered polygons of one glyph, drawn with its own pen."""
    d = data or load()
    tool = pen(unit, d, g)
    shapes = []
    for st in glyph_strokes(g, unit, origin, data=d):
        shapes += nib.render(sample(st, st.angle[0][1], step), tool)
    return shapes


def advance(k: str, data: dict | None = None) -> float:
    g = glyph(k, data)
    return g.get("measured_advance", g["advance"])


def word_shapes(text: str, unit: float = 1.0, origin=(0.0, 0.0), mode: str = "majority",
                seed: int = 0, data: dict | None = None, spacing: float = 1.0,
                step: float = 0.4, keys: str | list[str] | None = None,
                final_et: bool = False) -> tuple[list[dict], float]:
    """Rendered polygons of a word (each letter with its own pen) and its width in sheet
    units; letters advanced by the measured spacing. `keys` (glyph keys, e.g. "nondebeRe")
    gives the forms the scribe chose on the page instead of the engine's choice; final_et
    as in keys_for."""
    d = data or load()
    x, shapes = 0.0, []
    for k in (list(keys) if keys is not None else keys_for(text, mode, seed, final_et)):
        shapes += glyph_shapes(glyph(k, d), unit, (origin[0] + x * unit, origin[1]), d, step)
        x += advance(k, d) * spacing
    return shapes, x * unit


def word(text: str, unit: float = 1.0, origin=(0.0, 0.0), mode: str = "majority",
         seed: int = 0, data: dict | None = None, spacing: float = 1.0,
         final_et: bool = False) -> list[Stroke]:
    """Strokes for a word, letters advanced by the measured spacing. (Strokes carry no
    pen; to draw a word with each letter's own pen, use word_shapes.)"""
    d = data or load()
    x = 0.0
    out = []
    for k in keys_for(text, mode, seed, final_et):
        out += glyph_strokes(glyph(k, d), unit, (origin[0] + x * unit, origin[1]), data=d)
        x += advance(k, d) * spacing
    return out
