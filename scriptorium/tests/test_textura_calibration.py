"""Regression guard: the calibrated Textura must keep matching the repo's reference glyphs."""
import pathlib
import sys

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("PIL")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from calibration.fit_textura import REFS, ink_mask, iou, rasterize  # noqa: E402
from scriptorium.glyphs import textura  # noqa: E402

FLOORS = {"n.png": 0.95, "m.png": 0.95, "inodot.png": 0.90}


@pytest.mark.parametrize("image", FLOORS)
def test_reference_overlap(image):
    if not (REFS / image).exists():
        pytest.skip("reference image not present")
    strokes, w = textura.reference_strokes(image)
    t = ink_mask(REFS / image)
    assert iou(rasterize(strokes, w, t.shape), t) >= FLOORS[image]


def test_dot_is_a_near_square_nib_stamp():
    d = textura.load()["dot"]
    assert 0.9 < d["travel"] < 1.2
    assert 75 < abs(d["angle"] - d["heading"]) < 95     # moved ~perpendicular to the edge
