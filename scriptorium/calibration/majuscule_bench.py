"""Test bench for the broad-nib instrument on a round, majuscule-like hand.

These pages exist only to test instruments. The letters are crude round-hand skeletons
(bowls, stems, a diagonal, an arch), not a model of any scribe's letters. What matters is
that they cover all stroke directions, as round book hands do, and that every page is
written with a *known* nib width, nib angle and body height, and then degraded like a scan.

    python calibration/majuscule_bench.py [--quick] [--json out.json] [--png sample.png]
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from calibration import broadnib                      # noqa: E402
from calibration.instrument_check import degrade      # noqa: E402
from scriptorium.backends import nib                  # noqa: E402
from scriptorium.skeleton import Stroke, sample       # noqa: E402
from scriptorium.tools import RigidNib                # noqa: E402

# Unit letters: x-height 1, y down (0 = top of body, 1 = baseline). (strokes, advance)
L_BOWL = [(0.5, 0.0), (0.15, 0.18), (0.04, 0.5), (0.15, 0.82), (0.5, 1.0)]
R_BOWL = [(0.5, 0.0), (0.85, 0.18), (0.96, 0.5), (0.85, 0.82), (0.5, 1.0)]
LETTERS = {
    "o": ([L_BOWL, R_BOWL], 1.0),
    "c": ([L_BOWL, [(0.5, 0.0), (0.75, 0.04), (0.85, 0.14)]], 0.85),
    "e": ([L_BOWL, [(0.5, 0.0), (0.78, 0.08), (0.82, 0.3), (0.55, 0.45), (0.1, 0.48)]], 0.85),
    "i": ([[(0.15, 0.0), (0.15, 1.0)]], 0.35),
    "n": ([[(0.1, 0.0), (0.1, 1.0)], [(0.1, 0.1), (0.8, 0.9)], [(0.8, 0.0), (0.8, 1.0)]], 0.95),
    "u": ([[(0.1, 0.0), (0.1, 0.65), (0.25, 0.92), (0.5, 1.0), (0.75, 0.85)], [(0.8, 0.0), (0.8, 1.0)]], 0.95),
    "a": ([L_BOWL, [(0.45, 0.0), (0.75, 0.1), (0.8, 0.4), (0.8, 1.0)]], 0.95),
    "d": ([L_BOWL, [(0.5, 1.0), (0.78, 0.7), (0.8, 0.2), (0.6, -0.35), (0.25, -0.5)]], 0.95),
    "m": ([[(0.1, 0.1), (0.1, 1.0)], [(0.1, 0.25), (0.35, 0.0), (0.6, 0.25), (0.6, 1.0)],
           [(0.6, 0.25), (0.85, 0.0), (1.1, 0.25), (1.1, 1.0)]], 1.3),
    "t": ([[(0.0, 0.05), (0.85, 0.0)], [(0.42, 0.02), (0.3, 0.5), (0.45, 0.95), (0.75, 0.9)]], 0.9),
}


def synth_page(W=12.0, angle=10.0, body_nibs=4.0, jitter=0.0, lines=8, width_px=1100, seed=1):
    """Return (coverage float page, truth). jitter: per-stroke nib angle spread (sd, deg)."""
    rng = np.random.default_rng(seed)
    xh = body_nibs * W
    pitch = 3.0 * xh
    H = int(pitch * lines + 4 * xh)
    ss = 2
    img = Image.new("L", (width_px * ss, H * ss), 0)
    dr = ImageDraw.Draw(img)
    tool = RigidNib(W * ss)
    keys = list(LETTERS)
    used = []
    for li in range(lines):
        top = 2 * xh + li * pitch
        x = 2 * xh
        while x < width_px - 3 * xh:
            for _ in range(int(rng.integers(2, 7))):
                strokes, adv = LETTERS[keys[int(rng.integers(len(keys)))]]
                for pts in strokes:
                    a = angle + (rng.normal(0, jitter) if jitter else 0.0)
                    used.append(a)
                    st = Stroke([((x + px * xh) * ss, (top + py * xh) * ss) for px, py in pts],
                                angle=[(0.0, a), (1.0, a)], smooth=len(pts) > 2)
                    for sh in nib.render(sample(st, a, 0.6 * ss), tool):
                        dr.polygon(sh["points"], fill=255)
                x += (adv + 0.18) * xh
                if x > width_px - 3 * xh:
                    break
            x += 0.6 * xh
    cov = np.asarray(img.resize((width_px, H), Image.LANCZOS)).astype(np.float32) / 255
    return cov, {"W_px": W, "angle_deg": angle, "mean_stroke_angle_deg": float(np.mean(used)),
                 "body_px": xh, "jitter_deg": jitter}


def run(cases, png=None):
    out = []
    for i, c in enumerate(cases):
        cov, truth = synth_page(c["W"], c["angle"], c["body_nibs"], c["jitter"])
        page = degrade(cov, blur=c["blur"], noise=6.0, jpeg=85)
        if png and i == 0:
            page.save(png)
        m = broadnib.measure(np.asarray(page))
        row = {**c, "true_angle": truth["mean_stroke_angle_deg"], "true_W": truth["W_px"]}
        if "error" in m:
            row["error"] = m["error"]
        else:
            da = (m["angle_deg"] - row["true_angle"] + 90) % 180 - 90
            row.update(meas_angle=m["angle_deg"], err_angle=da, meas_W=m["W_px"],
                       err_W_rel=m["W_px"] / row["true_W"] - 1, floor=m["floor_px"],
                       rms=m["rms_px"], rms_rel=m["rms_rel"], bins=m["bins"], valid=m["valid"],
                       thinnest=m["thinnest_bin_deg"], samples=m["samples"])
        out.append(row)
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
    return out


def summarise(rows):
    ok = [r for r in rows if "err_angle" in r]
    print(f"\n{len(ok)}/{len(rows)} cases measured, {sum(r['valid'] for r in ok)} pass the validity gate;"
          f" bins min {min(r['bins'] for r in ok)}, rms/W max {max(r['rms_rel'] for r in ok):.3f}")
    for key in ("angle", "W", "blur", "jitter", "body_nibs"):
        if key == "angle":
            groups = sorted({r["angle"] for r in ok})
            name = "angle"
        else:
            groups = sorted({r[key] for r in ok}); name = key
        for g in groups:
            s = [r for r in ok if r[name] == g]
            ea = np.array([r["err_angle"] for r in s]); ew = np.array([r["err_W_rel"] for r in s])
            print(f"  {name}={g}: angle err mean {ea.mean():+.1f} sd {ea.std():.1f} max|{np.abs(ea).max():.1f}|;"
                  f" W err mean {100*ew.mean():+.0f}% sd {100*ew.std():.0f}%  (n={len(s)})")


def scope():
    """Pages outside the domain must be flagged invalid: real and synthetic Textura."""
    from calibration.instrument_check import synth_page as tsynth
    rows = []
    for f in (ROOT.parent / "n.png", ROOT.parent / "m.png"):
        m = broadnib.measure(np.asarray(Image.open(f).convert("RGB")))
        rows.append((f.name, "36 head/stem, 45 foot", m))
    for ang in (20.0, 30.0, 40.0):
        for tw in (False, True):
            cov, _ = tsynth(w=34.0, angle=ang, twist=tw)
            m = broadnib.measure(np.asarray(degrade(cov, blur=1.0)), radius=8)
            rows.append((f"synthetic textura {ang:.0f}{' twist' if tw else ''}", ang, m))
    bad = 0
    for name, truth, m in rows:
        v = m.get("valid", False)
        bad += v
        print(f"  {name:28s} truth {truth!s:22s} -> valid={v}  " +
              (m["error"] if "error" in m else f"angle {m['angle_deg']:.1f} bins {m['bins']} rms/W {m['rms_rel']:.3f}"))
    print("scope check:", "PASS (all rejected)" if not bad else f"FAIL ({bad} accepted)")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--png")
    ap.add_argument("--scope", action="store_true", help="check that Textura is rejected")
    args = ap.parse_args()
    if args.scope:
        scope(); return
    if args.quick:
        cases = [dict(W=12.0, angle=a, body_nibs=4.0, jitter=0.0, blur=1.5) for a in (0.0, 10.0, 20.0, 35.0)]
    else:
        cases = [dict(W=W, angle=a, body_nibs=b, jitter=j, blur=bl)
                 for a, W, b, j, bl in itertools.product([0.0, 5.0, 10.0, 15.0, 20.0, 30.0, 40.0],
                                                         [9.0, 12.0, 16.0], [3.5, 5.0],
                                                         [0.0, 5.0], [0.8, 2.0])]
    rows = run(cases, args.png)
    summarise(rows)
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main()
