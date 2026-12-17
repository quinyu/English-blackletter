"""The hairline floor: the engine's swelled nib against the instrument's pen model."""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from scriptorium.backends import nib  # noqa: E402
from scriptorium.glyphs import insular  # noqa: E402
from scriptorium.skeleton import Stroke, sample  # noqa: E402
from scriptorium.tools import RigidNib  # noqa: E402


def rendered_width(tool, heading_deg, angle_deg=16.0, length=200.0):
    """Width of a straight rendered stroke, measured across its middle."""
    h = math.radians(heading_deg)
    dx, dy = math.cos(h), -math.sin(h)
    st = Stroke([(0, 0), (length * dx, length * dy)], angle=[(0, angle_deg)] * 2, smooth=False)
    shapes = nib.render(sample(st, angle_deg, 0.5), tool)
    nx, ny = -dy, dx                                   # unit normal to travel
    mid = [s for s in shapes if abs(np.mean([p[0] * dx + p[1] * dy for p in s["points"]]) - length / 2) < 5]
    proj = [p[0] * nx + p[1] * ny for s in mid for p in s["points"]]
    return max(proj) - min(proj)


def test_floor_matches_instrument_model():
    """Segment W - f plus a disc of f: f wide along the nib, W across, and within 0.1 W of
    sqrt((W sin)^2 + f^2) in between (the instrument's model, calibration/broadnib.py)."""
    W, f, a = 9.33, 1.976, 16.0
    tool = RigidNib(W - f, flex=f, disc_points=48)
    for h in range(0, 180, 15):
        want = math.sqrt((W * math.sin(math.radians(h - a))) ** 2 + f * f)
        got = rendered_width(tool, h, a)
        assert abs(got - want) < 0.1 * W, (h, got, want)
    assert abs(rendered_width(tool, a, a) - f) < 0.05 * W
    assert abs(rendered_width(tool, a + 90, a) - W) < 0.05 * W


def test_coarse_disc_is_close():
    """The fitter's 6-point disc stays within 0.15 of the floor's diameter of a fine one."""
    W, f = 4.665, 0.988            # 10r at the fit resolution (SCALE 0.5)
    for h in (0, 16, 45, 100):
        fine = rendered_width(RigidNib(W - f, flex=f, disc_points=48), h)
        coarse = rendered_width(RigidNib(W - f, flex=f, disc_points=6), h)
        assert abs(fine - coarse) < 0.15 * f


def test_pen_weight_and_floor():
    data = {"nib": {"angle_deg": 16.0, "floor_nibs": 0.2}}
    p = insular.pen(10.0, data)
    assert math.isclose(p.width + p.flex, 10.0) and math.isclose(p.flex, 2.0)
    g = {"weight": {"width_nibs": 1.19, "floor_nibs": 0.34}}
    q = insular.pen(10.0, data, g)
    assert math.isclose(q.width + q.flex, 11.9) and math.isclose(q.flex, 3.4)
    assert insular.pen(10.0, {"nib": {"angle_deg": 16.0}}).flex == 0.0   # fits before the floor


def test_word_shapes_advance():
    d = insular.load()
    _, width = insular.word_shapes("petram", 6.0, data=d)
    want = sum(insular.advance(k, d) for k in insular.keys_for("petram")) * 6.0
    assert math.isclose(width, want)


def test_swelled_step_hull_equals_reference():
    """render's edge-merge (hull of ends (+) disc) gives the same polygon as the hull of all
    swelled points, including zero-length and turning steps."""
    import random
    from scriptorium.geometry import convex_hull
    from scriptorium.skeleton import PenState
    rnd = random.Random(1)
    for trial in range(3000):
        tool = RigidNib(rnd.uniform(0.5, 6), flex=rnd.uniform(0.1, 2), disc_points=rnd.choice([5, 6, 12]))
        a = PenState(rnd.uniform(0, 50), rnd.uniform(0, 50), 0, rnd.uniform(0, 3.2), 1.0, 1, 0, 0)
        b = a if trial % 7 == 0 else PenState(a.x + rnd.uniform(-2, 2), a.y + rnd.uniform(-2, 2), 0,
                                               rnd.uniform(0, 3.2), 1.0, 1, 0, 0)
        ref = convex_hull(nib.footprint(a, tool) + nib.footprint(b, tool))
        assert set(nib.render([a, b], tool)[0]["points"]) == set(ref)


def test_elliptical_nib_matches_instrument_model():
    """A nib with thickness f (elliptical footprint W x f) is within 2.5% of
    sqrt((W sin)^2 + f^2) in every direction, where the swelled segment is up to 30% over."""
    W, f, a = 10.74, 1.699, 15.0                   # 11r
    ell = RigidNib(W, thickness=f, ellipse_points=64)
    seg = RigidNib(W - f, flex=f, disc_points=48)
    worst_seg = 0.0
    for h in range(0, 180, 5):
        want = math.sqrt((W * math.sin(math.radians(h - a))) ** 2 + f * f)
        assert abs(rendered_width(ell, h, a) / want - 1) < 0.025, h
        worst_seg = max(worst_seg, rendered_width(seg, h, a) / want - 1)
    assert worst_seg > 0.2       # the reason for the ellipse


def test_elliptical_step_hull_equals_reference():
    """render's fast path (segment (+) ellipse) gives the same polygon as the hull of the two
    elliptical footprints, for steps at one pose, including zero-length steps."""
    import random
    from scriptorium.geometry import convex_hull
    from scriptorium.skeleton import PenState
    rnd = random.Random(2)
    for trial in range(2000):
        tool = RigidNib(rnd.uniform(0.5, 6), thickness=rnd.uniform(0.1, 2), ellipse_points=rnd.choice([8, 16, 32]))
        ang = rnd.uniform(0, 3.2)
        a = PenState(rnd.uniform(0, 50), rnd.uniform(0, 50), 0, ang, 1.0, 1, 0, 0)
        b = a if trial % 7 == 0 else PenState(a.x + rnd.uniform(-2, 2), a.y + rnd.uniform(-2, 2), 0, ang, 1.0, 1, 0, 0)
        ref = convex_hull(nib.footprint(a, tool) + nib.footprint(b, tool))
        got = convex_hull(nib.render([a, b], tool)[0]["points"])
        assert len(got) == len(ref) and all(math.dist(p, q) < 1e-9 for p, q in zip(sorted(got), sorted(ref)))
