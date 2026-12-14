"""Textura quadrata glyphs built from the calibrated minim in data/hands/latin_textura.json.

All coordinates are in nib widths (y down from the top ruling); pass `unit` to scale
and `origin` to place. The minim, the hairline join and the dot are the only primitives;
n, m and dotless i are compositions, which is how the letters are actually written.
"""
from __future__ import annotations
import json
import math
import pathlib

from ..skeleton import Stroke, vertex_keys

DATA = pathlib.Path(__file__).resolve().parents[2] / "data" / "hands" / "latin_textura.json"


def load() -> dict:
    return json.loads(DATA.read_text())


def _xf(pts, unit, origin, dx=0.0):
    return [((x + dx) * unit + origin[0], y * unit + origin[1]) for x, y in pts]


def minims(count: int, unit: float = 1.0, origin=(0.0, 0.0), period: float | None = None,
           data: dict | None = None) -> list[Stroke]:
    d = data or load()
    per = d["minim_period"] if period is None else period
    out = []
    for k in range(count):
        if k:
            join = _xf(d["join"]["points"], unit, origin, (k - 1) * per)
            out.append(Stroke(join, angle=[(0, d["join"]["angle"])] * 2, smooth=False))
        pts = _xf(d["minim"]["points"], unit, origin, k * per)
        out.append(Stroke(pts, angle=vertex_keys(pts, d["minim"]["angles"]), smooth=False))
    return out


def dot(center, unit: float = 1.0, data: dict | None = None) -> Stroke:
    d = (data or load())["dot"]
    h = math.radians(d["heading"])
    half = 0.5 * d["travel"] * unit
    cx, cy = center
    return Stroke([(cx - half * math.cos(h), cy + half * math.sin(h)),
                   (cx + half * math.cos(h), cy - half * math.sin(h))],
                  angle=[(0, d["angle"])] * 2, smooth=False)


GLYPHS = {
    "ı": lambda **kw: minims(1, **kw),   # dotless i
    "n": lambda **kw: minims(2, **kw),
    "m": lambda **kw: minims(3, **kw),
}


def dotted_circle(center, unit: float = 1.0, data: dict | None = None) -> list[Stroke]:
    """U+25CC as drawn in dotcirc.png: eight nib dots on a ring."""
    d = data or load()
    return [dot((center[0] + x * unit, center[1] + y * unit), unit, d) for x, y in d["dot"]["ring"]]


def reference_strokes(image: str, data: dict | None = None):
    """Strokes placed exactly over a reference image (full-res px), plus the nib width."""
    d = data or load()
    pl = d["placements"][image]
    w = d["nib_width_px"]
    s = pl["scale"]
    ox, oy = d["origin_px"]
    strokes = minims(pl["minims"], unit=w * s, origin=(ox * s + pl["dx"], oy * s + pl["dy"]),
                     period=pl["period_px"] / w, data=d)
    return strokes, w * s


def report():
    from calibration.fit_textura import REFS, ink_mask, iou, rasterize
    d = load()
    for image in d["placements"]:
        st, w = reference_strokes(image, d)
        t = ink_mask(REFS / image)
        print(f"{image}: IoU {iou(rasterize(st, w, t.shape), t):.4f}")
