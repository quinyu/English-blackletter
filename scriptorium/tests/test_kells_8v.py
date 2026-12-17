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
    assert insular.keys_for("dominis") == ["D", "o", "m", "i", "N", "i", "S"]   # 28/60 < half
    assert insular.keys_for("diebus") == ["D", "i", "e", "b", "u", "S"]      # 19/49 < half
    assert insular.keys_for("potest") == ["p", "o", "t", "e", "$"]           # st ligature, 12/16
    assert insular.keys_for("seruire", mode="none") == ["S", "e", "R", "u", "i", "R", "e"]
    assert insular.keys_for("ad") == ["a", "d"]                              # 8/8
    draws = [insular.keys_for("de", mode="sample", seed=s)[0] for s in range(400)]
    assert 0.38 < draws.count("d") / 400 < 0.56                              # 28/60 = 0.47
    assert insular.keys_for("et") == ["&"]                                   # 41/41
    assert insular.keys_for("etandream")[0] == "&"                           # et run into the next word
    assert insular.keys_for("petram") == ["p", "%", "R", "a", "m"]           # joined e-t, 18/22
    assert "&" not in insular.keys_for("petet")                              # the Et sign is the word only
    assert insular.keys_for("petet", final_et=True) == ["p", "%", "&"]       # opt-in final -et (10v)
    assert insular.keys_for("apparet", final_et=True)[-1] == "&"
    assert insular.keys_for("et", final_et=True) == ["&"]
    assert insular.keys_for("petram", final_et=True) == ["p", "%", "R", "a", "m"]
    assert insular.keys_for("petet", mode="none", final_et=True) == ["p", "e", "t", "e", "t"]
    assert insular.keys_for("petram", mode="none") == ["p", "e", "t", "R", "a", "m"]
    assert insular.keys_for("non") == ["N", "o", "N"]                        # minuscule n 26/137
    ns = [k for s in range(300) for k in insular.keys_for("non", mode="sample", seed=s) if k in "nN"]
    assert 0.12 < ns.count("n") / len(ns) < 0.27
    assert insular.keys_for("non", mode="none") == ["N", "o", "N"]


def test_d_back_is_pulled():
    """The round d's back runs from its point, over the top, down to the bowl's foot."""
    back = insular.glyph("d")["strokes"][1]
    assert back[0][1] < back[-1][1] and back[0][0] < back[-1][0]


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


def test_placements_keep_writing_order():
    """No letter of a training word is placed left of the letter before it (fit_8v.fit_placement)."""
    pl = insular.load()["checks"]["placements_train"]
    for k, v in pl.items():
        xs = v["xs"]
        assert all(b >= a for a, b in zip(xs, xs[1:])), k
