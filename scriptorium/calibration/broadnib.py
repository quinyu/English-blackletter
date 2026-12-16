"""Script-independent broad-nib instrument: stroke width as a function of stroke direction.

A rigid broad nib of width W held at angle a leaves a mark W*|sin(h - a)| wide when it
travels in direction h. Measured on real ink, hairlines are thickened by ink spread and
imaging blur, so the model is

    w(h) = sqrt( (W * sin(h - a))**2 + f**2 )

with f the hairline floor. The instrument

1. thresholds the ink (Otsu on lightly blurred luminance),
2. skeletonises it and reads the width at each skeleton pixel as 2*EDT - 1,
3. takes the local stroke direction from a PCA of nearby skeleton pixels, dropping
   junctions, stroke ends and strongly curved spots,
4. bins width by direction (5 deg) and fits (a, W, f) to the bin medians.

Angles: page convention, degrees counter-clockwise from the baseline (y up), as a scribe
reads them. The fitted angle is reported in (-30, 150].

Validated in `majuscule_bench.py` before any use on a manuscript. Domain: hands whose
strokes are long compared with the nib and run in all directions (round book hands). It
FAILS on Textura, whose strokes are short broken segments: there it reads 22-25 deg for a
36-45 deg nib. The result carries `valid`, false outside the domain (see MIN_BINS,
MAX_RMS_REL); a result with valid=false is not a measurement.
"""
from __future__ import annotations

import math

import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize


def ink_mask(rgb: np.ndarray, blur: float = 1.0) -> np.ndarray:
    a = rgb.astype(np.float32)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    if blur:
        lum = ndimage.gaussian_filter(lum, blur)
    v = lum[lum < np.percentile(lum, 99.5)]
    hist, edges = np.histogram(v, bins=256)
    w = hist.cumsum(); m = (hist * edges[:-1]).cumsum()
    between = (m[-1] * w - m * w[-1]) ** 2 / np.maximum(w * (w[-1] - w), 1)
    t = edges[int(np.argmax(between))]
    dark = lum < t
    lab, n = ndimage.label(dark)
    if n:
        sizes = ndimage.sum(dark, lab, range(1, n + 1))
        dark = np.isin(lab, 1 + np.where(sizes >= 30)[0])
    return dark


def skeleton_samples(dark: np.ndarray, radius: int = 6, max_curve: float = 0.08):
    """(ys, xs, direction_deg, width_px) at clean skeleton pixels: kept away from junctions
    and stroke ends by about a stroke width, and locally straight (eigenvalue ratio of the
    skeleton neighbourhood <= max_curve). The pixel positions let a caller keep only the
    samples of one letter (calibration/kells/weight_map.py)."""
    sk = skeletonize(dark)
    dt = ndimage.distance_transform_edt(dark)
    nb = ndimage.convolve(sk.astype(np.int32), np.ones((3, 3), np.int32), mode="constant") - 1
    special = sk & ((nb >= 3) | (nb <= 1))                 # junctions and ends
    # keep away from junctions/ends by roughly a stroke width
    reach = ndimage.distance_transform_edt(~special)
    ys, xs = np.nonzero(sk)
    keep = reach[ys, xs] > np.maximum(dt[ys, xs] * 1.5, radius)
    ys, xs = ys[keep], xs[keep]
    pts = np.stack([np.nonzero(sk)[0], np.nonzero(sk)[1]], 1)
    from scipy.spatial import cKDTree
    tree = cKDTree(pts)
    oy, ox, dirs, widths = [], [], [], []
    for y, x in zip(ys, xs):
        idx = tree.query_ball_point((y, x), radius)
        if len(idx) < radius:
            continue
        P = pts[idx].astype(np.float64); P -= P.mean(0)
        ev, evec = np.linalg.eigh(P.T @ P)
        if ev[1] <= 0 or ev[0] / ev[1] > max_curve:
            continue
        vy, vx = evec[:, 1]
        h = math.degrees(math.atan2(-vy, vx)) % 180.0      # page convention, y up
        oy.append(y); ox.append(x); dirs.append(h); widths.append(2 * dt[y, x] - 1)
    return np.array(oy, int), np.array(ox, int), np.array(dirs), np.array(widths)


def samples(dark: np.ndarray, radius: int = 6, max_curve: float = 0.08):
    """(direction_deg, width_px) at clean skeleton pixels (see skeleton_samples)."""
    _ys, _xs, dirs, widths = skeleton_samples(dark, radius, max_curve)
    return dirs, widths


# Validity gate, set on the bench (majuscule_bench.py --scope): round test pages fill all
# 36 direction bins with rms <= 0.06 W; Textura (real n.png/m.png and synthetic) fills
# 4-26 bins with rms up to 0.15 W and gives wrong angles (22-25 deg for 36-45).
MIN_BINS = 30
MAX_RMS_REL = 0.09


def fit(dirs: np.ndarray, widths: np.ndarray, bin_deg: float = 5.0, min_count: int = 8):
    edges = np.arange(0, 180 + bin_deg, bin_deg)
    cen, med, cnt = [], [], []
    for lo, hi in zip(edges, edges[1:]):
        s = widths[(dirs >= lo) & (dirs < hi)]
        if len(s) >= min_count:
            cen.append((lo + hi) / 2); med.append(np.median(s)); cnt.append(len(s))
    cen, med, cnt = map(np.array, (cen, med, cnt))
    if len(cen) < 8:
        return {"error": f"only {len(cen)} direction bins"}
    wts = np.sqrt(cnt)
    best = None
    y = med ** 2
    for a in np.arange(-30.0, 150.0, 0.5):
        s2 = np.sin(np.radians(cen - a)) ** 2
        X = np.stack([s2, np.ones_like(s2)], 1)
        coef, *_ = np.linalg.lstsq(X * wts[:, None], y * wts, rcond=None)
        A, B = coef
        if A <= 0:
            continue
        B = max(B, 0.0)
        pred = np.sqrt(A * s2 + B)
        r = float(np.sum(wts * (pred - med) ** 2) / np.sum(wts))
        if best is None or r < best[0]:
            best = (r, a, math.sqrt(A), math.sqrt(B))
    if best is None:
        return {"error": "no fit"}
    r, a, W, f = best
    thin = float(cen[int(np.argmin(med))])
    rms = math.sqrt(r)
    valid = len(cen) >= MIN_BINS and rms / W <= MAX_RMS_REL
    return {"valid": bool(valid), "angle_deg": float(a), "W_px": W, "floor_px": f, "rms_px": rms,
            "rms_rel": rms / W,
            "thinnest_bin_deg": thin, "bins": len(cen), "samples": int(cnt.sum()),
            "profile": [[float(c), float(m), int(n)] for c, m, n in zip(cen, med, cnt)]}


def measure(rgb: np.ndarray, blur: float = 1.0, radius: int = 6) -> dict:
    dark = ink_mask(rgb, blur)
    d, w = samples(dark, radius)
    out = fit(d, w)
    out["ink_frac"] = float(dark.mean())
    return out
