"""Compare scribal hands line by line on full-resolution page scans.

    python calibration/compare_hands.py --hand main P1.jpg P2.jpg ... --hand second Q1.jpg ...
        [--json out.json] [--panel out.png]

Per text line (core band found by manuscript_metrics):
  pieces_per_minim  separate ink pieces per minim: low = fused, continuous ductus
  slant_deg      shear angle that makes stems sharpest (positive = leaning right)
  period_nib     minim period (stem-to-stem distance), in nib widths
  stem_px        stem width after de-slanting
  weight         fraction of the core band that is ink
  gap_nib        median word gap, in nib widths
  ink_rgb        median colour of ink pixels
Nib width per page comes from manuscript_metrics (stem width and edge angle), so ratios
inherit that estimate's bias; slant, weight, ink colour and px measures do not.
"""
from __future__ import annotations
import argparse
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from calibration import manuscript_metrics as mm  # noqa: E402

SCALE = 0.5


def page_state(path):
    a = mm.load(path, SCALE)
    dark, red, blue, lum = mm.masks(a)
    paper = np.median(lum[lum > np.percentile(lum, 40)])
    py0, py1, px0, px1 = mm.page_box(lum, paper)
    sub = np.zeros_like(dark); sub[py0:py1, px0:px1] = dark[py0:py1, px0:px1]
    box = mm.text_block(sub)
    y0, y1, x0, x1 = box
    sm = mm.box_blur(lum, 1)
    region = sm[y0:y1, x0:x1]
    t = mm.otsu(region[region < np.percentile(region, 99)])
    ink = np.zeros_like(dark)
    ink[y0:y1, x0:x1] = (region < t) & ~red[y0:y1, x0:x1] & ~blue[y0:y1, x0:x1]
    return a, ink, box, mm.lines(ink, box), paper


def shear(band, deg):
    h = band.shape[0]
    out = np.zeros_like(band)
    t = math.tan(math.radians(deg))
    for r in range(h):
        out[r] = np.roll(band[r], int(round((r - h / 2) * t)))   # undo a rightward lean (+deg)
    return out


def _label(mask):
    """8-connected component labels, union-find over runs (fast enough for line bands)."""
    h, w = mask.shape
    lab = np.zeros((h, w), np.int32)
    parent = [0]
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    prev = []
    for y in range(h):
        cur = []
        for s_, e_ in mm.runs(mask[y]):
            ids = [find(l) for ps, pe, l in prev if ps <= e_ and pe >= s_ - 0]  # touching incl. diagonal
            if ids:
                r = min(ids)
                for i in ids:
                    parent[i] = r
            else:
                r = len(parent); parent.append(r)
            cur.append((s_ - 1, e_, r))
            lab[y, s_:e_] = r
        prev = cur
    roots = np.array([find(i) for i in range(len(parent))])
    return roots[lab]


def line_metrics(a, ink, box, core, stem_hint):
    _, _, x0, x1 = box
    ya, yb = core
    h = yb - ya
    band = ink[ya:yb, x0:x1].astype(np.float32)
    cols = band.sum(0)
    nz = np.where(cols > 0)[0]
    if len(nz) < 50:
        return None
    band = band[:, nz.min():nz.max() + 1]
    # Slant = 90 - dominant near-vertical ink-edge direction of this line (validated on
    # the synthetic bench); the shear-sharpness method was biased and sign-flipped.
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    hist = mm.edge_angles(mm.box_blur(lum, 1), ink, (ya, yb, x0, x1))
    smh = np.convolve(np.r_[hist[-3:], hist, hist[:3]], np.ones(7) / 7, "same")[3:-3]
    best = 90.0 - (int(np.argmax(smh[60:121])) + 60 + 0.5)
    ds = shear(band, best)
    prof = ds.sum(0)
    # stems: runs in the middle rows of the de-slanted band
    runs = [e - s for r in range(h // 3, 2 * h // 3) for s, e in mm.runs(ds[r] > 0)
            if h / 14 <= e - s <= h / 2]
    stem = float(np.median(runs)) if runs else float("nan")
    # Minim period: distances between neighbouring stem centres in the middle rows of the
    # de-slanted band, kept only where they look like stem-to-stem within a word.
    diffs = []
    for r in range(h // 3, 2 * h // 3, max(1, h // 15)):
        cs = [(s_ + e_) / 2 for s_, e_ in mm.runs(ds[r] > 0) if h / 14 <= e_ - s_ <= h / 2]
        diffs += [b_ - a_ for a_, b_ in zip(cs, cs[1:]) if 1.2 * stem_hint <= b_ - a_ <= 3.0 * stem_hint]
    period = float(np.median(diffs)) if len(diffs) > 5 else float("nan")
    # fusion: separate ink pieces per minim in the band (a hand that keeps the pen
    # moving and lets letters bite leaves fewer, larger pieces)
    lab = _label(band > 0)
    sizes = np.bincount(lab.ravel())[1:]
    pieces = int((sizes > 0.15 * stem_hint * h).sum())
    minims = band.shape[1] / period if period == period and period > 0 else float("nan")
    pieces_per_minim = pieces / minims if minims == minims and minims > 0 else float("nan")
    # word gaps: blank column runs wider than one stem
    gaps = [e - s for s, e in mm.runs(prof < 0.02 * h) if e - s > stem_hint]
    pix = a[ya:yb, x0:x1][ink[ya:yb, x0:x1]]
    return {"slant_deg": float(best), "stem_px": stem, "period_px": period,
            "weight": float(ds.mean()), "gap_px": float(np.median(gaps)) if gaps else float("nan"),
            "ink_rgb": [float(v) for v in np.median(pix, 0)] if len(pix) else None,
            "x_height_px": float(h), "pieces_per_minim": pieces_per_minim,
            "line_len_px": float(band.shape[1])}


def analyse(paths):
    rows = []
    for path in paths:
        m = mm.measure(path, SCALE)
        if "error" in m or not m.get("nib_width_px"):
            print("skip", path, m.get("error")); continue
        nib = m["nib_width_px"] * SCALE
        a, ink, box, cores, paper = page_state(path)
        for c in cores:
            r = line_metrics(a, ink, box, c, m["stem_px"] * SCALE)
            if r:
                r.update(page=pathlib.Path(path).name, nib_px=nib,
                         period_nib=r["period_px"] / nib, gap_nib=r["gap_px"] / nib,
                         paper=float(paper))
                rows.append(r)
    return rows


def summarise(rows):
    out = {}
    for k in ["slant_deg", "stem_px", "period_nib", "weight", "gap_nib", "x_height_px",
              "pieces_per_minim"]:
        v = np.array([r[k] for r in rows if r[k] == r[k]])
        out[k] = [round(float(np.percentile(v, q)), 3) for q in (25, 50, 75)] if len(v) else None
    ink = np.array([r["ink_rgb"] for r in rows if r["ink_rgb"]])
    out["ink_rgb_median"] = [round(float(x)) for x in np.median(ink, 0)]
    out["lines"] = len(rows)
    out["pages"] = sorted({r["page"] for r in rows})
    return out


def panel(hands, out, n_lines=3, width=1500):
    """Crops of the first lines of each hand's first page, same scale, stacked."""
    strips = []
    for name, paths in hands.items():
        a, ink, box, cores, _ = page_state(paths[0])
        _, _, x0, x1 = box
        ya = max(0, cores[0][0] - int(0.9 * (cores[0][1] - cores[0][0])))
        yb = cores[min(n_lines, len(cores)) - 1][1] + int(0.6 * (cores[0][1] - cores[0][0]))
        im = Image.fromarray(a[ya:yb, x0:min(x1, x0 + width)].clip(0, 255).astype(np.uint8))
        strips.append((name, im))
    W = max(im.width for _, im in strips)
    H = sum(im.height + 40 for _, im in strips)
    sheet = Image.new("RGB", (W, H), (255, 255, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet); y = 0
    for name, im in strips:
        d.text((8, y + 8), name, fill=(0, 0, 0)); sheet.paste(im, (0, y + 34)); y += im.height + 40
    sheet.save(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hand", nargs="+", action="append", required=True,
                    help="NAME page.jpg [page.jpg ...]")
    ap.add_argument("--json"); ap.add_argument("--panel")
    args = ap.parse_args()
    hands = {h[0]: h[1:] for h in args.hand}
    result = {}
    for name, paths in hands.items():
        rows = analyse(paths)
        result[name] = {"summary": summarise(rows), "lines": rows}
        print(name, json.dumps(result[name]["summary"]))
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(result, indent=1) + "\n")
    if args.panel:
        panel(hands, args.panel)


if __name__ == "__main__":
    main()
