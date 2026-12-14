"""Measure a broad-nib hand on a manuscript page scan.

    python calibration/manuscript_metrics.py PAGE.jpg [PAGE.jpg ...] [--json out.json] [--debug DIR]

For each page: separates dark (black/brown) ink from paper and from red/blue/gold,
finds the text block and its lines, then measures
  * line pitch and minim (x-height) band, in px
  * stem width: horizontal run length of ink across the x-height band (mode)
  * nib angle: the dominant non-vertical direction of ink edges (stroke ends, heads,
    feet and hairlines are bounded by the nib edge itself)
  * derived: nib width = stem / cos(angle), x-height in nib widths, pitch in nib widths
Needs numpy + Pillow. Downscale factor keeps memory sane on 6000x7500 scans.
"""
from __future__ import annotations
import argparse
import json
import math
import pathlib

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def load(path, scale):
    im = Image.open(path).convert("RGB")
    if scale != 1:
        im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)


def masks(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    mx, mn = a.max(-1), a.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    paper = np.median(lum[lum > np.percentile(lum, 40)])
    dark = (lum < paper * 0.55) & (sat < 0.45)          # black/brown text ink
    red = (r > g * 1.35) & (r > b * 1.25) & (lum < paper * 0.85)
    blue = (b > r * 1.2) & (b > g * 1.05) & (lum < paper * 0.85)
    return dark, red, blue, lum


def box_blur(x, r):
    """Mean filter of radius r (integral image; fast on big scans)."""
    if r < 1:
        return x
    p = np.pad(x, r + 1, mode="edge").cumsum(0).cumsum(1)
    k = 2 * r + 1
    s = p[k:, k:] - p[:-k, k:] - p[k:, :-k] + p[:-k, :-k]
    return s[:x.shape[0], :x.shape[1]] / (k * k)


def otsu(v):
    hist, edges = np.histogram(v, bins=256)
    w = hist.cumsum(); m = (hist * edges[:-1]).cumsum()
    W, M = w[-1], m[-1]
    between = (M * w - m * W) ** 2 / np.maximum(w * (W - w), 1)
    return edges[int(np.argmax(between))]


def runs(v):
    """(start, end) of True runs in a 1-D bool array."""
    d = np.diff(np.concatenate([[0], v.astype(np.int8), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def page_box(lum, paper):
    """The leaf itself: rows/columns that are mostly parchment-bright (drops the dark
    backdrop, binding and gutter shadow), shrunk a little to skip the cut edge."""
    bright = lum > paper * 0.75
    rows = np.where(bright.mean(1) > 0.5)[0]
    cols = np.where(bright.mean(0) > 0.5)[0]
    y0, y1, x0, x1 = rows.min(), rows.max(), cols.min(), cols.max()
    my, mx = (y1 - y0) // 40, (x1 - x0) // 40
    return y0 + my, y1 - my, x0 + mx, x1 - mx


def text_block(dark):
    """Largest dense rectangle of dark ink (the written column), by projections."""
    h, w = dark.shape
    cols = dark.mean(0)
    xs = np.where(np.convolve(cols, np.ones(41) / 41, "same") > 0.03)[0]
    rows = dark[:, xs.min():xs.max()].mean(1) if len(xs) else dark.mean(1)
    ys = np.where(np.convolve(rows, np.ones(41) / 41, "same") > 0.03)[0]
    if not len(xs) or not len(ys):
        return None
    # keep the largest contiguous column span
    seg = max(runs(np.convolve(cols, np.ones(81) / 81, "same") > 0.03), key=lambda s: s[1] - s[0])
    return ys.min(), ys.max(), seg[0], seg[1]


def lines(dark, box):
    y0, y1, x0, x1 = box
    prof = dark[y0:y1, x0:x1].mean(1)
    sm = np.convolve(prof, np.ones(5) / 5, "same")
    core = runs(sm > sm.max() * 0.35)
    core = [(a + y0, b + y0) for a, b in core if b - a > 4]
    return core


def stem_width(dark, core_lines, box):
    _, _, x0, x1 = box
    widths = []
    for a, b in core_lines:
        h = b - a
        for y in range(a + h // 4, b - h // 4, max(1, h // 12)):
            for s, e in runs(dark[y, x0:x1]):
                if h / 14 <= e - s <= h / 2:   # skip specks and horizontal strokes
                    widths.append(e - s)
    if not widths:
        return None, []
    hist = np.bincount(widths)
    mode = int(np.argmax(np.convolve(hist, [1, 2, 1], "same")))
    return mode, widths


def edge_angles(lum_s, dark, box):
    """Histogram of ink-edge tangent directions (deg 0..180, page convention: CCW from
    the baseline, y up), weighted by gradient magnitude, on ink boundaries only."""
    y0, y1, x0, x1 = box
    L = lum_s[y0:y1, x0:x1]
    gy, gx = np.gradient(L)
    mag = np.hypot(gx, gy)
    near = box_blur(dark[y0:y1, x0:x1].astype(np.float32), 2)
    sel = (mag > np.percentile(mag, 90)) & (near > 0.1) & (near < 0.9)
    # gradient angle in page convention (flip y), tangent = gradient + 90
    g = np.degrees(np.arctan2(-gy[sel], gx[sel]))
    tang = (g + 90.0) % 180.0
    hist, _ = np.histogram(tang, bins=180, range=(0, 180), weights=mag[sel])
    return hist


def nib_angle(hist):
    """Strongest edge direction that is not vertical (stem sides) or horizontal."""
    h = np.convolve(np.concatenate([hist[-5:], hist, hist[:5]]), np.ones(5) / 5, "same")[5:-5]
    cand = [(h[i], i) for i in range(15, 65)
            if h[i] >= h[i - 1] and h[i] >= h[i + 1]]          # local maxima only, 15..65 deg
    return (max(cand)[1] + 0.5 if cand else float('nan')), h


def measure(path, scale=0.5, debug=None):
    a = load(path, scale)
    dark, red, blue, lum = masks(a)
    py0, py1, px0, px1 = page_box(lum, np.median(lum[lum > np.percentile(lum, 40)]))
    sub = np.zeros_like(dark); sub[py0:py1, px0:px1] = dark[py0:py1, px0:px1]
    dark = sub
    box = text_block(dark)
    if box is not None:
        # Refine: Otsu threshold on lightly blurred luminance inside the text block.
        y0, y1, x0, x1 = box
        sm = box_blur(lum, max(1, round(2 * scale)))
        region = sm[y0:y1, x0:x1]
        t = otsu(region[region < np.percentile(region, 99)])
        dark = np.zeros_like(dark)
        dark[y0:y1, x0:x1] = (region < t) & ~red[y0:y1, x0:x1] & ~blue[y0:y1, x0:x1]
        lum_s = sm
    if box is None:
        return {"page": str(path), "error": "no text block"}
    core = lines(dark, box)
    heights = [b - a_ for a_, b in core]
    if len(core) < 3:
        return {"page": str(path), "error": f"only {len(core)} lines"}
    xh = float(np.median(heights))
    centers = [(a_ + b) / 2 for a_, b in core]
    pitch = float(np.median(np.diff(centers)))
    stem, _ = stem_width(dark, core, box)
    ang, hist = nib_angle(edge_angles(lum_s, dark, box))
    sm_h = np.convolve(np.r_[hist[-3:], hist, hist[:3]], np.ones(7) / 7, "same")[3:-3]
    stem_dir = int(np.argmax(sm_h[60:121])) + 60 + 0.5      # stem sides (slant)
    # Horizontal run of a stroke heading h with nib angle a: W*|sin(h-a)| / sin(h).
    h_r, a_r = math.radians(stem_dir), math.radians(ang)
    nibw = stem * math.sin(h_r) / abs(math.sin(h_r - a_r)) if stem else None
    out = {
        "page": pathlib.Path(path).name, "scale": scale,
        "lines": len(core), "x_height_px": round(xh / scale, 1), "pitch_px": round(pitch / scale, 1),
        "stem_px": round(stem / scale, 1) if stem else None, "nib_angle_deg": ang, "stem_direction_deg": stem_dir,
        "nib_width_px": round(nibw / scale, 1) if nibw else None,
        "x_height_nibs": round(xh / nibw, 2) if nibw else None,
        "pitch_nibs": round(pitch / nibw, 2) if nibw else None,
        "pitch_over_x_height": round(pitch / xh, 2),
        "red_ink_frac": round(float(red.mean()), 4), "blue_ink_frac": round(float(blue.mean()), 4),
    }
    if debug:
        d = pathlib.Path(debug); d.mkdir(parents=True, exist_ok=True)
        vis = (a * 0.35 + 160).clip(0, 255).astype(np.uint8)
        vis[dark] = (0, 0, 0)
        y0, y1, x0, x1 = box
        for a_, b in core:
            vis[a_, x0:x1] = (0, 160, 0); vis[b - 1, x0:x1] = (0, 160, 0)
        vis[y0:y1, x0] = vis[y0:y1, x1 - 1] = (200, 0, 0)
        Image.fromarray(vis).save(d / f"{pathlib.Path(path).stem}_lines.jpg", quality=80)
        out["edge_hist_deg"] = [round(float(v), 1) for v in hist]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", nargs="+")
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--json")
    ap.add_argument("--debug")
    args = ap.parse_args()
    res = [measure(p, args.scale, args.debug) for p in args.pages]
    for r in res:
        print({k: v for k, v in r.items() if k != "edge_hist_deg"})
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
