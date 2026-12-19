"""Measure and remove the bend of a photographed page.

A leaf that curls towards the binding photographs with its written lines drooping:
horizontal lines slope and bow, while vertical ones stay nearly upright. This script
finds the baseline of each written line the caller names, fits one shared curve to all
of them, and shifts every column of pixels up or down by that curve, so the lines lie
level again. Nothing moves sideways.

Usage:
    python3 flatten.py PAGE OUT --line x0 x1 y0 y1 thr [--line ...] [--gutter left|right]

Each --line is a box around one written line (pixels of PAGE) and an ink threshold:
a pixel is ink when it is darker than the box's 90th-percentile brightness by more
than thr. Within each 12-px-wide slice of a box, the baseline is the lowest row whose
ink count is at least half the slice's largest, which skips the thin descenders.

The shared curve has one height per line and either of two shapes:
- by default a parabola, d(x) = a1 (x - x0) + a2 (x - x0)^2, for a leaf bent gently
  across its whole width;
- with --gutter, a knee: d(x) = a1 (x - x0) + a2 h(x)^2, where h is the distance past a
  point k towards the gutter side (0 on the far side of k). This is for a leaf that lies
  flat and curls only near the binding. k is searched over the measured width, 2 px at
  a time.
Slices that miss by more than 2.5 px (or 2.5 times the median miss) are dropped, six
times over. The flattened page is written to OUT, and the slopes to standard output.

Needs numpy and Pillow.
"""
import argparse
import json
import math

import numpy as np
from PIL import Image

STEP = 12


def baselines(grey, x0, x1, y0, y1, thr):
    out = []
    for x in range(x0, x1 - STEP + 1, STEP):
        sl = grey[y0:y1, x:x + STEP]
        ink = (sl < np.percentile(sl, 90) - thr).sum(axis=1)
        if ink.max() < 4:
            continue
        rows = np.where(ink >= 0.5 * ink.max())[0]
        out.append((x + STEP // 2, y0 + rows.max()))
    return out


def reach(x, x0, knee, gutter):
    """The bent term's lever: x - x0 for the parabola, the distance past the knee otherwise."""
    if knee is None:
        return x - x0
    return np.maximum(0.0, x - knee) if gutter == "right" else np.maximum(0.0, knee - x)


def fit(points, nlines, x0, knee=None, gutter=None):
    keep = np.ones(len(points), bool)
    for _ in range(6):
        A, y = [], []
        for (k, x, b), m in zip(points, keep):
            if m:
                A.append([1.0 if k == n else 0.0 for n in range(nlines)]
                         + [x - x0, reach(x, x0, knee, gutter) ** 2])
                y.append(b)
        sol = np.linalg.lstsq(np.array(A), np.array(y, float), rcond=None)[0]
        res = np.array([b - sol[k] - sol[-2] * (x - x0) - sol[-1] * reach(x, x0, knee, gutter) ** 2
                        for k, x, b in points])
        keep = np.abs(res) < max(2.5, 2.5 * np.median(np.abs(res[keep])))
    return sol, res, keep


def drop(x, p):
    return p["a1"] * (x - p["x0"]) + p["a2"] * reach(x, p["x0"], p["knee"], p["gutter"]) ** 2


def slope(x, p):
    h = reach(x, p["x0"], p["knee"], p["gutter"])
    side = 1.0 if p["knee"] is None or p["gutter"] == "right" else -1.0
    return math.degrees(math.atan(p["a1"] + 2 * p["a2"] * h * side))


def flatten(rgb, p):
    h, w, _ = rgb.shape
    out = np.empty_like(rgb)
    yy = np.arange(h, dtype=float)
    for x in range(w):
        d = drop(float(x), p)
        for ch in range(3):
            out[:, x, ch] = np.interp(yy + d, yy, rgb[:, x, ch])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("page")
    ap.add_argument("out")
    ap.add_argument("--line", nargs=5, type=int, action="append", required=True,
                    metavar=("X0", "X1", "Y0", "Y1", "THR"))
    ap.add_argument("--gutter", choices=("left", "right"),
                    help="fit a knee: flat, then curling towards this side")
    args = ap.parse_args()

    img = Image.open(args.page).convert("RGB")
    rgb = np.asarray(img).astype(float)
    grey = np.asarray(img.convert("L")).astype(float)
    n = len(args.line)
    points = [(k, x, b) for k, (xa, xb, ya, yb, thr) in enumerate(args.line)
              for x, b in baselines(grey, xa, xb, ya, yb, thr)]
    xs = [x for _, x, _ in points]
    x0 = float(round(np.mean(xs)))

    knee = None
    if args.gutter:
        best = None
        for k in range(min(xs), max(xs) + 1, 2):
            sol, res, keep = fit(points, n, x0, float(k), args.gutter)
            score = np.minimum(res ** 2, 2.5 ** 2).sum()
            if best is None or score < best[0]:
                best = (score, float(k))
        knee = best[1]
    sol, res, keep = fit(points, n, x0, knee, args.gutter)
    p = {"x0": x0, "a1": sol[-2], "a2": sol[-1], "knee": knee, "gutter": args.gutter}

    print(f"{keep.sum()} of {len(points)} slices kept, rms {math.sqrt((res[keep] ** 2).mean()):.2f} px")
    marks = (min(xs), x0, max(xs)) if knee is None else (min(xs), knee, max(xs))
    for x in marks:
        print(f"x = {x:5.0f}: lines slope {slope(x, p):.2f} deg")
    print(json.dumps(p))

    flat = flatten(rgb, p)
    Image.fromarray(np.clip(np.rint(flat), 0, 255).astype("uint8")).save(args.out)


if __name__ == "__main__":
    main()
