"""Insular majuscule after the main hand (Hand A) of the Book of Kells, fols 8v-10r.

Skeletons are fitted to whole words of those pages (calibration/kells/fit_kells.py) and
stored in data/hands/kells_8v_majuscule.json. Units are nib widths, y down, the body
running from y=0 to y=body_nibs; the nib angle is the one measured on the pages.

Letter forms vary freely in this hand. The choice of d and s forms follows the counts
observed on 8v, 9r, 9v and 10r (data/kells/f0*_variants.json): a tendency,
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

from ..skeleton import Stroke

DATA = pathlib.Path(__file__).resolve().parents[2] / "data" / "hands" / "kells_8v_majuscule.json"
ROUND = set("aeo")

# Observed counts, 8v + 9r + 9v + 10r: (uses of the first form, instances).
D_UNCIAL_BEFORE_ROUND = (16, 28)   # uncial d before a, e, o (8v 5/5, 9r 4/7, 9v 4/6, 10r 3/10)
D_UNCIAL_IN_AD = (6, 6)            # the word "ad" (8v 1, 9r 1, 9v 3, 10r 1): always uncial
D_UNCIAL_ELSEWHERE = (13, 33)      # other contexts, "ad" left out (upright 20 of 33)
LONG_S_BEFORE_T = (9, 13)          # st ligature "$" (long s joined to t; 8v 4/5, 9r 0/2, 9v 5/5,
                                   # 10r 0/1); round S elsewhere, standing apart from t
# The Et sign ("&") stands for the word et ("and") only, never for the letters e+t inside
# a word (the user's correction after 10r; "p&&" for petet would be wrong). The scribe
# writes et run together with the next word, so "et" at the start of a written group is
# taken as the word. Inside a word the e is joined to the t's crossbar instead ("%").
ET_WORD = (13, 13)                 # the word et as the Et sign (10r 13/13)
ET_JOINED_IN_WORD = (13, 16)       # e joined to t inside a word, 8v-10r: nazareth, petrum,
                                   # caetera, superpetram, petri, de te(loneo), bethsaida,
                                   # petunt, petram, petrum, petunt, petri, superpetram;
                                   # plain in cauete, profetae, rete


def load() -> dict:
    return json.loads(DATA.read_text())


def keys_for(text: str, mode: str = "majority", seed: int = 0) -> list[str]:
    """Map text to glyph keys. n and r are always N and R (no minuscule form seen);
    "et" opening the text is the word et, written with the Et sign "&"; e+t inside a word
    may be joined ("%"); s+t may become the st ligature "$". A word that merely begins
    with et (etiam, etenim) would be taken for the conjunction; none is seen in this hand
    yet, so that case is not modelled."""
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
        elif ch == "e" and nxt == "t" and i > 0 and mode != "none" and pick(ET_JOINED_IN_WORD):
            out.append("%")
            skip = True
        elif ch == "s" and nxt == "t" and mode != "none" and pick(LONG_S_BEFORE_T):
            out.append("$")
            skip = True
        elif ch == "n":
            out.append("N")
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


def word(text: str, unit: float = 1.0, origin=(0.0, 0.0), mode: str = "majority",
         seed: int = 0, data: dict | None = None, spacing: float = 1.0) -> list[Stroke]:
    """Strokes for a word, letters advanced by the spacing measured on 8v."""
    d = data or load()
    x = 0.0
    out = []
    for k in keys_for(text, mode, seed):
        g = glyph(k, d)
        for i, st in enumerate(g["strokes"]):
            pts = [((px + x) * unit + origin[0], py * unit + origin[1]) for px, py in st]
            a = edge_angle(pts) if i in g.get("edge_strokes", []) else d["nib"]["angle_deg"]
            out.append(Stroke(pts, angle=[(0, a)] * 2, smooth=len(pts) > 2))
        x += g.get("measured_advance", g["advance"]) * spacing
    return out
