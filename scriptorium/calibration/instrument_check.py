"""Test bench: measure the measuring instruments against synthetic pages of known truth.

Writes pages with the engine (Textura minims at a chosen nib width, nib angle, slant,
minim period and line pitch), degrades them like the Rosenbach scans (edge blur, ink and
parchment colour, noise, JPEG), runs the instruments, and reports error against truth.

    python calibration/instrument_check.py [--quick] [--json out.json]
"""
from __future__ import annotations
import argparse
import copy
import io
import itertools
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from calibration import manuscript_metrics as mm   # noqa: E402
from scriptorium.backends import nib                # noqa: E402
from scriptorium.glyphs import textura              # noqa: E402
from scriptorium.skeleton import sample             # noqa: E402
from scriptorium.tools import RigidNib              # noqa: E402

INK = (113, 103, 91)        # measured median ink colour, main hand
PAPER = (232, 222, 204)


def truth_stem_run(w, angle, slant):
    """Horizontal run of a stem written with nib angle `angle` leaning `slant` deg right."""
    h = math.radians(90 - slant)
    return w * abs(math.sin(h - math.radians(angle))) / math.sin(h)


def synth_page(w=34.0, angle=30.0, slant=0.0, twist=False, pitch=186.0, lines=17,
               block_w=1800, seed=1):
    """Return (RGB uint8 page, truth dict). twist=True keeps the calibrated per-vertex
    angle profile (36/36/35/31/45) shifted so that the stem angle equals `angle`."""
    rng = np.random.default_rng(seed)
    d = copy.deepcopy(textura.load())
    if twist:
        off = angle - d["minim"]["angles"][1]
        d["minim"]["angles"] = [a + off for a in d["minim"]["angles"]]
        d["join"]["angle"] += off
    else:
        d["minim"]["angles"] = [angle] * 5
        d["join"]["angle"] = angle
    per = d["minim_period"]
    W, H = block_w + 800, int(pitch * lines + 1000)
    ss = 2                                                  # supersample
    img = Image.new("L", (W * ss, H * ss), 0)
    dr = ImageDraw.Draw(img)
    tool = RigidNib(w * ss)
    t = math.tan(math.radians(slant))
    pts_y = [p[1] for p in d["minim"]["points"]]
    top_u, bot_u = min(pts_y), max(pts_y)
    for li in range(lines):
        y0 = 500 + li * pitch
        x = 400.0
        base = y0 + bot_u * w
        while x < 400 + block_w - 5 * per * w:
            k = int(rng.integers(1, 5))
            strokes = textura.minims(k, unit=w, origin=(x, y0), data=d)
            for st in strokes:
                st.points = [(px + (base - py) * t, py) for px, py in st.points]
                st.points = [(px * ss, py * ss) for px, py in st.points]
                for sh in nib.render(sample(st, 0, 1.0 * ss), tool):
                    dr.polygon(sh["points"], fill=255)
            x += (k - 1) * per * w + per * w + 1.2 * w       # minims + word gap
    cov = np.asarray(img.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    truth = {"nib_width_px": w, "nib_angle_deg": angle, "slant_deg": slant, "pitch_px": pitch,
             "stem_run_px": truth_stem_run(w, angle, slant), "period_px": per * w,
             "minim_ink_height_px": None, "twist": twist}
    return cov, truth


def degrade(cov, blur=2.0, noise=6.0, jpeg=85, seed=2):
    rng = np.random.default_rng(seed)
    c = Image.fromarray((cov * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)) if blur else \
        Image.fromarray((cov * 255).astype(np.uint8))
    c = np.asarray(c).astype(np.float32)[..., None] / 255
    paper = np.array(PAPER, np.float32) + rng.normal(0, noise, c.shape[:2] + (1,)) * np.array([1, 1, 1])
    rgb = paper * (1 - c) + np.array(INK, np.float32) * c
    im = Image.fromarray(rgb.clip(0, 255).astype(np.uint8))
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=jpeg); buf.seek(0)
    return Image.open(buf).convert("RGB")


def ink_extent(cov, pitch=186.0):
    """True minim ink height: rows of the first line (only) with coverage."""
    rows = np.where(cov[400:int(500 + pitch - 20)].max(1) > 0.5)[0]
    return float(rows.max() - rows.min()) if len(rows) else float("nan")


def run(cases, tmp):
    out = []
    for c in cases:
        cov, truth = synth_page(**{k: c[k] for k in ("w", "angle", "slant", "twist")})
        truth["minim_ink_height_px"] = ink_extent(cov)
        page = degrade(cov, blur=c["blur"])
        path = tmp / "synth.jpg"; page.save(path, quality=95)
        m = mm.measure(path, 0.5)
        row = {**c, **{f"true_{k}": v for k, v in truth.items() if k != "twist"}}
        row.update({f"meas_{k}": m.get(k) for k in
                    ("nib_angle_deg", "stem_px", "nib_width_px", "x_height_px", "pitch_px",
                     "stem_direction_deg", "lines")})
        try:
            from calibration import compare_hands as ch
            rows = ch.analyse([path])
            if rows:
                row["meas_slant_deg"] = float(np.median([r["slant_deg"] for r in rows]))
                row["meas_period_px"] = float(np.median([r["period_px"] for r in rows])) / 0.5
                row["meas_pieces_per_minim"] = float(np.median([r["pieces_per_minim"] for r in rows]))
        except Exception as e:                       # report, don't hide
            row["compare_error"] = repr(e)
        out.append(row)
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in row.items()})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--json")
    args = ap.parse_args()
    tmp = pathlib.Path("/tmp") if not args.json else pathlib.Path(args.json).parent
    if args.quick:
        cases = [dict(w=34.0, angle=30.0, slant=0.0, twist=False, blur=2.0)]
    else:
        cases = [dict(w=34.0, angle=a, slant=s, twist=tw, blur=b)
                 for a, s, tw, b in itertools.product([20.0, 30.0, 40.0], [0.0, 6.0],
                                                      [False, True], [1.0, 3.0])]
    res = run(cases, tmp)
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
