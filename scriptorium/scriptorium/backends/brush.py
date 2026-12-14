"""Brush backend: parametric bristle model.

Not a full soft-body simulation. It models the four behaviours that dominate how a
brush mark looks, behind an interface a real physics model can later replace:

1. Splay      - contact half-width grows with pressure (r = radius * p^0.8).
2. Trailing   - the bristle belly trails behind the writing point along a *lagged* tip
                direction, so the tip swings round corners instead of turning instantly.
3. Depletion  - each bristle carries its own ink and loses it with distance * pressure.
4. Dry brush  - low-ink bristles skip in runs (feibai); faster strokes skip more.
"""
from __future__ import annotations
import math
import random

from ..skeleton import PenState
from ..tools import Brush


def render(states: list[PenState], brush: Brush) -> list[dict]:
    if len(states) < 2:
        return []
    rng = random.Random(brush.seed)
    n = brush.bristles
    # Bristle layout in the brush frame: u across (-1..1), v along the belly (0 tip-side .. 1).
    across = sorted(rng.uniform(-1, 1) for _ in range(n))
    along = [rng.random() ** 1.5 for _ in range(n)]
    ink = [brush.ink * rng.uniform(0.75, 1.25) for _ in range(n)]
    wet = [True] * n
    tx, ty = -states[0].dx, -states[0].dy            # tip trails opposite to travel
    prev: list[tuple[float, float] | None] = [None] * n
    shapes: list[dict] = []

    for s in states:
        # Lagged tip direction (stiffness): blend toward "behind the motion".
        tx += (-s.dx - tx) * brush.follow
        ty += (-s.dy - ty) * brush.follow
        m = math.hypot(tx, ty) or 1.0
        tx, ty = tx / m, ty / m
        nx, ny = -ty, tx
        p = max(s.pressure, 0.0)
        r = brush.radius * p ** 0.8
        length = r * brush.elongation
        bw = max(0.25, 2.2 * 2 * r / n)

        for i in range(n):
            u, v = across[i], along[i]
            taper = (1 - v) ** 0.7                    # belly narrows toward the trailing tip
            x = s.x + nx * u * r * taper + tx * v * length
            y = s.y + ny * u * r * taper + ty * v * length
            last = prev[i]
            prev[i] = (x, y)
            if last is None or p <= 0.02:
                continue
            seg = math.dist(last, (x, y))
            ink[i] = max(0.0, ink[i] - brush.deposit * seg * (0.3 + p))
            # Wet/dry as a two-state run process so dry streaks are coherent, not speckle.
            level = ink[i] / (brush.dry_at * max(s.speed, 0.2))
            if level >= 1:
                wet[i] = True
            else:
                flip = 0.08 if wet[i] else 0.06
                if rng.random() < flip:
                    wet[i] = rng.random() < level
            if not wet[i] or ink[i] <= 0:
                continue
            opacity = min(1.0, 0.35 + 0.65 * ink[i] / brush.ink)
            shapes.append({"type": "line", "a": last, "b": (x, y), "width": bw, "opacity": opacity})
    return shapes
