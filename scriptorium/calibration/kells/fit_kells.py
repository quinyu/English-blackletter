"""Fit the Kells main-hand skeletons on several text pages at once.

Same model and honesty rules as fit_8v.py (whose Word/Model this reuses): nib fixed at
the instrument's measurement, skeletons fitted on TRAIN words, TEST words only placed.
Pages and their word lists are in PAGES; each page's TRAIN is its upper lines and its
TEST its lower lines, so the test words are never seen by the shape fit.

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

TRAIN_9R = [
    (1, 470, 768, "afalSiS"), (1, 1416, 1796, "iNRegNum"), (2, 849, 1330, "quiDicitmihi"),
    (3, 878, 1323, "aeDificata"), (4, 1814, 2122, "dixit"), (5, 488, 887, "eSceNDeNS"),
    (5, 1469, 1872, "lepRoSum"), (6, 562, 894, "pueRum"), (6, 925, 1390, "ceNtoRioNiS"),
    (6, 1930, 2137, "fecit"), (7, 575, 880, "SocRum"), (7, 1128, 1536, "afebRibuS"),
    (8, 698, 836, "Dam"), (8, 908, 1162, "dixit"), (8, 1175, 1564, "magiSteR"),
    (9, 462, 679, "dixit"), (9, 865, 1284, "SequeReme"), (9, 1883, 2124, "doRmi"),
    (10, 614, 969, "excitatuR"), (10, 999, 1471, "addiScipuliS"),
    (3, 1379, 1918, "SupeRp%Ram"),   # x1 trimmed: line filler joined to the m
    (7, 906, 1102, "p%Ri"),
]
TEST_9R = [
    (11, 834, 1370, "geRaSeNoRum"), (11, 1405, 1733, "legioNem"), (12, 679, 1178, "paRaliticum"),
    (12, 1206, 1401, "iuSit"), (12, 1598, 1959, "cumlecto"), (12, 1982, 2109, "Suo"),
    (14, 799, 975, "SaNi"), (14, 988, 1346, "meDicum"), (14, 1374, 1730, "SeDmale"),
    (14, 1817, 2104, "habeNteS"), (15, 954, 1108, "filii"), (15, 1138, 1403, "SpoNSi"),
    (15, 1429, 1807, "quamdiu"), (15, 1839, 2118, "cumilliS"), (16, 444, 596, "eSt"),
    (16, 612, 963, "SpoNSuS"), (17, 574, 827, "mulieR"), (17, 854, 1270, "apRofluuio"),
    (17, 1299, 1692, "SaNguiNiS"), (17, 1716, 2047, "cuRatuR"), (18, 439, 587, "peS"),
    (18, 618, 922, "amoRte"), (18, 982, 1428, "SuScitatuR"), (19, 567, 828, "caeciS"),
    (19, 855, 1123, "oculoS"), (19, 1142, 1390, "apeRuit"),
]
TRAIN_9V = [
    (1, 438, 841, "demoNium"), (1, 867, 1092, "eicit"), (1, 1843, 2180, "apo$oliS"),
    (2, 907, 1059, "dem"), (2, 1080, 1335, "multa"), (2, 1355, 1656, "opeRaRi"),
    (2, 1684, 1926, "autem"), (3, 454, 898, "pote$atem"), (3, 930, 1256, "cuRaNDi"),
    (3, 1771, 1958, "omNi"), (3, 1996, 2144, "Doc"), (4, 835, 1352, "apo$oloRum"),
    (4, 1380, 1597, "dicit"), (4, 1619, 2024, "quoSmiSit"), (5, 722, 934, "SiuoS"),
    (5, 948, 1527, "peRSequuNtuR"), (5, 1563, 1880, "iNuNam"), (6, 1891, 2036, "e$"),
    (7, 955, 1286, "patRem"), (7, 1307, 1805, "autmatRem"), (7, 1826, 2180, "SupeRme"),
    (8, 800, 1061, "digNuS"), (8, 1469, 1690, "iohaNNe"), (8, 1715, 2094, "adtuRbaS"),
    (9, 565, 820, "haNNiS"), (9, 1120, 1532, "decaRceRe"), (9, 1572, 1799, "miSit"),
    (10, 459, 812, "loquituR"), (10, 837, 962, "lex"), (10, 1735, 2180, "adiohaNNem"),
]
TEST_9V = [
    (11, 652, 1143, "iNpRopeRat"), (11, 1228, 1511, "choRoS"), (12, 457, 875, "ciuitatibuS"),
    (13, 459, 649, "caeli"), (13, 1796, 2160, "haecaSa"), (14, 462, 843, "pieNtibuS"),
    (14, 1220, 1314, "ea"), (14, 1365, 1747, "paRuuliS"), (15, 653, 989, "DiScipuli"),
    (15, 1014, 1272, "SpicaS"), (15, 1313, 1677, "uelluNt"), (15, 1697, 2059, "SabbatiS"),
    (16, 667, 981, "maNum"), (16, 1010, 1316, "aRiDam"), (16, 1341, 1665, "SaNauit"),
    (17, 467, 835, "ademoNio"), (17, 864, 1098, "caecum"), (17, 1555, 1927, "cuRauit"),
    (18, 683, 992, "ScRibae"), (18, 1514, 1811, "SigNum"), (18, 1835, 2137, "p%uNt"),
    (19, 1877, 2180, "DicuNt"),
]
TRAIN_10R = [
    (1, 674, 1148, "StaNtfoRiS"), (1, 1159, 1428, "SeDeNS"), (1, 1451, 1900, "iNNauicula"),
    (2, 399, 508, "biS"), (2, 537, 851, "paRabu"), (2, 861, 996, "laS"), (2, 1021, 1321, "expoNit"),
    (2, 1376, 2132, "&DeSemiNeSupeR"),
    (3, 468, 705, "%Ram"),                      # p-et-ram: e joined to t, not the Et sign
    (3, 737, 1117, "&SpiNaS"), (3, 1147, 1459, "&iNboN"), (3, 1469, 1752, "ateRRa"),
    (4, 1179, 1526, "degRaNo"), (4, 1549, 1844, "SiNapiS"), (4, 1866, 2081, "&feR"),
    (5, 722, 978, "meNto"), (5, 1512, 1862, "&DeRete"),
    (6, 920, 1304, "abScoNSo"), (6, 1336, 1755, "&DeboNa"), (6, 1770, 2119, "maRgaRe"),
    (7, 382, 633, "maRe"), (7, 1259, 1509, "capite"), (7, 1534, 1827, "iNDiSco"),
    (8, 468, 871, "equiNque"), (8, 894, 1240, "paNibuS"), (8, 1260, 1635, "&DuobuS"),
    (8, 1658, 1992, "piScibuS"), (8, 2012, 2107, "iN"),
    (9, 375, 912, "quiNquemilia"), (9, 923, 1308, "homiNum"),
    (10, 570, 1061, "SupeRmaRe"), (10, 1077, 1459, "ambulat"), (10, 1477, 1855, "&p%Rum"),
    (10, 1881, 2044, "meR"),
]
TEST_10R = [
    (11, 597, 870, "aNibuS"), (11, 902, 1273, "lauaNDiS"), (11, 1296, 1591, "&DehiS"),
    (11, 1615, 2062, "quaeDeoRe"),
    (12, 376, 632, "exeuNt"), (12, 1440, 1745, "omiNem"), (12, 1759, 1897, "NoN"), (12, 1907, 2124, "quae"),
    (13, 369, 763, "iNtRaNt"), (13, 1153, 1560, "fimbRiam"), (14, 1243, 1459, "multa"),
    (15, 837, 1033, "lieRiS"), (15, 1057, 1292, "quam"), (15, 1428, 1711, "emoNio"),
    (16, 825, 1169, "paNibuS"), (16, 1200, 1567, "&pauciS"), (16, 1589, 1976, "piScibuS"),
    (16, 1996, 2091, "iN"),
    (17, 373, 725, "quattuoR"), (17, 756, 911, "mili"), (17, 921, 1342, "auiRoRum"),
    (17, 1383, 1825, "&Saducaei"), (17, 1858, 2140, "p%uNt"),
    (18, 644, 945, "SigNum"), (18, 972, 1539, "&DefeRmeNto"), (18, 1566, 2108, "faRiSaeoRum"),
    (19, 982, 1191, "p%Ri"), (19, 1208, 1738, "SupeRp%Ram"),   # x1 trimmed: filler
]
# page: (leaf image, line centres, train words, test words, nib width px from broadnib)
PAGES = {
    "8v": ("p0017.jpg", "data/kells/f008v_lines.json", F.TRAIN, F.TEST, 9.12),
    "9r": ("p0018.jpg", "data/kells/f009r_lines.json", TRAIN_9R, TEST_9R, 9.24),
    "9v": ("p0019.jpg", "data/kells/f009v_lines.json", TRAIN_9V, TEST_9V, 10.60),
    "10r": ("p0020.jpg", "data/kells/f010r_lines.json", TRAIN_10R, TEST_10R, 9.33),
}
# Hairline floor px per page, from the same broadnib pooled measurement as the nib width
# (data/kells/f0*_nib.json): 0.195, 0.195, 0.134 and 0.212 of the nib width.
FLOOR_PX = {"8v": 1.777, "9r": 1.806, "9v": 1.422, "10r": 1.976}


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
    return {k: {"advance": v["advance"], "strokes": [list(map(tuple, s)) for s in v["strokes"]],
                "edge": v.get("edge", v.get("edge_strokes", [])), "weight": v.get("weight")}
            for k, v in fit["glyphs"].items()}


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
    ap.add_argument("--pages", default="8v,9r,9v,10r")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--eval-only")
    ap.add_argument("--no-floor", action="store_true",
                    help="draw the pen without its hairline floor (the fits before fit14)")
    a = ap.parse_args()
    F.FLOOR = not a.no_floor
    pages = a.pages.split(",")
    test = load_words(pages, "test")
    t0 = time.time()
    if a.eval_only:
        fit = json.load(open(a.eval_only))
        g = glyphs_of(fit)
        adv = {k: v.get("measured_advance", v["advance"]) for k, v in fit["glyphs"].items()}
        skipped = [key(w) for w in test if not all(k in g for k in w.keys)]
        test = [w for w in test if all(k in g for k in w.keys)]
        if skipped:
            print("skipped (letter forms the fit does not have):", skipped)
        m = F.Model(g)
        placed, composed = score_test(m, test, adv)
        res = {"fit": a.eval_only, "placed": placed, "composed": composed,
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
    for ang in [6.0, 11.0, 16.0, 21.0, 26.0]:
        F.ANGLE = ang
        mm = F.Model(m.g)
        angle_check[str(ang)] = summary({key(w): E.composed_iou(mm, w, adv) for w in test
                                         if all(k in mm.g for k in w.keys)})
        print("angle", ang, angle_check[str(ang)], flush=True)
    F.ANGLE = 16.0
    n_inst = {k: sum(w.keys.count(k) for w in train) for k in m.g}
    out = {
        "source": "Book of Kells main hand, fols " + ", ".join(pages) + " (archive.org leaves)",
        "units": "nib widths; y down; body y=0..%s" % F.BODY,
        "nib": {"angle_deg": F.ANGLE, "width_px": F.W_PX,
                "source": "broadnib pooled: 8v 16.0 deg / 9.12 px, 9r 16.5 / 9.24, 9v 13.5 / 10.60 "
                          "(9v line mean 15.3), 10r 15.5 / 9.33; width_px is the unit of letter size, each page "
                          "is fitted with its own nib width",
                "nib_px_by_page": {p: PAGES[p][4] for p in pages},
                "floor_px_by_page": {p: FLOOR_PX[p] for p in pages} if F.FLOOR else None,
                "floor_nibs": round(float(np.median([FLOOR_PX[p] / PAGES[p][4] for p in pages])), 3)
                if F.FLOOR else 0.0},
        "body_nibs": F.BODY,
        "glyphs": {k: {"advance": v["advance"], "measured_advance": round(adv[k], 3),
                       "advance_instances": n_adv[k], "train_instances": n_inst[k],
                       "edge_strokes": v.get("edge", []),
                       **({"weight": v["weight"]} if v.get("weight") else {}),
                       "strokes": [[[round(x, 3), round(y, 3)] for x, y in s] for s in v["strokes"]]}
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
    json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
