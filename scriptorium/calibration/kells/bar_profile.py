"""Thickness profile along a headline stroke, ends included: is the left end a dart?

A modern manual (notes/insular-majuscule-manual.md) makes the headline strokes of d, g, t and z
with a thick, wedge-ended left end (a "dart"), drawn with the nib turned over or twisted, or
with a separate short stroke. A rigid nib at the page's fixed angle cannot make a thick
horizontal. weight_map.py cannot see the question: the instrument's sampler drops skeleton
pixels within about a stroke width (>= 6 px) of a stroke end, and the dart is at the end.

Method, for every placed training instance (placements of the installed fit):

1. The headline part of the glyph's stroke (`HEADLINE[key]`: stroke index and the x range in
   glyph units) is placed on the page; for each pixel column from 1.5 nib widths left of its
   start to its end, the bar's expected row y_c is read from the skeleton.
2. Darkness d(y) = (P - lum) / (P - I) in the column, P the paper and I the ink level of the
   word's band (median luminance of paper away from ink, and of ink deeper than 3 px).
3. The dark run is the set of connected rows with d > 0.2 around the darkest row within
   0.6 nib widths of y_c. Its INK MASS, the sum of d over the run widened by 3 rows, is the
   column thickness in px. Blur moves ink, it does not remove it, so the mass is blur
   invariant; the half-darkness width is recorded beside it. A run that reaches the edge of
   the window (+-1.2 nib widths) merges with other ink (the t's curve, a stem): not a bar
   column, flagged "merged".
4. A column is flagged "neighbour" when another letter of the word, rendered with the page
   pen and widened by 0.3 nib widths, reaches into its window.

`--bench` runs the same column measure on synthetic bars drawn by the engine's own rigid
nib at page scale, blurred and quantised like the leaves: a fixed pen, a pen turned at the
start (45 -> page angle over 1.5 nib widths), and a fixed pen with a separate short wedge
stroke at the start. The instrument is used on the leaves only if it reads the fixed bar's
width and tells the three apart.

    python calibration/kells/bar_profile.py --bench
    python calibration/kells/bar_profile.py t d g z --out DIR

Manuscript crops are not written; DIR gets JSON profiles only.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from calibration import broadnib                      # noqa: E402
from calibration.kells import fit_8v as F             # noqa: E402
from calibration.kells import fit_kells as K          # noqa: E402
from calibration.kells import weight_map as WM        # noqa: E402
from scriptorium.backends import nib                  # noqa: E402
from scriptorium.skeleton import Stroke, sample       # noqa: E402
from scriptorium.tools import RigidNib                # noqa: E402

# key -> (stroke index, x range in glyph units of the headline part)
HEADLINE = {"t": (0, (-1.6, 4.8)), "g": (0, (-0.2, 4.6)), "z": (0, (-0.2, 4.5)),
            "d": (1, (-1.1, 2.9))}
LEAD = 1.5      # nib widths measured left of the stroke's start
WIN = 1.2       # half window, nib widths
GRAB = 0.6      # the bar's darkest row must lie within this of the skeleton, nib widths


def column(dk: np.ndarray, yc: float, W: float):
    """(mass_px, half_px, merged, centre_px) of the dark run near row yc in one darkness
    column; centre is the mass-weighted row of the run, relative to yc (negative = above)."""
    h = len(dk)
    lo, hi = max(0, int(yc - GRAB * W)), min(h, int(yc + GRAB * W) + 1)
    if hi <= lo or dk[lo:hi].max() < 0.2:
        return None
    r = lo + int(np.argmax(dk[lo:hi]))
    a = r
    while a > 0 and dk[a - 1] > 0.2:
        a -= 1
    b = r
    while b < h - 1 and dk[b + 1] > 0.2:
        b += 1
    merged = a == 0 or b == h - 1
    seg = np.clip(dk[max(0, a - 3):b + 4], 0, None)
    mass = float(seg.sum())
    centre = float((seg * np.arange(max(0, a - 3), max(0, a - 3) + len(seg))).sum() / mass - yc) if mass else 0.0
    # half-darkness width with linear interpolation at the two crossings (relative to 1.0 = ink)
    def cross(i, j):
        return i + (0.5 - dk[i]) / (dk[j] - dk[i]) if dk[j] != dk[i] else i
    above = np.nonzero(dk[a:b + 1] >= 0.5)[0]
    if len(above):
        t0, t1 = a + above[0], a + above[-1]
        y0 = cross(t0 - 1, t0) if t0 > 0 else t0
        y1 = cross(t1, t1 + 1) if t1 < h - 1 else t1
        half = float(y1 - y0)
    else:
        half = 0.0
    return mass, half, merged, centre, a, b


def profile(lum, P, I, pts, x_from, x_to, W, others=None):
    """Columns x_from..x_to (px) of a stroke whose skeleton points pts (page px) give y_c."""
    xs_s = np.array([p[0] for p in pts]); ys_s = np.array([p[1] for p in pts])
    o = np.argsort(xs_s); xs_s, ys_s = xs_s[o], ys_s[o]
    out = []
    for x in range(int(math.floor(x_from)), int(math.ceil(x_to)) + 1):
        if x < 0 or x >= lum.shape[1]:
            continue
        yc = float(np.interp(x, xs_s, ys_s))
        y0, y1 = int(yc - WIN * W), int(yc + WIN * W) + 1
        if y0 < 0 or y1 > lum.shape[0]:
            continue
        dk = (P - lum[y0:y1, x]) / (P - I)
        c = column(dk, yc - y0, W)
        if c is None:
            out.append((x, 0.0, 0.0, False, False, 0.0, None, None))
            continue
        nb = bool(others is not None and others[y0:y1, x].any())
        out.append((x, c[0], c[1], c[2], nb, c[3], y0 + c[4], y0 + c[5]))
    return out


# --- bench -------------------------------------------------------------------------------

def _synth(kind, W, f, a, sigma, P=175.0, I=35.0, ss=8, seed=0, delta=0.0, over=1.0):
    """A 6-nib horizontal bar drawn by the engine's rigid nib, supersampled ss x, area
    averaged to page px, blurred (sigma px), with noise and 8-bit quantisation."""
    L = 6 * W
    H, Wd = int(4 * W), int(L + 4 * W)
    x0, y0 = 2 * W, 2 * W
    img = Image.new("L", (Wd * ss, H * ss), 0)
    d = ImageDraw.Draw(img)
    tool = RigidNib((W - f) * ss, flex=f * ss, disc_points=12)

    def stroke(points, angles):
        s = Stroke([(x * ss, y * ss) for x, y in points], angle=angles, smooth=False)
        for sh in nib.render(sample(s, angles[0][1], 0.5 * ss), tool):
            d.polygon(sh["points"], fill=255)

    if kind == "fixed":
        stroke([(x0, y0), (x0 + L, y0)], [(0, a), (1, a)])
    elif kind == "turned":   # 45 deg at the start, the page angle after 1.5 nib widths
        k = 1.5 * W / L
        stroke([(x0, y0), (x0 + 1.5 * W, y0), (x0 + L, y0)], [(0, 45.0), (k, a), (1, a)])
    elif kind == "turn":     # the engine's turn: a + delta at the start, a after `over` nib widths
        stroke([(x0, y0), (x0 + L, y0)], [(0, a + delta), (min(1.0, over * W / L), a), (1, a)])
    elif kind == "wedge":    # a separate short stroke down at 45 deg into the start, then the bar
        stroke([(x0 - 0.3 * W, y0 - 0.5 * W), (x0 + 0.4 * W, y0 + 0.2 * W)], [(0, a), (1, a)])
        stroke([(x0, y0), (x0 + L, y0)], [(0, a), (1, a)])
    cov = np.asarray(img, np.float32) / 255.0
    cov = cov.reshape(H, ss, Wd, ss).mean(axis=(1, 3))
    cov = ndimage.gaussian_filter(cov, sigma)
    rng = np.random.default_rng(seed)
    lum = np.clip(np.round(P - (P - I) * cov + rng.normal(0, 4.0, cov.shape)), 0, 255)
    return lum, (x0, y0, L)


def bench():
    W, f, a = 10.74, 1.699, 15.0           # 11r pooled pen
    pred_ren = (W - f) * math.sin(math.radians(a)) + f        # the engine pen's own mark
    print(f"pen W {W} f {f} a {a}: engine pen's horizontal mark {pred_ren:.2f} px")
    rows = {}
    for sigma in (1.2, 2.0):
        for kind in ("fixed", "turned", "wedge"):
            lum, (x0, y0, L) = _synth(kind, W, f, a, sigma)
            pts = [(x0 - LEAD * W, y0), (x0 + L, y0)]
            prof = profile(lum, 175.0, 35.0, pts, x0 - LEAD * W, x0 + L + 0.5 * W, W)
            u = np.array([(p[0] - x0) / W for p in prof]); m = np.array([p[1] for p in prof])
            hw = np.array([p[2] for p in prof])
            mid = (u > 2.5) & (u < 5.0)
            lead = (u > -0.5) & (u < 1.0)
            cy = np.array([p[5] for p in prof])
            thick = lead & (m > 1.3 * np.median(m[mid]))
            r = {"mid_mass": float(np.median(m[mid])), "mid_half": float(np.median(hw[mid])),
                 "thick_centre_minus_mid_nibs": float((np.mean(cy[thick]) - np.median(cy[mid])) / W)
                 if thick.any() else None,
                 "lead_mass_max": float(m[lead].max()),
                 "lead_mass_mean": float(m[lead].mean()),
                 "lead_over_mid": float(m[lead].mean() / np.median(m[mid])),
                 "profile_by_quarter_nib": [round(float(np.mean(m[(u >= q) & (u < q + 0.25)])), 2)
                                            for q in np.arange(-0.75, 2.5, 0.25)]}
            rows[f"{kind} sigma {sigma}"] = r
            print(f"{kind:7s} sigma {sigma}: mid mass {r['mid_mass']:.2f} half {r['mid_half']:.2f} | "
                  f"lead mean {r['lead_mass_mean']:.2f} max {r['lead_mass_max']:.2f} "
                  f"ratio {r['lead_over_mid']:.2f} | thick part centre vs bar {r['thick_centre_minus_mid_nibs']}")
            print("        u -0.75..2.5 by 1/4:", r["profile_by_quarter_nib"])
    return rows


# --- the turn, fitted to the leaves -------------------------------------------------------

STEP = 0.125     # profile bins, nib widths from the ink start
SPAN = (-0.25, 2.5)
MID = {"t": (2.75, 5.5), "g": (2.75, 5.5), "z": (2.75, 5.5), "d": (1.0, 1.6)}


def aligned(cols, mid):
    """(bin centres, thickness / bar) of one profile, aligned to its own ink start
    (first column at least 0.15 nib widths thick); cols are (q nib widths, thickness nibs)."""
    q = np.array([c[0] for c in cols]); m = np.array([c[1] for c in cols])
    sel = (q > mid[0]) & (q < mid[1])
    ink = np.nonzero(m >= 0.15)[0]
    if sel.sum() < 3 or not len(ink):
        return None
    q = q - q[ink[0]]
    m = m / np.median(m[sel])
    edges = np.arange(SPAN[0], SPAN[1] + STEP, STEP)
    out = np.full(len(edges) - 1, np.nan)
    for i, (lo, hi) in enumerate(zip(edges, edges[1:])):
        b = m[(q >= lo) & (q < hi)]
        if len(b):
            out[i] = b.mean()
    return (edges[:-1] + STEP / 2), out


def leaf_profile(key, path):
    """Median aligned profile over every clean instance of a key (bar_profile JSON)."""
    J = json.load(open(path))
    rows = []
    for ins in J["instances"]:
        W, s0 = ins["W_px"], ins["start_u"]
        cols = [((u - s0) * F.W_PX / W, m / W) for u, m, h, mg, nb, *_ in ins["columns"] if not (mg or nb)]
        r = aligned(cols, MID[key])
        if r is not None:
            rows.append(r[1])
    R = np.array(rows)
    n = np.sum(np.isfinite(R), 0)
    med = np.array([np.nanmedian(c) if k >= 5 else np.nan for c, k in zip(R.T, n)])
    edges = np.arange(SPAN[0], SPAN[1] + STEP, STEP)
    return edges[:-1] + STEP / 2, med, len(rows)


def turn_fit(key, path, sigma=1.6):
    """Grid fit of the engine turn (delta deg at the start, back to the page angle after
    `over` nib widths) to the leaves' median profile, by the same alignment and binning."""
    W, f, a = 10.74, 1.699, 15.0
    qc, leaf, n = leaf_profile(key, path)
    best = []
    for delta in np.arange(0.0, 47.5, 2.5):
        for over in np.arange(0.25, 2.51, 0.25):
            lum, (x0, y0, L) = _synth("turn", W, f, a, sigma, delta=delta, over=over)
            pr = profile(lum, 175.0, 35.0, [(x0 - LEAD * W, y0), (x0 + L, y0)], x0 - LEAD * W, x0 + L, W)
            cols = [((p[0] - x0) / W, p[1] / W) for p in pr]
            r = aligned(cols, MID[key])
            if r is None:
                continue
            ok = np.isfinite(leaf) & np.isfinite(r[1])
            best.append((float(np.sqrt(np.mean((r[1][ok] - leaf[ok]) ** 2))), float(delta), float(over)))
            if delta == 0.0:
                break        # no turn: over does not matter
    best.sort()
    return {"key": key, "instances": n, "best": best[:5],
            "no_turn_rms": min(b[0] for b in best if b[1] == 0.0),
            "leaf_profile": [[round(float(x), 3), None if not np.isfinite(y) else round(float(y), 3)]
                             for x, y in zip(qc, leaf)]}


# --- leaves ------------------------------------------------------------------------------

def measure(key, fit):
    si, (ua, ub) = HEADLINE[key]
    glyphs = K.glyphs_of(fit)
    pl = fit["checks"]["placements_train"]
    inst = []
    for page, (img, lines, train, _test, nib_px) in K.PAGES.items():
        rgb = np.asarray(Image.open(K.FULL / img).convert("RGB"))
        lum_all = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)
        ln = json.load(open(K.ROOT / lines))
        a, W, f = WM.page_pen(page)
        for (line, x0, x1, keys) in train:
            p = pl.get(f"{page}:{line}:{keys}")
            if not p or key not in keys:
                continue
            top, base = F.body_rows(rgb, ln, line, x0, x1)
            y0, y1 = top - 40, base + 40
            lum = lum_all[y0:y1]
            band = broadnib.ink_mask(rgb[y0:y1, :])
            edt = ndimage.distance_transform_edt(band)
            xa, xb = max(0, x0 - 40), min(rgb.shape[1], x1 + 40)
            I = float(np.median(lum[:, xa:xb][edt[:, xa:xb] >= 3]))
            far = ~ndimage.binary_dilation(band, iterations=4)
            P = float(np.median(lum[:, xa:xb][far[:, xa:xb]]))
            oy = top - y0 + p["dy"] * F.W_PX
            for i, k in enumerate(keys):
                if k != key:
                    continue
                lx = x0 + p["xs"][i] * F.W_PX
                others = np.zeros(band.shape, bool)
                for j, kk in enumerate(keys):
                    if j != i and kk in glyphs:
                        others |= WM.letter_ink(glyphs[kk], x0 + p["xs"][j] * F.W_PX, oy, nib_px, a,
                                                band.shape, f)
                others = ndimage.binary_dilation(others, iterations=max(1, int(0.3 * W)))
                st = glyphs[key]["strokes"][si]
                pts = [(lx + px * F.W_PX, oy + py * F.W_PX) for px, py in st if ua <= px <= ub]
                sx = min(q[0] for q in pts)
                pts = [(sx - LEAD * W, pts[0][1] if pts[0][0] == sx else min(pts)[1])] + pts
                prof = profile(lum, P, I, pts, sx - LEAD * W, max(q[0] for q in pts), W, others)
                inst.append({"page": page, "line": line, "word": keys, "index": i,
                             "W_px": W, "pen_deg": a, "floor_px": f,
                             "start_u": round((sx - lx) / F.W_PX, 3),
                             "band_y0": int(y0), "x_px0": int(prof[0][0]) if prof else None,
                             "columns": [[round((x - lx) / F.W_PX, 3), round(m, 2), round(h, 2), mg, nb,
                                          round(c, 2), ra, rb] for x, m, h, mg, nb, c, ra, rb in prof]})
    return inst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--bench", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--fit", default=str(WM.FIT))
    ap.add_argument("--turn", help="DIR of bar_KEY.json: fit the engine turn to each key's profile")
    a = ap.parse_args()
    if a.bench:
        bench()
        return
    if a.turn:
        res = {k: turn_fit(k, pathlib.Path(a.turn) / f"bar_{k}.json") for k in a.keys}
        for k, r in res.items():
            print(k, r["instances"], "instances; no turn rms %.3f; best (rms, delta, over):" % r["no_turn_rms"],
                  [tuple(round(x, 3) for x in b) for b in r["best"]], flush=True)
        if a.out:
            json.dump(res, open(pathlib.Path(a.out) / "turn_fit.json", "w"), indent=1)
        return
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    fit = json.load(open(a.fit))
    for key in a.keys:
        inst = measure(key, fit)
        json.dump({"key": key, "headline": HEADLINE[key], "instances": inst},
                  open(out / f"bar_{key}.json", "w"), indent=1)
        print(key, len(inst), "instances", flush=True)


if __name__ == "__main__":
    main()
