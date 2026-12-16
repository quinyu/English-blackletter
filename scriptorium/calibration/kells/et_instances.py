"""The scribe's variation in one sign: the Et (&) fitted to each instance on its own.

The installed fit gives one skeleton per letter, fitted on all its instances at once. Here
the Et alone is refitted on each instance (the other letters of its word held at the
installed shapes, the word re-placed first), so each instance gets its own skeleton.
Translation is removed (it belongs to placement). Train and test words alike: this
measures shape spread, it scores nothing.

The instrument, and why it is built this way. A single Nelder-Mead refit at the hand fit's
resolution (SCALE 0.5: one fit pixel = 0.22 nib widths) stops in a local optimum: started
from the installed shape perturbed by 0.15 nib widths, it ends 0.17-0.33 nib widths away
from the unperturbed refit, with IoU sometimes better and sometimes worse, and 900
iterations end where 300 do. That spread is as large as the spread between instances, so
a single refit cannot tell the scribe's variation from the fit's. Here therefore:

* the fit runs at page resolution (SCALE 1.0: one pixel = 0.11 nib widths);
* each measurement is the best (highest IoU) of STARTS refits, the first from the installed
  shape, the rest from it perturbed by N(0, PERTURB) nib widths per coordinate;
* each instance is measured twice, from independent perturbations (test-retest). With A
  and B the two measurements, d = A - B estimates the measurement error: var(d) = 2 s^2.
  The instance shape is M = (A + B) / 2, whose error variance is s^2 / 2 = var(d) / 4.
* the scribe's covariance is cov(M) - mean(d d^T) / 4, negative directions clipped to 0;
  that is what a renderer samples from (examples/kells_et.py).

Both measurements start near the installed shape, so a direction the ink does not pin down
stays near it in both: the scribe's spread there is under-, not over-stated.

    python calibration/kells/et_instances.py OUT.json [FIT.json] [--procs N]

FIT defaults to the installed hand, data/hands/kells_8v_majuscule.json.
"""
from __future__ import annotations
import argparse
import json
import pathlib
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from calibration.kells import fit_kells as K   # noqa: E402
from calibration.kells import fit_8v as F      # noqa: E402

FIT = ROOT / "data" / "hands" / "kells_8v_majuscule.json"
KEY = "&"
SCALE = 1.0          # fit resolution for this measurement (the hand fit uses 0.5)
STARTS = 3           # refits per measurement; the best by IoU is kept
MEASURES = 2         # independent measurements per instance (test-retest)
PERTURB = 0.15       # nib widths, sd per coordinate of the perturbed starts
ITERS = 300

_base, _words, _lens = None, None, None    # set in the parent before the pool forks


def flat(strokes):
    return np.array([p for st in strokes for p in st], float)


def unflat(P, lens):
    out, k = [], 0
    for n in lens:
        out.append([tuple(p) for p in P[k:k + n]]); k += n
    return out


def refit(w, start):
    m = F.Model({k: dict(v) for k, v in _base.items()})
    m.g[KEY] = dict(m.g[KEY], strokes=start)
    w.init_x(m.g); w.dy = 0.0
    m.fit_placement(w)
    before = m.score(w)
    m.fit_glyph(KEY, [w], iters=ITERS, step=0.2)
    after = m.fit_placement(w, passes=2)
    return flat(m.g[KEY]["strokes"]), before, after


def measure(job):
    """Best of STARTS refits of instance i, measurement r (seeded by i and r)."""
    i, r = job
    w = _words[i]
    rng = np.random.default_rng(1000 * i + r)
    P0 = flat(_base[KEY]["strokes"])
    best = None
    for s in range(STARTS):
        start = P0 if (s == 0 and r == 0) else P0 + rng.normal(0, PERTURB, P0.shape)
        pts, before, after = refit(w, unflat(start, _lens))
        if best is None or after > best[2]:
            best = (pts, before, after)
    return i, r, best


def centred(P):
    return P - P.mean(axis=-2, keepdims=True)


def main():
    global _base, _words, _lens
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("fit", nargs="?", default=str(FIT))
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    t0 = time.time()
    F.SCALE = SCALE
    fit = json.load(open(a.fit))
    _base = K.glyphs_of(fit)
    _lens = [len(s) for s in _base[KEY]["strokes"]]
    _words = [w for w in K.load_words(list(K.PAGES), "train") + K.load_words(list(K.PAGES), "test")
              if KEY in w.keys]
    jobs = [(i, r) for i in range(len(_words)) for r in range(MEASURES)]
    res = {}
    with Pool(a.procs) as pool:
        for i, r, best in pool.imap_unordered(measure, jobs):
            res[i, r] = best
            print(K.key(_words[i]), r, round(best[1], 4), "->", round(best[2], 4),
                  f"{time.time() - t0:.0f}s", flush=True)
    A = centred(np.array([res[i, 0][0] for i in range(len(_words))]))
    B = centred(np.array([res[i, 1][0] for i in range(len(_words))]))
    M = (A + B) / 2
    D = (A - B).reshape(len(_words), -1)
    X = (M - M.mean(axis=0)).reshape(len(_words), -1)
    cov_m = X.T @ X / (len(_words) - 1)
    cov_e = D.T @ D / len(_words) / 4              # error covariance of M
    ev, evec = np.linalg.eigh(cov_m - cov_e)
    ev = np.clip(ev, 0, None)

    def sd_med(C):
        return round(float(np.median(np.hypot(*np.sqrt(np.clip(np.diag(C), 0, None)).reshape(-1, 2).T))), 3)

    inst = [{"word": K.key(w),
             "iou_mean_shape": round(float(res[i, 0][1]), 4),
             "iou_own_shape": [round(float(res[i, r][2]), 4) for r in range(MEASURES)],
             "retest_point_dist_median": round(float(np.median(np.hypot(*(A[i] - B[i]).T))), 3),
             "points": M[i].round(3).tolist()} for i, w in enumerate(_words)]
    out = {"source": "Et sign refitted on each instance; installed fit " + fit["source"],
           "method": f"fit at SCALE {SCALE}; each measurement the best of {STARTS} refits "
                     f"({ITERS} Nelder-Mead iterations; starts perturbed by N(0, {PERTURB}) nib "
                     f"widths); {MEASURES} independent measurements per instance, the shape is "
                     "their mean, the error covariance is mean(d d^T)/4 with d their difference",
           "stroke_lengths": _lens, "instances": inst,
           "mean_centred": M.mean(axis=0).round(4).tolist(),
           "sd_median_measured": sd_med(cov_m),
           "sd_median_fit_noise": sd_med(cov_e),
           "sd_median_scribe": sd_med(evec @ np.diag(ev) @ evec.T),
           "scribe_cov_eigenvalues": ev.round(6).tolist(),
           "scribe_cov_eigenvectors": evec.round(5).tolist()}
    json.dump(out, open(a.out, "w"), indent=1)
    print({k: out[k] for k in ("sd_median_measured", "sd_median_fit_noise", "sd_median_scribe")},
          f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
