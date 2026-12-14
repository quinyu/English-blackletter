"""Fit the Textura hand to the reference glyph images in the repository root.

Renders the engine's minim (a polyline skeleton with a nib angle at every vertex, plus
the hairline join) and maximises intersection-over-union against the inked pixels of
n.png with Nelder-Mead. The fitted skeleton is then normalized to nib-width units and
saved to data/hands/latin_textura.json, which scriptorium.glyphs.textura reads.

    python calibration/fit_textura.py            # fit from scratch, write JSON
    python calibration/fit_textura.py --check    # only report IoU of the saved fit
Needs numpy and Pillow (calibration only; the engine itself has no dependencies).
"""
from __future__ import annotations
import argparse
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
REFS = ROOT.parent
sys.path.insert(0, str(ROOT))

from scriptorium.backends import nib                      # noqa: E402
from scriptorium.skeleton import Stroke, sample, vertex_keys  # noqa: E402
from scriptorium.tools import RigidNib                    # noqa: E402

OUT = ROOT / "data" / "hands" / "latin_textura.json"
SCALE = 0.5   # fit at half resolution


def ink_mask(path: pathlib.Path) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    im = im.resize((round(im.width * SCALE), round(im.height * SCALE)), Image.BILINEAR)
    a = np.asarray(im).astype(int)
    return (a[..., 0] < 110) & (a[..., 1] < 110) & (a[..., 2] < 110)


def rulings(path: pathlib.Path) -> list[float]:
    """Centres of the thick red guide lines (nib-width ladder), in full-res px."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    col = (a[:, -5, 0] > 200) & (a[:, -5, 1] < 170)
    runs, y = [], 0
    while y < len(col):
        if col[y]:
            s = y
            while y < len(col) and col[y]:
                y += 1
            runs.append((s + y - 1) / 2 if y - s > 12 else None)
        else:
            y += 1
    return [r for r in runs if r is not None]


# Parameter vector (full-res px / degrees):
#  0      nib width
#  1-10   minim vertices: head start, stem top, stem bottom, foot turn, foot end (x, y)
#  11-15  nib angle at each of those vertices
#  16-19  hairline join start (x, y), end (x, y)
#  20     hairline nib angle
#  21     minim period (second minim offset in x)
X0 = np.array([230,
               95, 78, 225, 300, 227, 592, 160, 700, 322, 835,
               36, 36, 36, 44, 44,
               300, 225, 385, 150, 30,
               370], float)


def strokes_from(x: np.ndarray, count: int = 2, scale: float = 1.0, dx: float = 0.0, dy: float = 0.0):
    w = x[0]
    mv = [(x[1 + 2 * i], x[2 + 2 * i]) for i in range(5)]
    ma = list(x[11:16])
    out = []
    for k in range(count):
        off = k * x[21]
        if k:
            join = [(x[16] + off - x[21], x[17]), (x[18] + off - x[21], x[19])]
            out.append(Stroke(join, angle=[(0, x[20]), (1, x[20])], smooth=False))
        pts = [(px + off, py) for px, py in mv]
        out.append(Stroke(pts, angle=vertex_keys(pts, ma), smooth=False))
    return [s.translated(dx, dy, scale) for s in out], w * scale


def rasterize(strokes, width, shape, step=3.0) -> np.ndarray:
    img = Image.new("L", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(img)
    tool = RigidNib(width)
    for st in strokes:
        for sh in nib.render(sample(st, 0, step), tool):
            d.polygon([(px * SCALE, py * SCALE) for px, py in sh["points"]], fill=255)
    return np.asarray(img) > 127


def iou(a: np.ndarray, b: np.ndarray) -> float:
    return (a & b).sum() / max((a | b).sum(), 1)


def nelder_mead(f, x0, steps, iters=4000, tol=1e-6):
    n = len(x0)
    pts = [x0] + [x0 + np.eye(n)[i] * steps[i] for i in range(n)]
    vals = [f(p) for p in pts]
    for it in range(iters):
        order = np.argsort(vals); pts = [pts[i] for i in order]; vals = [vals[i] for i in order]
        if abs(vals[-1] - vals[0]) < tol:
            break
        c = np.mean(pts[:-1], axis=0)
        xr = c + (c - pts[-1]); fr = f(xr)
        if fr < vals[0]:
            xe = c + 2 * (c - pts[-1]); fe = f(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = c + 0.5 * (pts[-1] - c); fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                pts = [pts[0]] + [pts[0] + 0.5 * (p - pts[0]) for p in pts[1:]]
                vals = [vals[0]] + [f(p) for p in pts[1:]]
    i = int(np.argmin(vals))
    return pts[i], vals[i]


def fit_n() -> np.ndarray:
    target = ink_mask(REFS / "n.png")
    def loss(x):
        st, w = strokes_from(x)
        return 1 - iou(rasterize(st, w, target.shape), target)
    steps = np.array([15] + [20] * 10 + [5] * 5 + [15] * 4 + [8] + [15], float)
    x, best = X0.copy(), loss(X0)
    print(f"start IoU {1 - best:.4f}")
    for rnd in range(4):                      # restarts shake Nelder-Mead out of stalls
        x, val = nelder_mead(loss, x, steps * (0.6 ** rnd), iters=1500)
        print(f"round {rnd}: IoU {1 - val:.4f}")
    return x


def fit_placement(x: np.ndarray, image: str, count: int):
    """Fit only scale, offset and minim period of the n-shape to another image (m.png)."""
    target = ink_mask(REFS / image)
    def build(p):
        y = x.copy(); y[21] = p[3]
        return strokes_from(y, count, p[0], p[1], p[2])
    def loss(p):
        st, w = build(p)
        return 1 - iou(rasterize(st, w, target.shape), target)
    p0 = np.array([0.8, 0.0, 0.0, x[21]])
    p, val = nelder_mead(loss, p0, np.array([0.05, 15, 15, 15]), iters=600)
    p, val = nelder_mead(loss, p, np.array([0.01, 4, 4, 4]), iters=600)
    return p, 1 - val


def components(mask: np.ndarray) -> list[np.ndarray]:
    """4-connected components (tiny BFS labeller; avoids a scipy dependency)."""
    seen = np.zeros_like(mask, bool)
    comps = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        stack, pix = [(y0, x0)], []
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop(); pix.append((y, x))
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < mask.shape[0] and 0 <= xx < mask.shape[1] and mask[yy, xx] and not seen[yy, xx]:
                    seen[yy, xx] = True; stack.append((yy, xx))
        comps.append(np.array(pix))
    return comps


def fit_dot() -> dict:
    """A Textura dot is one short nib stroke. Fit (nib width, angle, travel, heading) to a
    diamond of dotcirc.png, then record the 8-dot ring in units of that nib width."""
    target = ink_mask(REFS / "dotcirc.png")
    comps = [c for c in components(target) if len(c) > 200]
    cents = [c.mean(0)[::-1] / SCALE for c in comps]          # (x, y) full-res
    pad = 6
    # Use a diamond that doesn't touch the image border (the top one does).
    c0 = next(c for c in comps if c.min(0).min() >= pad and
              (c.max(0) < np.array(target.shape) - pad).all())
    y0, x0 = c0.min(0); y1, x1 = c0.max(0)
    y0, x0 = y0 - pad, x0 - pad
    crop = target[y0:y1 + pad, x0:x1 + pad]
    cx, cy = c0[:, 1].mean() / SCALE, c0[:, 0].mean() / SCALE
    def build(p):
        w, a, length, h = p
        hr = np.radians(h)
        sx, sy = cx - 0.5 * length * np.cos(hr), cy + 0.5 * length * np.sin(hr)
        ex, ey = cx + 0.5 * length * np.cos(hr), cy - 0.5 * length * np.sin(hr)
        return Stroke([(sx - x0 / SCALE, sy - y0 / SCALE),
                       (ex - x0 / SCALE, ey - y0 / SCALE)],
                      angle=[(0, a), (1, a)], smooth=False), w
    def loss(p):
        st, w = build(p)
        return 1 - iou(rasterize([st], w, crop.shape, step=1.5), crop)
    p, val = nelder_mead(loss, np.array([100.0, 45.0, 100.0, -45.0]), np.array([10, 5, 10, 5.0]), iters=800)
    p, val = nelder_mead(loss, p, np.array([3, 2, 3, 2.0]), iters=800)
    w = p[0]
    ring_c = np.mean(cents, axis=0)
    ring = sorted(((float(x - ring_c[0]) / w, float(y - ring_c[1]) / w) for x, y in cents),
                  key=lambda q: np.arctan2(-q[1], q[0]))
    print(f"dot: IoU {1 - val:.4f}")
    return {"angle": round(p[1], 2), "travel": round(p[2] / w, 4), "heading": round(p[3], 2),
            "iou": round(1 - val, 4), "ring": [[round(a, 4), round(b, 4)] for a, b in ring],
            "units": "nib widths of the dot's own nib; dotcirc.png has no rulings, so its "
                     "scale relative to n.png is unknown"}


def normalize(x: np.ndarray, rule: list[float]) -> dict:
    """Express the fit in nib-width units, origin at the minim's stem-left/top-ruling."""
    w = x[0]
    top = rule[0]
    unit = float(np.mean(np.diff(rule)))
    ox = x[5] - w / 2   # roughly the stem's left edge
    P = lambda px, py: [round((px - ox) / w, 4), round((py - top) / w, 4)]
    return {
        "hand": "latin_textura",
        "source": "fitted to n.png by calibration/fit_textura.py",
        "nib_width_px": round(w, 2),
        "ruling_unit_px": round(unit, 2),
        "nib_width_over_ruling": round(w / unit, 4),
        "units": "nib widths; y down from the top ruling",
        "minim": {"points": [P(x[1 + 2 * i], x[2 + 2 * i]) for i in range(5)],
                  "angles": [round(a, 2) for a in x[11:16]]},
        "join": {"points": [P(x[16], x[17]), P(x[18], x[19])], "angle": round(x[20], 2)},
        "minim_period": round(x[21] / w, 4),
        "origin_px": [round(ox, 2), round(top, 2)],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check:
        from scriptorium.glyphs.textura import report
        report()
        return
    x = fit_n()
    data = normalize(x, rulings(REFS / "n.png"))
    data["dot"] = fit_dot()
    data["placements"] = {}
    for image, count in [("n.png", 2), ("m.png", 3), ("inodot.png", 1)]:
        if image == "n.png":
            p, score = np.array([1.0, 0.0, 0.0, x[21]]), 1 - 0.0
            st, w = strokes_from(x)
            t = ink_mask(REFS / image); score = iou(rasterize(st, w, t.shape), t)
        else:
            p, score = fit_placement(x, image, count)
        data["placements"][image] = {"minims": count, "scale": round(p[0], 4), "dx": round(p[1], 2),
                                     "dy": round(p[2], 2), "period_px": round(p[3], 2), "iou": round(score, 4)}
        print(f"{image}: IoU {score:.4f}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
