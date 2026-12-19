"""Trace the ruled lines of a page, to see how its leaf is bent.

The scribe ruled the lines with a straightedge on a flat leaf, so they record the bend
of a photographed page better than the writing does. This script follows each ruling
across a box and reports how it slopes, stretch by stretch. It then fits flatten.py's
two curves to all the rulings at once, to see whether one curve fits the whole page.

Usage:
    python3 rulings.py PAGE X0 X1 Y0 Y1 SEED_X [--gutter left|right] [--stretches N]
                       [--out FLAT [--shape parabola|knee]]

- The rulings are found on a high-pass copy of the page (the page minus a 4-px blur),
  where a ruling is a faint dark line.
- Seeds are the dark dips of the column at SEED_X (best on a part of the block with
  little writing).
- From each seed, the ruling is followed 6 px at a time, left and right, within 2 px
  of where it was. Columns where it is lost (under ink, or too faint) are skipped.
- A track kept must cover 70% of the columns and differ from every other kept track
  by at least 1 px on average.
- For each track, the slope of each of N equal stretches is printed (positive: falling
  to the right).
- Both curves are then fitted: the parabola, and the knee towards --gutter.
- With --out, the page is flattened by the chosen curve (the parabola unless --shape
  knee) and written to FLAT.

Needs numpy and Pillow.
"""
import argparse
import math

import numpy as np
from PIL import Image, ImageFilter

import flatten

STEP = 6


def track(hp, x0, x1, seed_x, seed_y):
    def profile(x):
        return hp[:, x - STEP // 2:x + STEP // 2 + 1].mean(axis=1)
    pts = {seed_x: float(seed_y)}
    for direction in (1, -1):
        y, x = float(seed_y), seed_x
        while x0 <= x + direction * STEP <= x1:
            x += direction * STEP
            q, yi = profile(x), int(round(y))
            win = q[yi - 2:yi + 3]
            j = int(np.argmin(win))
            if win[j] > -2.0:
                continue
            off = 0.0
            if 0 < j < 4:
                a, b, c = win[j - 1], win[j], win[j + 1]
                if a - 2 * b + c != 0:
                    off = 0.5 * (a - c) / (a - 2 * b + c)
            y = yi - 2 + j + off
            pts[x] = y
    return sorted(pts.items())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("page")
    for name in ("x0", "x1", "y0", "y1", "seed_x"):
        ap.add_argument(name, type=int)
    ap.add_argument("--gutter", choices=("left", "right"), default="left")
    ap.add_argument("--stretches", type=int, default=3)
    ap.add_argument("--out", help="write the page flattened by the rulings' curve here")
    ap.add_argument("--shape", choices=("parabola", "knee"), default="parabola")
    a = ap.parse_args()

    img = Image.open(a.page).convert("L")
    grey = np.asarray(img).astype(float)
    hp = grey - np.asarray(img.filter(ImageFilter.GaussianBlur(4))).astype(float)

    p = hp[:, a.seed_x - STEP // 2:a.seed_x + STEP // 2 + 1].mean(axis=1)
    seeds = [y for y in range(a.y0 + 2, a.y1 - 2) if p[y] == p[y - 2:y + 3].min() and p[y] < -3]
    ncols = (a.x1 - a.x0) // STEP + 1
    tracks = []
    for s in seeds:
        t = track(hp, a.x0, a.x1, a.seed_x, s)
        if len(t) < 0.7 * ncols:
            continue
        d = dict(t)
        if any(np.mean([abs(d[x] - y) for x, y in o if x in d]) < 1.0 for o in tracks):
            continue
        tracks.append(t)

    edges = np.linspace(a.x0, a.x1, a.stretches + 1)
    print(f"{len(tracks)} rulings traced; slopes in degrees, falling to the right is positive")
    print("  y (mean)  " + "  ".join(f"{edges[i]:.0f}-{edges[i + 1]:.0f}" for i in range(a.stretches)))
    for t in tracks:
        cells = []
        for i in range(a.stretches):
            part = [(x, y) for x, y in t if edges[i] <= x <= edges[i + 1]]
            if len(part) < 4:
                cells.append(float("nan"))
                continue
            k = np.polyfit([x for x, _ in part], [y for _, y in part], 1)[0]
            cells.append(math.degrees(math.atan(k)))
        print(f"  {np.mean([y for _, y in t]):7.1f}  " + "  ".join(f"{c:7.1f}" for c in cells))

    points = [(k, x, y) for k, t in enumerate(tracks) for x, y in t]
    xs = [x for _, x, _ in points]
    x0 = float(round(np.mean(xs)))
    curves = {}
    for gutter in (None, a.gutter):
        knee = None
        if gutter:
            best = None
            for k in range(min(xs), max(xs) + 1, 2):
                res = flatten.fit(points, len(tracks), x0, float(k), gutter)[1]
                score = np.minimum(res ** 2, 2.5 ** 2).sum()
                if best is None or score < best[0]:
                    best = (score, float(k))
            knee = best[1]
        sol, res, keep = flatten.fit(points, len(tracks), x0, knee, gutter)
        q = {"x0": x0, "a1": sol[-2], "a2": sol[-1], "knee": knee, "gutter": gutter}
        name = "parabola" if gutter is None else f"knee at x = {knee:.0f}"
        slopes = "  ".join(f"{x:.0f}: {flatten.slope(x, q):.1f}" for x in edges)
        print(f"{name}: {keep.sum()} of {len(points)} points kept, "
              f"rms {math.sqrt((res[keep] ** 2).mean()):.2f} px; slopes {slopes}")
        curves["parabola" if gutter is None else "knee"] = q

    if a.out:
        rgb = np.asarray(Image.open(a.page).convert("RGB")).astype(float)
        flat = flatten.flatten(rgb, curves[a.shape])
        Image.fromarray(np.clip(np.rint(flat), 0, 255).astype("uint8")).save(a.out)


if __name__ == "__main__":
    main()
