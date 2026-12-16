"""Rigid-nib backend: exact swept-area geometry.

The nib is a line segment of length `width` centred on the writing point, oriented at the
(possibly time-varying) nib angle. The mark is the union over consecutive samples of the
convex hull of the two nib positions. That is exact for a straight step with a linearly
changing pose and converges as the step shrinks, so contrast, twisting and pen-angle
behaviour come out of the geometry with no special cases.
"""
from __future__ import annotations
import math

from ..geometry import Point, convex_hull
from ..skeleton import PenState
from ..tools import RigidNib

_DISCS: dict[int, list[Point]] = {}


def _disc(n: int) -> list[Point]:
    if n not in _DISCS:
        _DISCS[n] = [(math.cos(2 * k * math.pi / n), math.sin(2 * k * math.pi / n)) for k in range(n)]
    return _DISCS[n]


def footprint(s: PenState, nib: RigidNib) -> list[Point]:
    ex, ey = math.cos(s.angle), -math.sin(s.angle)   # page angle -> SVG (y-down)
    hw = nib.width / 2
    ends = [(s.x + hw * ex, s.y + hw * ey), (s.x - hw * ex, s.y - hw * ey)]
    if nib.flex <= 0:
        return ends
    r = nib.flex * max(s.pressure, 0.0) / 2       # segment (+) disc = swelled nib
    return [(cx + r * u, cy + r * v) for cx, cy in ends for u, v in _disc(nib.disc_points)]


def analytic_width(s: PenState, nib: RigidNib) -> float:
    """Mark width perpendicular to travel for a hard broad edge: w * |sin(heading - angle)|."""
    return nib.width * abs(math.sin(s.heading - s.angle))


def render(states: list[PenState], nib: RigidNib) -> list[dict]:
    shapes = []
    for a, b in zip(states, states[1:]):
        shapes.append({"type": "polygon", "points": convex_hull(footprint(a, nib) + footprint(b, nib))})
    return shapes
