"""The scribe's variation in one sign: the Et (&) fitted to each instance on its own.

The installed fit gives one skeleton per letter, fitted on all its instances at once. Here
the Et alone is refitted on each instance (the other letters of its word held at the
installed shapes, the word re-placed first), so each instance gets its own skeleton. The
spread between them is the hand's variation, measured; translation is removed (it belongs
to placement). Train and test words alike: this measures shape spread, it scores nothing.

    python calibration/kells/et_instances.py OUT.json
"""
from __future__ import annotations
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from calibration.kells import fit_kells as K   # noqa: E402
from calibration.kells import fit_8v as F      # noqa: E402

FIT = ROOT / "data" / "hands" / "kells_8v_majuscule.json"


def main(out):
    fit = json.load(open(FIT))
    base = K.glyphs_of(fit)
    words = [w for w in K.load_words(list(K.PAGES), "train") + K.load_words(list(K.PAGES), "test")
             if "&" in w.keys]
    inst = []
    for w in words:
        m = F.Model({k: dict(v) for k, v in base.items()})
        w.init_x(m.g); w.dy = 0.0
        m.fit_placement(w)
        before = m.score(w)
        m.fit_glyph("&", [w], iters=300, step=0.2)
        after = m.fit_placement(w, passes=2)
        pts = np.array([p for st in m.g["&"]["strokes"] for p in st], float)
        inst.append({"word": K.key(w), "iou_mean_shape": round(float(before), 4),
                     "iou_own_shape": round(float(after), 4), "points": pts.round(3).tolist()})
        print(K.key(w), round(before, 4), "->", round(after, 4), flush=True)
    P = np.array([i["points"] for i in inst])            # n x points x 2
    P = P - P.mean(axis=1, keepdims=True)                 # remove translation
    mean = P.mean(axis=0)
    sd = P.std(axis=0, ddof=1)
    lens = [len(s) for s in base["&"]["strokes"]]
    json.dump({"source": "Et sign refitted on each instance; installed fit " + fit["source"],
               "stroke_lengths": lens, "instances": inst,
               "mean_centred": mean.round(3).tolist(), "sd_per_point": sd.round(3).tolist(),
               "sd_median": round(float(np.median(np.hypot(sd[:, 0], sd[:, 1]))), 3)},
              open(out, "w"), indent=1)
    print("median point sd (nib widths):", round(float(np.median(np.hypot(sd[:, 0], sd[:, 1]))), 3))


if __name__ == "__main__":
    main(sys.argv[1])
