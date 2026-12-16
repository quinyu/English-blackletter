"""The scribe's variation in one sign: the Et (&) fitted to each instance on its own.

The installed fit gives one skeleton per letter, fitted on all its instances at once. Here
the Et alone is refitted on each instance (the other letters of its word held at the
installed shapes, the word re-placed first), so each instance gets its own skeleton. The
spread between them is the hand's variation plus the fit's own noise. Translation is
removed (it belongs to placement). Train and test words alike: this measures shape spread,
it scores nothing.

Fit noise: each instance is refitted REPEATS more times from the installed shape with its
points perturbed (sd PERTURB nib widths); the spread of those repeats around their own mean,
pooled over instances, is the noise covariance. The scribe's covariance is the measured one
minus the noise one (negative directions clipped to 0), and that is what a renderer should
sample from (examples/kells_et.py).

    python calibration/kells/et_instances.py OUT.json [FIT.json]

FIT defaults to the installed hand, data/hands/kells_8v_majuscule.json.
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
KEY = "&"
REPEATS, PERTURB = 2, 0.15


def refit(base, w, start=None):
    m = F.Model({k: dict(v) for k, v in base.items()})
    if start is not None:
        m.g[KEY] = dict(m.g[KEY], strokes=start)
    w.init_x(m.g); w.dy = 0.0
    m.fit_placement(w)
    before = m.score(w)
    m.fit_glyph(KEY, [w], iters=300, step=0.2)
    after = m.fit_placement(w, passes=2)
    pts = np.array([p for st in m.g[KEY]["strokes"] for p in st], float)
    return pts, before, after


def centred(P):
    return P - P.mean(axis=-2, keepdims=True)


def main(out, fit_path=FIT):
    fit = json.load(open(fit_path))
    base = K.glyphs_of(fit)
    lens = [len(s) for s in base[KEY]["strokes"]]
    words = [w for w in K.load_words(list(K.PAGES), "train") + K.load_words(list(K.PAGES), "test")
             if KEY in w.keys]
    rng = np.random.default_rng(0)
    inst, noise = [], []
    for w in words:
        pts, before, after = refit(base, w)
        reps = [pts]
        for _ in range(REPEATS):
            flat = np.array([p for st in base[KEY]["strokes"] for p in st], float)
            flat = flat + rng.normal(0, PERTURB, flat.shape)
            start, k = [], 0
            for n in lens:
                start.append([tuple(p) for p in flat[k:k + n]]); k += n
            reps.append(refit(base, w, start)[0])
        R = centred(np.array(reps))
        noise.append(R - R.mean(axis=0))
        inst.append({"word": K.key(w), "iou_mean_shape": round(float(before), 4),
                     "iou_own_shape": round(float(after), 4), "points": pts.round(3).tolist()})
        print(K.key(w), round(before, 4), "->", round(after, 4), flush=True)
    P = centred(np.array([i["points"] for i in inst]))
    X = (P - P.mean(axis=0)).reshape(len(P), -1)
    cov_m = X.T @ X / (len(P) - 1)
    N = np.concatenate(noise).reshape(-1, X.shape[1])
    dof = len(words) * REPEATS                      # each instance's repeats lose one dof
    cov_n = N.T @ N / dof
    ev, evec = np.linalg.eigh(cov_m - cov_n)
    ev = np.clip(ev, 0, None)
    sd_m = np.sqrt(np.diag(cov_m)).reshape(-1, 2)
    sd_n = np.sqrt(np.diag(cov_n)).reshape(-1, 2)
    res = {"source": "Et sign refitted on each instance; installed fit " + fit["source"],
           "stroke_lengths": lens, "instances": inst,
           "mean_centred": P.mean(axis=0).round(4).tolist(),
           "sd_median_measured": round(float(np.median(np.hypot(*sd_m.T))), 3),
           "sd_median_fit_noise": round(float(np.median(np.hypot(*sd_n.T))), 3),
           "scribe_cov_eigenvalues": ev.round(6).tolist(),
           "scribe_cov_eigenvectors": evec.round(5).tolist(),
           "noise": f"{REPEATS} refits per instance from the installed shape perturbed by "
                    f"N(0, {PERTURB}) nib widths per coordinate"}
    res["sd_median_scribe"] = round(float(np.median(np.hypot(
        *np.sqrt(np.clip(np.diag(evec @ np.diag(ev) @ evec.T), 0, None)).reshape(-1, 2).T))), 3)
    json.dump(res, open(out, "w"), indent=1)
    print({k: res[k] for k in ("sd_median_measured", "sd_median_fit_noise", "sd_median_scribe")})


if __name__ == "__main__":
    main(*sys.argv[1:3])
