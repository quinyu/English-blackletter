"""Fit the Kells main-hand skeletons on several text pages at once.

Same model and honesty rules as fit_8v.py (whose Word/Model this reuses): nib fixed at
the instrument's measurement, skeletons fitted on TRAIN words, TEST words only placed.
Pages are in PAGES; their word boxes are in data/kells/f0*_words.json (fit_8v.words): each
page's train words are its upper lines and its test words its lower lines, so the test words
are never seen by the shape fit.

    python calibration/kells/fit_kells.py OUT.json [--rounds 3] [--start FIT.json]
           [--eval-only FIT.json]

--eval-only scores a saved fit on every page's TEST words (placements only, and composed
from measured advances) without refitting: used to ask whether a fit on one page
transfers to another.
"""
from __future__ import annotations
import argparse
import json
import pathlib
import sys
import time

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from calibration.kells import fit_8v as F   # noqa: E402
from calibration.kells import eval_8v as E  # noqa: E402

FULL = pathlib.Path("/home/user/kells/full")   # archive.org leaves, not in the repo

# page: (leaf image, line centres, train words, test words, nib width px from broadnib)
PAGES = {
    "8v": ("p0017.jpg", "data/kells/f008v_lines.json", F.TRAIN, F.TEST, 9.12),
    "9r": ("p0018.jpg", "data/kells/f009r_lines.json", F.words("f009r", "train"), F.words("f009r", "test"), 9.24),
    "9v": ("p0019.jpg", "data/kells/f009v_lines.json", F.words("f009v", "train"), F.words("f009v", "test"), 10.60),
    "10r": ("p0020.jpg", "data/kells/f010r_lines.json", F.words("f010r", "train"), F.words("f010r", "test"), 9.33),
    "10v": ("p0021.jpg", "data/kells/f010v_lines.json", F.words("f010v", "train"), F.words("f010v", "test"), 10.69),
    "11r": ("p0022.jpg", "data/kells/f011r_lines.json", F.words("f011r", "train"), F.words("f011r", "test"), 10.74),
}
# Hairline floor px per page, from the same broadnib pooled measurement as the nib width
# (data/kells/f0*_nib.json): 0.195, 0.195, 0.134, 0.212 and 0.168 of the nib width.
FLOOR_PX = {"8v": 1.777, "9r": 1.806, "9v": 1.422, "10r": 1.976, "10v": 1.793, "11r": 1.699}


def load_words(pages, which):
    out = []
    for name in pages:
        img, lines, train, test, nib_px = PAGES[name]
        page = np.asarray(Image.open(FULL / img).convert("RGB"))
        ln = json.load(open(ROOT / lines))
        for w in (train if which == "train" else test):
            wd = F.Word(page, ln, *w)
            wd.page = name
            wd.nib_px = nib_px
            wd.floor_px = FLOOR_PX[name]
            out.append(wd)
    return out


def key(w):
    return f"{w.page}:{w.line}:{w.keys}"


def glyphs_of(fit):
    return F.glyphs_from_fit(fit)


def advances(placements, glyphs):
    from collections import defaultdict
    gaps = defaultdict(list)
    for k, pl in placements.items():
        keys = k.split(":")[-1]
        for i in range(len(keys) - 1):
            gaps[keys[i]].append(pl["xs"][i + 1] - pl["xs"][i])
    return ({g: float(np.median(gaps[g])) if gaps[g] else glyphs[g]["advance"] for g in glyphs},
            {g: len(gaps[g]) for g in glyphs})


def score_test(m, test, adv):
    placed, composed = {}, {}
    for w in test:
        if any(k not in m.g for k in w.keys):
            continue
        w.init_x(m.g); w.dy = 0.0
        placed[key(w)] = round(m.fit_placement(w), 4)
        composed[key(w)] = round(E.composed_iou(m, w, adv), 4)
    return placed, composed


def summary(d):
    by = {}
    for k, v in d.items():
        by.setdefault(k.split(":")[0], []).append(v)
    return {p: round(float(np.mean(v)), 4) for p, v in by.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--pages", default=",".join(PAGES))   # every page in PAGES
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--eval-only")
    ap.add_argument("--no-floor", action="store_true",
                    help="draw the pen without its hairline floor (the fits before fit14)")
    ap.add_argument("--pen", choices=["segment", "ellipse"], default=None,
                    help="the pen footprint (fit_8v.PEN; new fits default to ellipse); with "
                         "--eval-only, the fit file's own nib.pen_model unless given")
    ap.add_argument("--angles", default="6,11,16,21,26",
                    help="pen angles (deg) at which the fitted shapes are scored on the test words, "
                         "after the fit; empty for none")
    a = ap.parse_args()
    F.FLOOR = not a.no_floor
    F.PEN = a.pen or "ellipse"
    pages = a.pages.split(",")
    test = load_words(pages, "test")
    t0 = time.time()
    if a.eval_only:
        fit = json.load(open(a.eval_only))
        g = glyphs_of(fit)                  # sets F.PEN to the fit's own pen
        F.PEN = a.pen or F.PEN
        adv = {k: v.get("measured_advance", v["advance"]) for k, v in fit["glyphs"].items()}
        skipped = [key(w) for w in test if not all(k in g for k in w.keys)]
        test = [w for w in test if all(k in g for k in w.keys)]
        if skipped:
            print("skipped (letter forms the fit does not have):", skipped)
        m = F.Model(g)
        placed, composed = score_test(m, test, adv)
        res = {"fit": a.eval_only, "pen_model": F.PEN, "placed": placed, "composed": composed,
               "placed_mean": summary(placed), "composed_mean": summary(composed)}
        print(json.dumps({k: res[k] for k in ("placed_mean", "composed_mean")}))
        json.dump(res, open(a.out, "w"), indent=1)
        return
    train = load_words(pages, "train")
    base = F.Model(F.to_glyphs(F.INIT))
    for w in train:
        w.init_x(base.g); w.dy = 0.0
        base.fit_placement(w)
    adv0, _ = advances({key(w): {"xs": w.xs} for w in train}, base.g)
    b_placed, b_comp = score_test(base, test, adv0)
    print("unfitted test placed", summary(b_placed), "composed", summary(b_comp), f"{time.time()-t0:.0f}s", flush=True)
    m = F.Model(F.to_glyphs(F.INIT))
    for w in train:
        w.init_x(m.g); w.dy = 0.0
        m.fit_placement(w)
    keys = sorted({k for w in train for k in w.keys})
    for r in range(a.rounds):
        for k in keys:
            m.fit_glyph(k, train, iters=250, step=0.3 * 0.6 ** r)
        tr = [m.fit_placement(w, passes=2) for w in train]
        print(f"round {r}: train IoU {np.mean(tr):.4f} {time.time()-t0:.0f}s", flush=True)
    tr_scores = {key(w): round(m.score(w), 4) for w in train}
    pl_train = {key(w): {"x0": w.x0, "xs": [round(x, 2) for x in w.xs], "dy": round(w.dy, 2)} for w in train}
    adv, n_adv = advances(pl_train, m.g)
    placed, composed = score_test(m, test, adv)
    print("fitted test placed", summary(placed), "composed", summary(composed), flush=True)
    angle_check = {}
    n_inst = {k: sum(w.keys.count(k) for w in train) for k in m.g}
    out = {
        "source": "Book of Kells main hand, fols " + ", ".join(pages) + " (archive.org leaves)",
        "units": "nib widths; y down; body y=0..%s" % F.BODY,
        "nib": {"angle_deg": F.ANGLE, "width_px": F.W_PX,
                "source": "broadnib pooled: 8v 16.0 deg / 9.12 px, 9r 16.5 / 9.24, 9v 13.5 / 10.60 "
                          "(9v line mean 15.3), 10r 15.5 / 9.33, 10v 14.5 / 10.69, 11r 15.0 / 10.74; width_px is the unit of letter size, each page "
                          "is fitted with its own nib width",
                "pen_model": F.PEN,
                "nib_px_by_page": {p: PAGES[p][4] for p in pages},
                "floor_px_by_page": {p: FLOOR_PX[p] for p in pages} if F.FLOOR else None,
                "floor_nibs": round(float(np.median([FLOOR_PX[p] / PAGES[p][4] for p in pages])), 3)
                if F.FLOOR else 0.0},
        "body_nibs": F.BODY,
        "glyphs": {k: {**F.glyph_record(v), "measured_advance": round(adv[k], 3),
                       "advance_instances": n_adv[k], "train_instances": n_inst[k]}
                   for k, v in m.g.items()},
        "checks": {
            "pages": pages,
            "train_words": {p: PAGES[p][2] for p in pages}, "test_words": {p: PAGES[p][3] for p in pages},
            "iou_train": tr_scores,
            "iou_test_unfitted_placed": b_placed, "iou_test_unfitted_composed": b_comp,
            "iou_test_placed": placed, "iou_test_composed": composed,
            "means": {"unfitted_placed": summary(b_placed), "unfitted_composed": summary(b_comp),
                      "placed": summary(placed), "composed": summary(composed)},
            "composed_mean_by_angle": angle_check,
            "placements_train": pl_train,
        },
    }
    # Written now, so the fit survives an interrupted angle check, and again after each angle.
    json.dump(out, open(a.out, "w"), indent=1)
    for ang in [float(x) for x in a.angles.split(",") if x.strip()]:
        F.ANGLE = ang
        mm = F.Model(m.g)
        angle_check[str(ang)] = summary({key(w): E.composed_iou(mm, w, adv) for w in test
                                         if all(k in mm.g for k in w.keys)})
        print("angle", ang, angle_check[str(ang)], flush=True)
        json.dump(out, open(a.out, "w"), indent=1)
    F.ANGLE = 16.0


if __name__ == "__main__":
    main()
