"""Post-fit checks for the Kells 8v skeletons, and the hand file the engine reads.

1. Measured advance per glyph: the mean gap from a letter's placement to the next one in
   the fitted TRAIN words (this is spacing as written, not a designed sidebearing).
2. Composed test: the TEST words written purely from the frozen skeletons and measured
   advances; only the word's x shift and vertical offset are searched. This is the check
   that matters for using the glyphs as a font: nothing per letter is fitted.
3. Nib-angle check on the composed test: the same, with the nib angle moved off the
   measurement. If the measured angle is not near the best, the skeletons absorbed it.

    python calibration/kells/eval_8v.py PAGE.jpg LINES.json FIT.json HAND_OUT.json
"""
from __future__ import annotations
import json
import pathlib
import sys
from collections import defaultdict

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from calibration.kells import fit_8v as F  # noqa: E402


def measured_advances(fit):
    gaps = defaultdict(list)
    for key, pl in fit["fit"]["placements_train"].items():
        keys = key.split(":", 1)[1]
        xs = pl["xs"]
        for i in range(len(keys) - 1):
            gaps[keys[i]].append(xs[i + 1] - xs[i])
    return {k: (float(np.median(v)), len(v)) for k, v in gaps.items()}


def composed_iou(m, w, adv):
    best = 0.0
    xs = np.concatenate([[0], np.cumsum([adv[k] for k in w.keys[:-1]])])
    for sx in np.arange(-2, 2.01, 0.25):
        for dy in np.arange(-1.0, 1.01, 0.25):
            w.xs = list(xs + sx); w.dy = dy
            best = max(best, m.score(w))
    return best


def main():
    page = np.asarray(Image.open(sys.argv[1]).convert("RGB"))
    lines = json.load(open(sys.argv[2]))
    fit = json.load(open(sys.argv[3]))
    adv_n = measured_advances(fit)
    glyphs = {k: {"advance": v["advance"], "strokes": [list(map(tuple, s)) for s in v["strokes"]]}
              for k, v in fit["glyphs"].items()}
    adv = {k: adv_n.get(k, (glyphs[k]["advance"], 0))[0] for k in glyphs}
    test = [F.Word(page, lines, *w) for w in F.TEST]
    res = {}
    for ang in [6.0, 11.0, 16.0, 21.0, 26.0]:
        F.ANGLE = ang
        m = F.Model(glyphs)
        res[ang] = {f"{w.line}:{w.keys}": round(composed_iou(m, w, adv), 4) for w in test}
        print(f"angle {ang}: composed test IoU {np.mean(list(res[ang].values())):.4f}", flush=True)
    F.ANGLE = fit["nib"]["angle_deg"]
    hand = {k: v for k, v in fit.items() if k != "fit"}
    for k, g in hand["glyphs"].items():
        g["measured_advance"] = round(adv[k], 3)
        g["advance_instances"] = adv_n.get(k, (None, 0))[1]
    hand["checks"] = {
        "iou_train_unfitted_mean": round(float(np.mean(list(fit["fit"]["iou_train_unfitted"].values()))), 4),
        "iou_test_unfitted_mean": round(float(np.mean(list(fit["fit"]["iou_test_unfitted"].values()))), 4),
        "iou_train_mean": round(float(np.mean(list(fit["fit"]["iou_train"].values()))), 4),
        "iou_test_mean": round(float(np.mean(list(fit["fit"]["iou_test"].values()))), 4),
        "iou_test_composed": res[16.0],
        "iou_test_composed_mean_by_angle": {str(a): round(float(np.mean(list(r.values()))), 4) for a, r in res.items()},
        "words": {"train": fit["fit"]["train_words"], "test": fit["fit"]["test_words"]},
    }
    json.dump(hand, open(sys.argv[4], "w"), indent=1)


if __name__ == "__main__":
    main()
