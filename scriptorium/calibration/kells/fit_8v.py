"""Fit stroke skeletons of the Kells 8v main hand to whole words.

The page is not cut into letters: in this hand neighbouring letters overlap and join at
the feet, so vertical cuts split letters. Instead each WORD crop is modelled as a row of
letter skeletons (one shared skeleton per letter form, placed per instance) written with
the nib measured on the page, and the union of the rendered marks is compared with the
word's ink (IoU).

Honesty rules:
* The nib (angle, width) is the instrument's measurement on this page, held fixed.
* Skeletons are fitted on the TRAIN words (lines 1-9). TEST words (lines 10-19) only
  get their placements fitted: the
  letter shapes are frozen. Test IoU against the same placement-only fit with the
  UNFITTED starting skeletons shows what the shape fit learned that carries over.
* The fit moves points only; the stroke structure of each letter is the starting claim
  in insular_init.py.

    python calibration/kells/fit_8v.py PAGE.jpg LINES.json OUT.json [--rounds 3]
"""
from __future__ import annotations
import argparse
import json
import pathlib
import sys
import time

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from calibration import broadnib                      # noqa: E402
from calibration.fit_textura import nelder_mead       # noqa: E402
from calibration.kells.insular_init import INIT, BODY, EDGE, WEIGHT  # noqa: E402
from scriptorium.glyphs.insular import edge_angle  # noqa: E402
from scriptorium.backends import nib                  # noqa: E402
from scriptorium.skeleton import Stroke, sample       # noqa: E402
from scriptorium.tools import RigidNib                # noqa: E402

ANGLE = 16.0      # pooled measurement, 8v lines (calibration/broadnib.py)
W_PX = 9.12       # pooled nib width, px
SCALE = 0.5       # fit resolution
UP, DOWN = 60, 60  # crop above body top / below baseline, px
MIN_LEN = 0.7      # a stroke keeps at least this share of its starting length
SHRINK_PENALTY = 5.0

def words(folio: str, which: str) -> list[tuple]:
    """Word boxes (line, x0, x1, glyph keys) of a page from data/kells/<folio>_words.json:
    which = "train" (the upper lines, fitted) or "test" (the lower lines, held out). The file
    says how the boxes were made and what the keys mean; trimmed boxes carry a note."""
    doc = json.load(open(ROOT / "data" / "kells" / f"{folio}_words.json"))
    return [(r["line"], r["x0"], r["x1"], r["keys"]) for r in doc[which]]


TRAIN = words("f008v", "train")
TEST = words("f008v", "test")


LOCAL_HALF, LOCAL_CAP = 300, 15   # px: window half-width around a word; largest local shift


def _band(page, c, a, b):
    d = broadnib.ink_mask(page[c - 90:c + 90, a:b])
    p = ndimage.uniform_filter1d(d.mean(1), 3)
    r = np.where(p > 0.5 * p.max())[0]
    return c - 90 + int(r.min()), c - 90 + int(r.max())


def body_rows(page, lines, line, x0=None, x1=None):
    """Body top and baseline rows of a line, from the ink of the whole written width.

    Given a word's x0, x1, the band is moved to where the line runs at that word: the same
    height, shifted by the local band's offset (ink within LOCAL_HALF px of the word's
    centre), at most LOCAL_CAP px. Lines drift: 10v line 3 runs about a nib width lower at
    its right end than at its left, which put appar& at the edge of the placer's vertical
    range. The fitted offsets followed the local shift closely on every page (r 0.86-0.98)."""
    c = lines[line - 1]
    top, base = _band(page, c, 560, 2120)
    if x0 is None:
        return top, base
    m = (x0 + x1) // 2
    t1, b1 = _band(page, c, max(400, m - LOCAL_HALF), min(2180, m + LOCAL_HALF))
    sh = int(np.clip(round((t1 + b1 - top - base) / 2), -LOCAL_CAP, LOCAL_CAP))
    return top + sh, base + sh


class Word:
    def __init__(self, page, lines, line, x0, x1, keys):
        top, base = body_rows(page, lines, line, x0, x1)
        self.y0 = top - UP
        band = broadnib.ink_mask(page[self.y0:base + DOWN, :])
        self.line, self.x0, self.x1, self.keys = line, x0, x1, keys
        self.top = top
        m = band[:, x0:x1]
        im = Image.fromarray(m.astype(np.uint8) * 255).resize(
            (round(m.shape[1] * SCALE), round(m.shape[0] * SCALE)), Image.BILINEAR)
        self.target = np.asarray(im) > 127
        self.shape = self.target.shape
        self.dy = 0.0
        self.xs = None

    def init_x(self, glyphs):
        adv = np.array([glyphs[k]["advance"] for k in self.keys])
        span = (self.x1 - self.x0) / (W_PX)          # in nib units
        scale = span / adv.sum()
        self.xs = list(np.concatenate([[0], np.cumsum(adv)[:-1]]) * scale)


def strokes_of(glyph, x, dy, word):
    """Glyph strokes in fit-raster px for an instance at unit x in a word.

    One unit is W_PX page pixels (the 8v nib): the letter SIZE is set by it on every
    page (the body is 41-42 px on 8v, 9r, 9v). The nib WIDTH can differ per page
    (Word.nib_px) and only changes the tool."""
    u = W_PX * SCALE
    oy = (word.top - word.y0) * SCALE + dy * u
    return [[(px * u + x * u, py * u + oy) for px, py in st] for st in glyph["strokes"]]


# edge_angle: the engine's own (scriptorium.glyphs.insular), so the fitter and the renderers
# turn an edge-on nib the same way.


# Hairline floor. The instrument's pen is w(h) = sqrt((W sin(h - a))^2 + f^2): even a stroke
# along the nib edge leaves f px (ink spread, imaging blur). The engine's nib draws that as
# a segment of length W - f swelled by a disc of diameter f (RigidNib flex): width
# (W - f)|sin(h - a)| + f, equal to the instrument's at both ends and within 0.1 W between.
# FLOOR False reproduces the earlier fits (a bare segment: hairlines 0 wide).
FLOOR = True

# The pen's footprint. "segment": a segment of W - f swelled by a disc of f (the fits up to
# fit22). "ellipse": an elliptical nib W x f, whose width sqrt((W sin)^2 + (f cos)^2) is the
# instrument's model to within 2%, where the swelled segment is 18-30% heavier 5-20 deg off
# the nib edge (horizontals, arch tops); the pen of the installed fit23 and of new fits.
# Recorded in the fit file as nib.pen_model; glyphs_from_fit sets it from the file.
PEN = "ellipse"


def pen(nib_px=None, floor_px=0.0, weight=None):
    """The rigid nib for one letter: page nib width and floor, scaled by a glyph's measured
    weight ({"width_nibs", "floor_nibs"} in page nib widths) when it has one."""
    W = nib_px or W_PX
    f = floor_px if FLOOR else 0.0
    if weight:
        W, f = W * weight["width_nibs"], W * weight["floor_nibs"] if FLOOR else 0.0
    if PEN == "ellipse":
        return RigidNib(W * SCALE, thickness=f * SCALE, ellipse_points=16)
    return RigidNib((W - f) * SCALE, flex=f * SCALE, disc_points=6)


def raster(strokes, shape, edges=(), nib_px=None, floor_px=0.0, weight=None):
    img = Image.new("L", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(img)
    tool = pen(nib_px, floor_px, weight)
    for k, pts in enumerate(strokes):
        a = edge_angle(pts) if k in edges else ANGLE
        st = Stroke(pts, angle=[(0, a), (1, a)], smooth=len(pts) > 2)
        for sh in nib.render(sample(st, a, 1.0), tool):
            d.polygon(sh["points"], fill=255)
    return np.asarray(img) > 127


def iou(a, b):
    return (a & b).sum() / max((a | b).sum(), 1)


class Model:
    def __init__(self, glyphs):
        self.g = glyphs

    def letter_mask(self, word, i, glyph=None):
        k = word.keys[i]
        g = glyph or self.g[k]
        return raster(strokes_of(g, word.xs[i], word.dy, word), word.shape, g.get("edge", ()),
                      getattr(word, "nib_px", None), getattr(word, "floor_px", 0.0), g.get("weight"))

    def masks(self, word):
        return [self.letter_mask(word, i) for i in range(len(word.keys))]

    def score(self, word, masks=None):
        ms = masks or self.masks(word)
        return iou(np.logical_or.reduce(ms), word.target)

    def fit_placement(self, word, passes=3):
        ms = self.masks(word)
        for p in range(passes):
            step = [0.8, 0.4, 0.2][min(p, 2)]
            # vertical offset of the whole word
            best = self.score(word, ms)
            for dy in np.arange(-1.2, 1.21, 0.3 if p == 0 else 0.1):
                old = word.dy; word.dy = old + (dy if p else dy - old)
                m2 = self.masks(word); s = self.score(word, m2)
                if s > best:
                    best, ms = s, m2
                else:
                    word.dy = old
            n = len(word.keys)
            for i in range(n):
                others = np.logical_or.reduce([m for j, m in enumerate(ms) if j != i]) if len(ms) > 1 else np.zeros(word.shape, bool)
                bx, bm = word.xs[i], ms[i]
                bs = iou(others | bm, word.target)
                # Writing order: a letter's origin stays between its neighbours'. Letters may
                # overlap (ligatures, the Et's bar), never change places. Without this, 9 of 132
                # training words in fit18 had letters swapped (9r dixit, 10r iN, 10v appar&).
                lo = word.xs[i - 1] if i > 0 else -np.inf
                hi = word.xs[i + 1] if i < n - 1 else np.inf
                for dx in np.arange(-4, 4.01, 1) * step:
                    if not lo <= bx + dx <= hi:
                        continue
                    word.xs[i] = bx + dx
                    m = self.letter_mask(word, i)
                    s = iou(others | m, word.target)
                    if s > bs:
                        bs, best_x, bm = s, word.xs[i], m
                    word.xs[i] = bx
                if bm is not ms[i]:
                    word.xs[i] = best_x
                ms[i] = bm
        return self.score(word, ms)

    def fit_glyph(self, key, words, iters=300, step=0.35):
        inst = [(w, i) for w in words for i, k in enumerate(w.keys) if k == key]
        if not inst:
            return None
        cache = {}
        for w in {id(w): w for w, _ in inst}.values():
            ms = self.masks(w)
            cache[id(w)] = ms
        g0 = self.g[key]
        flat0 = np.array([c for st in g0["strokes"] for p in st for c in p], float)
        lens = [len(st) for st in g0["strokes"]]

        def unflat(v):
            out, k = [], 0
            for n in lens:
                out.append([(v[k + 2 * j], v[k + 2 * j + 1]) for j in range(n)]); k += 2 * n
            return dict(g0, strokes=out)       # every other field (advance, edge, weight) kept

        def slen(st):
            return sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(st, st[1:]))

        len0 = [slen(st) for st in g0["strokes"]]

        def loss(v):
            g = unflat(v)
            # A stroke may not shrink away: the stroke structure is the model's claim, and a
            # stroke folded into its neighbours is a deleted stroke (seen on N and uncial d).
            tot = sum(SHRINK_PENALTY * max(0.0, MIN_LEN - slen(st) / l0)
                      for st, l0 in zip(g["strokes"], len0) if l0 > 0)
            for w in {id(w): w for w, _ in inst}.values():
                ms = list(cache[id(w)])
                for j, k in enumerate(w.keys):
                    if k == key:
                        ms[j] = self.letter_mask(w, j, g)
                tot += 1 - iou(np.logical_or.reduce(ms), w.target)
            return tot

        v, val = nelder_mead(loss, flat0, np.full(len(flat0), step), iters=iters)
        self.g[key] = unflat(v)
        return val


def glyphs_from_fit(fit):
    """A fit file's glyphs as the Model takes them: strokes as point tuples, edge strokes and
    the measured weight kept (older files name the edge strokes "edge_strokes").

    Also sets PEN to the pen the fit was made with (nib.pen_model; files without one were
    fitted with the segment), so every script that draws a fit's letters draws them with its
    own pen. A caller that wants another pen sets PEN after this."""
    global PEN
    PEN = fit.get("nib", {}).get("pen_model", "segment")
    return {k: {"advance": v["advance"], "strokes": [list(map(tuple, s)) for s in v["strokes"]],
                "edge": v.get("edge", v.get("edge_strokes", [])), "weight": v.get("weight")}
            for k, v in fit["glyphs"].items()}


def glyph_record(v):
    """One fitted glyph as written to a fit file (strokes rounded; edge and weight if any)."""
    return {"advance": v["advance"], "edge_strokes": v.get("edge", []),
            **({"weight": v["weight"]} if v.get("weight") else {}),
            "strokes": [[[round(x, 3), round(y, 3)] for x, y in s] for s in v["strokes"]]}


def to_glyphs(init):
    return {k: {"advance": a, "strokes": [list(map(tuple, s)) for s in st], "edge": EDGE.get(k, []),
                "weight": WEIGHT.get(k)}
            for k, (a, st) in init.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page"); ap.add_argument("lines"); ap.add_argument("out")
    ap.add_argument("--rounds", type=int, default=3)
    a = ap.parse_args()
    page = np.asarray(Image.open(a.page).convert("RGB"))
    lines = json.load(open(a.lines))
    train = [Word(page, lines, *w) for w in TRAIN]
    test = [Word(page, lines, *w) for w in TEST]
    t0 = time.time()

    # baseline: unfitted skeletons, placements fitted
    base = Model(to_glyphs(INIT))
    base_test = {}
    for w in test:
        w.init_x(base.g); w.dy = 0.0
        base_test[f"{w.line}:{w.keys}"] = base.fit_placement(w)
    base_train = {}
    for w in train:
        w.init_x(base.g); w.dy = 0.0
        base_train[f"{w.line}:{w.keys}"] = base.fit_placement(w)
    print("baseline train", np.mean(list(base_train.values())), "test", np.mean(list(base_test.values())), f"{time.time()-t0:.0f}s", flush=True)

    m = Model(to_glyphs(INIT))
    for w in train:
        w.init_x(m.g); w.dy = 0.0
        m.fit_placement(w)
    keys = sorted({k for w in train for k in w.keys})
    for r in range(a.rounds):
        for k in keys:
            m.fit_glyph(k, train, iters=250, step=0.3 * 0.6 ** r)
        tr = [m.fit_placement(w, passes=2) for w in train]
        print(f"round {r}: train IoU {np.mean(tr):.4f}  {time.time()-t0:.0f}s", flush=True)
    fit_train = {f"{w.line}:{w.keys}": m.score(w) for w in train}
    fit_test = {}
    for w in test:
        w.init_x(m.g); w.dy = 0.0
        fit_test[f"{w.line}:{w.keys}"] = m.fit_placement(w)
    print("fitted train", np.mean(list(fit_train.values())), "test", np.mean(list(fit_test.values())))
    out = {
        "source": "Kells fol. 8v (leaf 0017), main hand, lines 1-19",
        "units": "nib widths; y down; body y=0..%s" % BODY,
        "nib": {"angle_deg": ANGLE, "width_px": W_PX, "source": "broadnib pooled over 8v lines"},
        "body_nibs": BODY,
        "glyphs": {k: glyph_record(v) for k, v in m.g.items()},
        "fit": {"train_words": [list(w) for w in TRAIN], "test_words": [list(w) for w in TEST],
                "iou_train_unfitted": base_train, "iou_test_unfitted": base_test,
                "iou_train": fit_train, "iou_test": fit_test,
                "placements_test": {f"{w.line}:{w.keys}": {"x0": w.x0, "xs": [round(x, 2) for x in w.xs], "dy": round(w.dy, 2)} for w in test},
                "placements_train": {f"{w.line}:{w.keys}": {"x0": w.x0, "xs": [round(x, 2) for x in w.xs], "dy": round(w.dy, 2)} for w in train}},
    }
    json.dump(out, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
