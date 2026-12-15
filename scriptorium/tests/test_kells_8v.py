"""The Kells 8v hand file and its variant rules."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from scriptorium.glyphs import insular  # noqa: E402
from scriptorium.backends import nib  # noqa: E402
from scriptorium.skeleton import sample  # noqa: E402
from scriptorium.tools import RigidNib  # noqa: E402

if not insular.DATA.exists():
    pytest.skip("hand file not fitted yet", allow_module_level=True)


def test_variant_rules():
    assert insular.keys_for("dominis") == ["d", "o", "m", "i", "N", "i", "S"]
    assert insular.keys_for("diebus") == ["D", "i", "e", "b", "u", "S"]
    assert insular.keys_for("potest") == ["p", "o", "t", "e", "s", "t"]
    assert insular.keys_for("seruire", rules=False) == ["S", "e", "R", "u", "i", "R", "e"]


def test_fit_carries_over_to_held_out_words():
    c = insular.load()["checks"]
    assert c["iou_test_mean"] > c["iou_test_unfitted_mean"]
    # the measured nib angle should not be beaten by a clearly different one
    by = {float(k): v for k, v in c["iou_test_composed_mean_by_angle"].items()}
    assert max(by.values()) - by[16.0] < 0.01


def test_every_glyph_renders():
    from scriptorium.skeleton import Stroke
    d = insular.load()
    for k, g in d["glyphs"].items():
        for st in g["strokes"]:
            pts = [(x * 5, y * 5) for x, y in st]
            assert nib.render(sample(Stroke(pts, smooth=len(pts) > 2), 16, 0.5), RigidNib(5)), k
