"""Where a letter's ink is heavier or lighter than the measured rigid pen can make it.

For every placed instance of a glyph (training words, placements from the installed fit):

1. the page ink of the word's line band (broadnib.ink_mask) is skeletonised;
2. skeleton pixels are kept if they lie within the letter's own fitted strokes (rendered
   at page resolution with that page's nib, dilated by half a nib width) and are not
   closer to a neighbouring letter's strokes;
3. at each kept pixel: width = 2*EDT - 1, direction from a PCA of skeleton pixels within
   RADIUS (curved spots are kept: a bowl is curved everywhere), and the width the page's
   pooled pen (broadnib angle a, width W, floor f) predicts for that direction,
   w(h) = sqrt((W sin(h - a))^2 + f^2);
4. the residual (measured - predicted, in nib widths) and the pen angle that would explain
   the measured width are pooled on a grid in the glyph's own units.

A residual near 0 everywhere means a rigid pen at the measured angle explains the letter.
A positive region where the ink runs near the pen angle (a "thin" direction) means the
scribe turned the pen there, or the stroke direction there differs from the skeleton's.

    python calibration/kells/weight_map.py KEY [KEY ...] --out DIR

Writes DIR/weight_KEY.json (grid of median residuals and implied angles, with counts) and
DIR/weight_KEY.png (the instances, skeleton pixels coloured by residual: red heavier,
blue lighter than the rigid pen; manuscript crops, so keep it out of the repository).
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
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from calibration import broadnib                      # noqa: E402
from calibration.kells import fit_8v as F             # noqa: E402
from calibration.kells import fit_kells as K          # noqa: E402
from scriptorium.backends import nib                  # noqa: E402
from scriptorium.skeleton import Stroke, sample       # noqa: E402
from scriptorium.tools import RigidNib                # noqa: E402

FIT = ROOT / "data" / "hands" / "kells_8v_majuscule.json"
NIBS = {"8v": "f008v", "9r": "f009r", "9v": "f009v", "10r": "f010r"}
RADIUS = 5
GRID = 0.5            # glyph units per grid cell


def page_pen(page):
    p = json.load(open(ROOT / "data" / "kells" / f"{NIBS[page]}_nib.json"))["pooled"]
    return p["angle_deg"], p["W_px"], p["floor_px"]


def letter_ink(glyph, lx, oy, nib_px, angle, shape, floor_px=0.0):
    """Rendered fitted strokes of one letter at page resolution (bool mask), with the page's
    pooled pen (width and hairline floor) and never the glyph's own weight: this mask only
    decides which skeleton pixels belong to the letter, and the weight is what is measured."""
    img = Image.new("L", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(img)
    for k, st in enumerate(glyph["strokes"]):
        pts = [(lx + px * F.W_PX, oy + py * F.W_PX) for px, py in st]
        a = F.edge_angle(pts) if k in glyph.get("edge", ()) else angle
        s = Stroke(pts, angle=[(0, a), (1, a)], smooth=len(pts) > 2)
        for sh in nib.render(sample(s, a, 1.0), RigidNib(nib_px - floor_px, flex=floor_px)):
            d.polygon(sh["points"], fill=255)
    return np.asarray(img) > 127


def directions(sk, ys, xs):
    pts = np.stack(np.nonzero(sk), 1)
    tree = cKDTree(pts)
    out = np.full(len(ys), np.nan)
    for n, (y, x) in enumerate(zip(ys, xs)):
        idx = tree.query_ball_point((y, x), RADIUS)
        if len(idx) < RADIUS:
            continue
        P = pts[idx].astype(float); P -= P.mean(0)
        ev, evec = np.linalg.eigh(P.T @ P)
        vy, vx = evec[:, 1]
        out[n] = math.degrees(math.atan2(-vy, vx)) % 180.0
    return out


def implied_angle(h, w, W, f, a0):
    """Pen angle explaining width w for direction h, the root nearest a0 (None if w > W)."""
    s = math.sqrt(max(w * w - f * f, 0.0)) / W
    if s > 1:
        return None
    d = math.degrees(math.asin(s))
    cands = [(h - d) % 180, (h + d) % 180, (h - 180 + d) % 180, (h + 180 - d) % 180]
    best = min(cands, key=lambda c: min(abs(c - a0), 180 - abs(c - a0)))
    return best if best <= 150 else best - 180


def measure(key, fit):
    glyphs = K.glyphs_of(fit)
    pl = fit["checks"]["placements_train"]
    samples, tiles = [], []
    for page, (img, lines, train, _test, nib_px) in K.PAGES.items():
        rgb = np.asarray(Image.open(K.FULL / img).convert("RGB"))
        ln = json.load(open(K.ROOT / lines))
        a, W, f = page_pen(page)
        for (line, x0, x1, keys) in train:
            p = pl.get(f"{page}:{line}:{keys}")
            if not p or key not in keys:
                continue
            top, base = F.body_rows(rgb, ln, line)
            y0, y1 = top - 40, base + 40
            band = broadnib.ink_mask(rgb[y0:y1, :])
            oy = top - y0 + p["dy"] * F.W_PX
            masks = [letter_ink(glyphs[k], x0 + p["xs"][i] * F.W_PX, oy, nib_px, a, band.shape, f)
                     for i, k in enumerate(keys)]
            dist = [ndimage.distance_transform_edt(~m) for m in masks]
            sk = skeletonize(band)
            dt = ndimage.distance_transform_edt(band)
            for i, k in enumerate(keys):
                if k != key:
                    continue
                own = dist[i] <= nib_px / 2
                if len(keys) > 1:
                    others = np.min([d for j, d in enumerate(dist) if j != i], axis=0)
                    own &= dist[i] < others
                ys, xs = np.nonzero(sk & own)
                if not len(ys):
                    continue
                hs = directions(sk, ys, xs)
                lx = x0 + p["xs"][i] * F.W_PX
                rec = []
                for y, x, h in zip(ys, xs, hs):
                    if np.isnan(h):
                        continue
                    w = 2 * dt[y, x] - 1
                    pred = math.sqrt((W * math.sin(math.radians(h - a))) ** 2 + f * f)
                    rec.append(((x - lx) / F.W_PX, (y - oy) / F.W_PX, h, w / W, (w - pred) / W,
                                implied_angle(h, w, W, f, a)))
                samples += rec
                tiles.append((rgb[y0:y1], lx, oy, rec, f"{page} l{line} {keys}"))
    return samples, tiles


def grid(samples):
    cells = {}
    for u, v, h, w, r, ia in samples:
        c = (math.floor(u / GRID), math.floor(v / GRID))
        cells.setdefault(c, []).append((h, w, r, ia))
    out = []
    for (cu, cv), s in sorted(cells.items()):
        if len(s) < 6:
            continue
        r = np.median([x[2] for x in s])
        ias = [x[3] for x in s if x[3] is not None]
        hs = np.radians([x[0] for x in s]) * 2
        hmean = math.degrees(math.atan2(np.sin(hs).mean(), np.cos(hs).mean())) / 2 % 180
        out.append({"u": round((cu + 0.5) * GRID, 2), "v": round((cv + 0.5) * GRID, 2), "n": len(s),
                    "dir_deg": round(hmean, 1), "width_nibs": round(float(np.median([x[1] for x in s])), 3),
                    "residual_nibs": round(float(r), 3),
                    "implied_angle_deg": round(float(np.median(ias)), 1) if ias else None})
    return out


def sheet(tiles, key, out):
    """Instances side by side, skeleton pixels coloured by residual."""
    Z, u, ims = 4, F.W_PX, []
    for band, lx, oy, rec, lab in tiles:
        x0 = int(lx - 1.5 * u)
        crop = Image.fromarray(band).crop((x0, 0, int(lx + 9.5 * u), band.shape[0]))
        crop = crop.resize((crop.width * Z, crop.height * Z), Image.LANCZOS).convert("RGB")
        d = ImageDraw.Draw(crop)
        for (uu, vv, _h, _w, r, _ia) in rec:
            x, y = (lx + uu * u - x0) * Z, (oy + vv * u) * Z
            col = (220, 0, 0) if r > 0.15 else (0, 70, 230) if r < -0.15 else (0, 170, 0)
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=col)
        d.text((4, 4), lab, fill=(200, 0, 0))
        ims.append(crop)
    if not ims:
        return
    w = max(i.width for i in ims); h = max(i.height for i in ims); cols = 4
    S = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)), "white")
    for n, im in enumerate(ims):
        S.paste(im, ((n % cols) * w, (n // cols) * h))
    S.save(out / f"weight_{key}.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    fit = json.load(open(FIT))
    for key in a.keys:
        samples, tiles = measure(key, fit)
        g = grid(samples)
        r = np.array([s[4] for s in samples])
        summary = {"key": key, "instances": len(tiles), "samples": len(samples),
                   "residual_median_nibs": round(float(np.median(r)), 3) if len(r) else None,
                   "share_heavier_015": round(float((r > 0.15).mean()), 3) if len(r) else None,
                   "grid_unit_nibs": GRID, "grid": g}
        json.dump(summary, open(out / f"weight_{key}.json", "w"), indent=1)
        sheet(tiles, key, out)
        print(key, {k: summary[k] for k in ("instances", "samples", "residual_median_nibs",
                                            "share_heavier_015")}, flush=True)


if __name__ == "__main__":
    main()
