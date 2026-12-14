"""Small, dependency-free geometry helpers."""
from __future__ import annotations
import math

Point = tuple[float, float]


def catmull_rom(points: list[Point], per_segment: int = 24) -> list[Point]:
    """Centripetal Catmull-Rom through all control points (no overshoot loops)."""
    if len(points) < 2:
        return list(points)
    p = [points[0], *points, points[-1]]
    out: list[Point] = []

    def tj(ti, a, b):
        return ti + max(math.dist(a, b), 1e-9) ** 0.5

    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        t0 = 0.0
        t1 = tj(t0, p0, p1)
        t2 = tj(t1, p1, p2)
        t3 = tj(t2, p2, p3)
        for k in range(per_segment):
            t = t1 + (t2 - t1) * k / per_segment
            def lerp(a, b, ta, tb):
                w = (t - ta) / (tb - ta)
                return (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w)
            a1 = lerp(p0, p1, t0, t1); a2 = lerp(p1, p2, t1, t2); a3 = lerp(p2, p3, t2, t3)
            b1 = lerp(a1, a2, t0, t2); b2 = lerp(a2, a3, t1, t3)
            out.append(lerp(b1, b2, t1, t2))
    out.append(points[-1])
    return out


def resample(poly: list[Point], step: float) -> tuple[list[Point], list[float]]:
    """Evenly spaced points along a polyline, plus normalized arc length t in [0,1]."""
    if len(poly) < 2:
        return list(poly), [0.0] * len(poly)
    seg = [math.dist(poly[i], poly[i + 1]) for i in range(len(poly) - 1)]
    total = sum(seg)
    if total == 0:
        return [poly[0]], [0.0]
    n = max(2, int(math.ceil(total / step)) + 1)
    out, ts = [], []
    i, acc = 0, 0.0
    for k in range(n):
        s = total * k / (n - 1)
        while i < len(seg) - 1 and acc + seg[i] < s:
            acc += seg[i]; i += 1
        w = 0.0 if seg[i] == 0 else (s - acc) / seg[i]
        a, b = poly[i], poly[i + 1]
        out.append((a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w))
        ts.append(s / total)
    return out, ts


def convex_hull(pts: list[Point]) -> list[Point]:
    """Andrew's monotone chain."""
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for q in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    for q in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    return lower[:-1] + upper[:-1]
