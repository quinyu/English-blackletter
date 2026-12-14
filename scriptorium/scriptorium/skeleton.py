"""Tool-agnostic kinematics: the path of the writing point and the pen's state along it.

Conventions
-----------
* Coordinates are SVG-style: x right, y DOWN. One unit is arbitrary (demos use ~100/em).
* Angles are in degrees, measured counter-clockwise from the baseline as a calligrapher
  reads them on the page (i.e. y-up), so "30 degree nib" means what a scribe means.
* Schedules (angle, pressure, speed) are keyframes over normalized arc length t in [0,1].
  This is what lets a rigid nib *twist* during a stroke (Arabic, some Greek/Cyrillic hands)
  and a brush press/lift (CJK), with no change to the path itself.
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field

from .geometry import Point, catmull_rom, resample

Keys = list[tuple[float, float]]


def interp(keys: Keys, t: float) -> float:
    """Piecewise-smoothstep interpolation of (t, value) keyframes."""
    if not keys:
        raise ValueError("empty keyframes")
    keys = sorted(keys)
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            w = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
            w = w * w * (3 - 2 * w)
            return v0 + (v1 - v0) * w
    return keys[-1][1]


def vertex_keys(points: list[Point], values: list[float]) -> Keys:
    """Keyframes pinned to the skeleton's vertices (by arc length), one value per vertex.

    Use with smooth=False polylines, e.g. to give each corner of a blackletter minim its
    own nib angle.
    """
    if len(points) != len(values):
        raise ValueError("one value per vertex")
    d = [0.0]
    for a, b in zip(points, points[1:]):
        d.append(d[-1] + math.dist(a, b))
    total = d[-1] or 1.0
    return [(di / total, v) for di, v in zip(d, values)]


@dataclass
class Stroke:
    points: list[Point]                  # skeleton (ductus) control points, in writing order
    angle: Keys | None = None            # nib/brush-axis angle schedule (deg); None = hand default
    pressure: Keys = field(default_factory=lambda: [(0.0, 1.0), (1.0, 1.0)])
    speed: Keys = field(default_factory=lambda: [(0.0, 1.0), (1.0, 1.0)])
    smooth: bool = True                  # spline through points (False = straight polyline)

    def translated(self, dx: float, dy: float, scale: float = 1.0) -> "Stroke":
        return Stroke([(x * scale + dx, y * scale + dy) for x, y in self.points],
                      self.angle, self.pressure, self.speed, self.smooth)


@dataclass
class PenState:
    x: float
    y: float
    t: float          # normalized arc length
    angle: float      # radians, page convention (CCW from baseline, y-up)
    pressure: float   # 0..1+
    speed: float      # relative; 1 = nominal
    dx: float         # unit direction of travel (SVG coords)
    dy: float

    @property
    def heading(self) -> float:
        """Direction of travel in page convention (radians, CCW, y-up)."""
        return math.atan2(-self.dy, self.dx)


def sample(stroke: Stroke, default_angle_deg: float = 0.0, step: float = 0.5) -> list[PenState]:
    path = catmull_rom(stroke.points) if stroke.smooth and len(stroke.points) > 2 else stroke.points
    pts, ts = resample(list(path), step)
    angle_keys = stroke.angle or [(0.0, default_angle_deg), (1.0, default_angle_deg)]
    states = []
    for i, ((x, y), t) in enumerate(zip(pts, ts)):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        d = math.dist(a, b) or 1.0
        states.append(PenState(
            x, y, t,
            math.radians(interp(angle_keys, t)),
            interp(stroke.pressure, t),
            interp(stroke.speed, t),
            (b[0] - a[0]) / d, (b[1] - a[1]) / d,
        ))
    return states
