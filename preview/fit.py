"""Fit the forged letters to the photograph: rasterize our outline in the photograph's pixels
(each letter's column on the scribe's measured stem) and score the overlap in a window."""
import math, os, sys
import numpy as np
from dataclasses import replace
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repository
import letters, pen
import musica as M

S = 1.5
EX = letters.Hand(x_height=102 / 30, counter=0.89, bearing=0.445, ascender=1.23)
BASE = 163.0
INK = np.asarray(Image.open("user_img_2.png").convert("L")).astype(float) < 145


def raster(loops, ox, oy, size=(567, 175), k=2):
    """Even-odd fill of the loops at S px per unit, unit (0,0) at pixel (ox, oy); supersampled k."""
    W, H = size
    acc = np.zeros((H * k, W * k), bool)
    for loop in loops:
        pts = []
        for e in loop:
            n = 2 if isinstance(e, pen.Line) else max(3, int(abs(getattr(e, "sweep", 1.0)) * 12) + 2)
            pts += [e.at(i / (n - 1)) for i in range(n - 1)]
        m = Image.new("1", (W * k, H * k), 0)
        ImageDraw.Draw(m).polygon([((x * S + ox) * k, (y * S + oy) * k) for x, y in pts], fill=1)
        acc ^= np.asarray(m, bool)
    return acc.reshape(H, k, W, k).mean(axis=(1, 3)) >= 0.5


def place(letter_list, cols_px, hand=EX):
    """The strokes of letters set so that each one's column 0 stands on the given pixel x."""
    strokes = []
    for letter, cx in zip(letter_list, cols_px):
        f = letters.Frame(hand, 0.0, 0.0)
        f = letters.Frame(hand, cx / S - f.x(0), 0.0)
        strokes += letter.strokes(f)
    return strokes


def score(letter_list, cols_px, window, hand=EX):
    try:
        loops = pen.outline(place(letter_list, cols_px, hand), hand.nib())
    except Exception:
        return 1.0, None
    mine = raster(loops, 0.0, BASE)
    x0, x1, y0, y1 = window
    a, b = INK[y0:y1, x0:x1], mine[y0:y1, x0:x1]
    return 1.0 - (a & b).sum() / (a | b).sum(), mine


def picture(name, mine, window, zoom=5):
    x0, x1, y0, y1 = window
    rgb = np.full(INK.shape + (3,), 255, np.uint8)
    rgb[INK & ~mine] = (230, 120, 60)
    rgb[mine & ~INK] = (60, 110, 230)
    rgb[INK & mine] = (40, 40, 40)
    im = Image.fromarray(rgb[y0:y1, x0:x1])
    im.resize((im.width * zoom, im.height * zoom), Image.NEAREST).save(name)


def nelder_mead(f, x0, step, iters=200, tol=1e-5):
    n = len(x0)
    pts = [np.array(x0, float)] + [np.array(x0, float) + np.eye(n)[i] * step[i] for i in range(n)]
    vals = [f(p) for p in pts]
    for it in range(iters):
        order = np.argsort(vals)
        pts, vals = [pts[i] for i in order], [vals[i] for i in order]
        if vals[-1] - vals[0] < tol:
            break
        c = np.mean(pts[:-1], axis=0)
        r = c + (c - pts[-1]); fr = f(r)
        if fr < vals[0]:
            e = c + 2 * (c - pts[-1]); fe = f(e)
            pts[-1], vals[-1] = (e, fe) if fe < fr else (r, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = r, fr
        else:
            k = c + 0.5 * (pts[-1] - c); fk = f(k)
            if fk < vals[-1]:
                pts[-1], vals[-1] = k, fk
            else:
                pts = [pts[0] + 0.5 * (p - pts[0]) for p in pts]
                vals = [vals[0]] + [f(p) for p in pts[1:]]
    i = int(np.argmin(vals))
    return pts[i], vals[i]
