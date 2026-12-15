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


def test_variant_choice():
    assert insular.keys_for("dominis") == ["d", "o", "m", "i", "N", "i", "S"]
    assert insular.keys_for("diebus") == ["D", "i", "e", "b", "u", "S"]      # 12/29 < half
    assert insular.keys_for("potest") == ["p", "o", "t", "e", "s", "t"]      # 9/12 > half
    assert insular.keys_for("seruire", mode="none") == ["S", "e", "R", "u", "i", "R", "e"]
    assert insular.keys_for("ad") == ["a", "d"]                              # 5/5
    draws = [insular.keys_for("de", mode="sample", seed=s)[0] for s in range(400)]
    assert 0.6 < draws.count("d") / 400 < 0.85                               # 13/18 = 0.72


def test_fit_carries_over_to_held_out_words():
    m = insular.load()["checks"]["means"]
    for page in m["placed"]:
        assert m["placed"][page] > m["unfitted_placed"][page]
        assert m["composed"][page] > m["unfitted_composed"][page]


def test_angle_check_is_recorded_as_flat():
    # The composed IoU barely moves with the nib angle: the angle comes from the
    # instrument, not from this fit. Guard that the record says so.
    by = insular.load()["checks"]["composed_mean_by_angle"]
    for page in by["16.0"]:
        vals = [v[page] for v in by.values()]
        assert max(vals) - by["16.0"][page] < 0.01


def test_every_glyph_renders():
    from scriptorium.skeleton import Stroke
    d = insular.load()
    for k, g in d["glyphs"].items():
        for st in g["strokes"]:
            pts = [(x * 5, y * 5) for x, y in st]
            assert nib.render(sample(Stroke(pts, smooth=len(pts) > 2), 16, 0.5), RigidNib(5)), k
