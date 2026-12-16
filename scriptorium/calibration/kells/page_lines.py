"""Text-line centres and per-line pen of a Kells text page (Hand A layout).

Line centres (the method used for 9v, made a tool): the ink mask (broadnib.ink_mask) of
the text area BOX (full-resolution px; it leaves out the foot of the leaf and the
"(c) The Board of Trinity College Dublin" strip) is projected onto the rows, smoothed over
SMOOTH rows, and the peaks at least MIN_PITCH apart and above HEIGHT ink fraction
(scipy find_peaks) are the lines, top to bottom.

Pen per line (as for 8v-10r): broadnib.measure on rows centre +-BAND, columns NIB_X0..NIB_X1;
pooled = broadnib.measure on the bands of the valid lines stacked.

    python calibration/kells/page_lines.py LEAF.jpg                # print centres
    python calibration/kells/page_lines.py LEAF.jpg --check REC     # compare with a record
    python calibration/kells/page_lines.py LEAF.jpg --nib OUT.json  # per-line pen too

Checked against the recorded line centres of 8v, 9r, 9v and 10r (`--check`), and the pen
against their nib records, before use on a new page (notes/book-of-kells.md, 10v).
"""
from __future__ import annotations
import argparse
import json
import pathlib
import sys

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.signal import find_peaks

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from calibration import broadnib   # noqa: E402

BOX = (463, 2179, 231, 2736)    # x0, x1, y0, y1: 200-940 x 100-1180 in 1100-px-wide view units
NIB_X0, NIB_X1 = 579, 2097
SMOOTH = 25               # rows
MIN_PITCH = 90            # rows; the line pitch is 123-137
HEIGHT = 0.05             # ink fraction of a row
BAND = 55                 # rows either side of a centre for the pen
KEYS = ("valid", "angle_deg", "W_px", "floor_px", "rms_rel", "bins", "samples")


def line_centres(rgb: np.ndarray) -> list[int]:
    x0, x1, y0, y1 = BOX
    dark = broadnib.ink_mask(rgb[y0:y1, x0:x1])
    prof = ndimage.uniform_filter1d(dark.mean(1), SMOOTH)
    peaks, _ = find_peaks(prof, distance=MIN_PITCH, height=HEIGHT)
    return [int(p + y0) for p in peaks]


def _r(r):
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k in KEYS}


def line_pens(rgb: np.ndarray, centres: list[int]) -> dict:
    bands = [rgb[c - BAND:c + BAND, NIB_X0:NIB_X1] for c in centres]
    per = [_r(broadnib.measure(b)) for b in bands]
    ok = [b for b, r in zip(bands, per) if r.get("valid")]
    pooled = _r(broadnib.measure(np.concatenate(ok))) if ok else {"valid": False}
    return {"instrument": f"calibration/broadnib.py, one band per line (line centre +-{BAND} px, "
                          f"x {NIB_X0}-{NIB_X1} px)", "per_line": per, "pooled": pooled}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("leaf")
    ap.add_argument("--check")
    ap.add_argument("--nib")
    a = ap.parse_args()
    rgb = np.asarray(Image.open(a.leaf).convert("RGB"))
    c = line_centres(rgb)
    print(len(c), c)
    if a.check:
        rec = json.load(open(a.check))
        if len(rec) == len(c):
            d = np.array(c) - np.array(rec)
            print("record", len(rec), "lines; max |difference|", int(np.abs(d).max()), "px", d.tolist())
        else:
            print("record has", len(rec), "lines, found", len(c))
    if a.nib:
        res = line_pens(rgb, json.load(open(a.check)) if a.check else c)
        json.dump(res, open(a.nib, "w"), indent=1)
        print("pooled", res["pooled"])


if __name__ == "__main__":
    main()
