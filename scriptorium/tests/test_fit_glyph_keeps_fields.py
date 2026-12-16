"""The glyph fit must keep every field of a glyph it does not fit (weight, edge, advance).

Regression: fit_glyph rebuilt candidate glyphs from strokes, advance and edge only, so the
Et's measured weight was dropped from every candidate it scored and from the result
(fit14 and fit15 were fitted without it).
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from calibration.kells import fit_8v as F  # noqa: E402
from calibration.kells.insular_init import INIT, WEIGHT  # noqa: E402


class _Word:
    keys = "&"
    target = np.ones((4, 4), bool)


def test_fit_glyph_keeps_weight_in_candidates_and_result():
    m = F.Model(F.to_glyphs({"&": INIT["&"]}))
    seen = []

    def letter_mask(word, i, glyph=None):
        seen.append((glyph or m.g[word.keys[i]]).get("weight"))
        return np.zeros((4, 4), bool)

    m.letter_mask = letter_mask
    m.fit_glyph("&", [_Word()], iters=5, step=0.1)
    assert seen and all(w == WEIGHT["&"] for w in seen)
    assert m.g["&"]["weight"] == WEIGHT["&"]
    assert m.g["&"]["edge"] == F.to_glyphs({"&": INIT["&"]})["&"]["edge"]


def test_fit_file_round_trip_keeps_weight_and_edge():
    g = F.to_glyphs(INIT)
    fit = {"glyphs": {k: F.glyph_record(v) for k, v in g.items()}}
    back = F.glyphs_from_fit(fit)
    for k, v in g.items():
        assert back[k]["weight"] == v["weight"], k
        assert list(back[k]["edge"]) == list(v["edge"]), k
        assert back[k]["strokes"] == [[(round(x, 3), round(y, 3)) for x, y in s] for s in v["strokes"]], k
