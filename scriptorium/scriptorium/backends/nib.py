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


_ELLIPSES: dict[tuple, list[Point]] = {}


def _ellipse(angle: float, nib: RigidNib) -> list[Point]:
    """The elliptical footprint about the origin (axes width along the nib edge, thickness
    across it), counter-clockwise from its lowest point, as minkowski takes it."""
    key = (round(angle, 9), nib.width, nib.thickness, nib.ellipse_points)
    if key not in _ELLIPSES:
        ex, ey = math.cos(angle), -math.sin(angle)
        nx, ny = -ey, ex
        a, b, n = nib.width / 2, nib.thickness / 2, nib.ellipse_points
        pts = [(a * math.cos(t) * ex + b * math.sin(t) * nx, a * math.cos(t) * ey + b * math.sin(t) * ny)
               for t in (2 * math.pi * k / n for k in range(n))]
        _ELLIPSES[key] = _from_lowest(convex_hull(pts))
        if len(_ELLIPSES) > 20000:
            _ELLIPSES.clear()
    return _ELLIPSES[key]


def footprint(s: PenState, nib: RigidNib) -> list[Point]:
    if nib.thickness > 0:
        pts = [(s.x + u, s.y + v) for u, v in _ellipse(s.angle, nib)]
        if nib.flex <= 0:
            return pts
        r = nib.flex * max(s.pressure, 0.0) / 2
        return [(px + r * u, py + r * v) for px, py in pts for u, v in _disc(nib.disc_points)]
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


def _ends(s: PenState, nib: RigidNib) -> list[Point]:
    ex, ey = math.cos(s.angle), -math.sin(s.angle)
    hw = nib.width / 2
    return [(s.x + hw * ex, s.y + hw * ey), (s.x - hw * ex, s.y - hw * ey)]


def _from_lowest(poly: list[Point]) -> list[Point]:
    k = min(range(len(poly)), key=lambda i: (poly[i][1], poly[i][0]))
    return poly[k:] + poly[:k]


def minkowski(P: list[Point], Q: list[Point], q_from_lowest: bool = False) -> list[Point]:
    """Minkowski sum of two convex polygons, both counter-clockwise in raw coordinates (as
    convex_hull returns them): the edge-merge, O(len P + len Q). P may be a 1- or 2-gon."""
    P = _from_lowest(P)
    if not q_from_lowest:
        Q = _from_lowest(Q)
    n, m = len(P), len(Q)
    if n == 1:
        return [(P[0][0] + qx, P[0][1] + qy) for qx, qy in Q]
    out, i, j = [], 0, 0
    while i < n or j < m:
        p, q = P[i % n], Q[j % m]
        out.append((p[0] + q[0], p[1] + q[1]))
        pn, qn = P[(i + 1) % n], Q[(j + 1) % m]
        cr = (pn[0] - p[0]) * (qn[1] - q[1]) - (pn[1] - p[1]) * (qn[0] - q[0])
        if cr >= 0 and i < n:
            i += 1
        if cr <= 0 and j < m:
            j += 1
    return out


def render(states: list[PenState], nib: RigidNib) -> list[dict]:
    """Swept hull of each step. With a flex disc and the same pressure at both ends of a
    step, hull(ends + disc) = hull(ends) (+) disc, which is built by an edge merge instead of
    a hull of 4 x disc_points points (the same polygon, about 2.5x faster in the Kells fit).

    Not bit-identical to the full hull on degenerate steps: where the pen moves along its own
    edge (an edge-on stroke), the four ends are collinear to within rounding, and which
    near-collinear vertices (1e-15 off the line) survive differs between the two ways. Such a
    step can flip a boundary pixel. Measured on the Kells baseline: 5 of 192 word scores
    moved, by 0.0001-0.0027 IoU; page means by at most 0.0001."""
    shapes = []
    disc = _disc(nib.disc_points) if nib.flex > 0 else None
    scaled: dict[float, list[Point]] = {}
    for a, b in zip(states, states[1:]):
        if nib.thickness > 0 and nib.flex <= 0 and a.angle == b.angle:
            # same pose at both ends: hull(E + pa, E + pb) = segment(pa, pb) (+) E
            seg = convex_hull([(a.x, a.y), (b.x, b.y)])
            pts = minkowski(seg, _ellipse(a.angle, nib), q_from_lowest=True)
        elif disc is not None and a.pressure == b.pressure and nib.thickness <= 0:
            r = nib.flex * max(a.pressure, 0.0) / 2
            hull = convex_hull(_ends(a, nib) + _ends(b, nib))
            if r > 0:
                if r not in scaled:
                    scaled[r] = _from_lowest([(r * u, r * v) for u, v in disc])
                pts = minkowski(hull, scaled[r], q_from_lowest=True)
            else:
                pts = hull
        else:
            pts = convex_hull(footprint(a, nib) + footprint(b, nib))
        shapes.append({"type": "polygon", "points": pts})
    return shapes
