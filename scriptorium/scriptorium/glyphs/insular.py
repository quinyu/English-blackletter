"""Insular majuscule after the main hand of the Book of Kells, fol. 8v.

Skeletons are fitted to whole words of that page (calibration/kells/fit_8v.py) and stored
in data/hands/kells_8v_majuscule.json. Units are nib widths, y down, the body running from
y=0 to y=body_nibs; the nib angle is the one measured on the page.

Letter forms are chosen per position by the variant rules observed on 8v
(notes/book-of-kells.md, 8v). The rules are counts on one page, not a grammar of the
script: pass rules=False to get one form per letter.

    from scriptorium.glyphs import insular
    strokes = insular.word("dominis", unit=10, origin=(0, 50))
"""
from __future__ import annotations
import json
import pathlib

from ..skeleton import Stroke

DATA = pathlib.Path(__file__).resolve().parents[2] / "data" / "hands" / "kells_8v_majuscule.json"
ROUND_AFTER_D = set("aeo")


def load() -> dict:
    return json.loads(DATA.read_text())


def keys_for(text: str, rules: bool = True) -> list[str]:
    """Map text to glyph keys with the 8v choices.

    n, r: always majuscule N, R (no minuscule form occurs on 8v).
    s: long s before t (4 of 5 on 8v), round S otherwise.
    d: uncial (round-backed) before a, e, o (5 of 5 on 8v); upright otherwise
       (9 of 14; the exceptions crowd line ends).
    """
    out = []
    t = text.lower()
    for i, ch in enumerate(t):
        nxt = t[i + 1] if i + 1 < len(t) else ""
        if ch == "n":
            out.append("N")
        elif ch == "r":
            out.append("R")
        elif ch == "s":
            out.append("s" if rules and nxt == "t" else "S")
        elif ch == "d":
            out.append("d" if (not rules or nxt in ROUND_AFTER_D) else "D")
        else:
            out.append(ch)
    return out


def glyph(key: str, data: dict | None = None) -> dict:
    d = data or load()
    if key not in d["glyphs"]:
        raise KeyError(f"no fitted glyph for {key!r} (8v gives no instance in the training words)")
    return d["glyphs"][key]


def word(text: str, unit: float = 1.0, origin=(0.0, 0.0), rules: bool = True,
         data: dict | None = None, spacing: float = 1.0) -> list[Stroke]:
    """Strokes for a word, letters advanced by the spacing measured on 8v."""
    d = data or load()
    x = 0.0
    out = []
    for k in keys_for(text, rules):
        g = glyph(k, d)
        for st in g["strokes"]:
            pts = [((px + x) * unit + origin[0], py * unit + origin[1]) for px, py in st]
            out.append(Stroke(pts, angle=[(0, d["nib"]["angle_deg"])] * 2, smooth=len(pts) > 2))
        x += g.get("measured_advance", g["advance"]) * spacing
    return out
