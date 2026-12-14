import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from scriptorium import Brush, RigidNib, Stroke, sample
from scriptorium.backends import brush, nib
from scriptorium.skeleton import interp


def _thickness_y(shapes):
    ys = [y for s in shapes for _, y in s["points"]]
    return max(ys) - min(ys)


def test_horizontal_stroke_flat_nib_is_hairline():
    shapes = nib.render(sample(Stroke([(0, 0), (100, 0)]), 0), RigidNib(10))
    assert _thickness_y(shapes) < 1e-6


def test_horizontal_stroke_vertical_nib_is_full_width():
    shapes = nib.render(sample(Stroke([(0, 0), (100, 0)]), 90), RigidNib(10))
    assert abs(_thickness_y(shapes) - 10) < 1e-6


def test_analytic_width_matches_formula():
    s = sample(Stroke([(0, 0), (0, 100)]), 30)[10]    # straight down the page
    assert abs(nib.analytic_width(s, RigidNib(10)) - 10 * abs(math.sin(math.radians(-90 - 30)))) < 1e-6


def test_angle_schedule_twists_nib():
    st = sample(Stroke([(0, 0), (100, 0)], angle=[(0, 70), (1, 20)]), 0)
    assert math.isclose(math.degrees(st[0].angle), 70) and math.isclose(math.degrees(st[-1].angle), 20)


def test_interp_endpoints_and_clamp():
    k = [(0, 1.0), (1, 3.0)]
    assert interp(k, -1) == 1.0 and interp(k, 2) == 3.0 and interp(k, 0.5) == 2.0


def _brush_span(p):
    shapes = brush.render(sample(Stroke([(0, 0), (200, 0)], pressure=[(0, p), (1, p)]), 0),
                          Brush(deposit=0.0))
    ys = [pt[1] for s in shapes for pt in (s["a"], s["b"])]
    return max(ys) - min(ys)


def test_brush_spreads_with_pressure():
    assert _brush_span(1.0) > 1.5 * _brush_span(0.4)


def test_brush_runs_dry():
    shapes = brush.render(sample(Stroke([(0, 0), (2000, 0)]), 0), Brush(deposit=0.01))
    first = sum(1 for s in shapes if s["a"][0] < 200)
    last = sum(1 for s in shapes if s["a"][0] > 1800)
    assert last < first * 0.2
