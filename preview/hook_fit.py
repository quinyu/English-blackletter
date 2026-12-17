"""One hook for the three word-final t's: "et" (second segment), "et" and "Et" (third)."""
import json
import numpy as np
from PIL import Image
import fit as F, letters, pen
from letters import Letter, Stem
from tbar import TBar
hand = letters.Hand()
INKS = {k: np.asarray(Image.open(f).convert("L")).astype(float) < 140
        for k, f in (("s3", "user_img_3.png"), ("s4", "user_img_4.png"))}
CASES = [("s3", 117.5, (104, 200, 20, 175)), ("s4", 411.0, (398, 480, 225, 385)), ("s4", 1038.5, (1025, 1110, 410, 565))]

def one(img, cx, win, base, p):
    t = Letter([Stem(0), TBar(dy=0.25, end=p[0], hook_angle=p[1], hook=p[2])])
    f = letters.Frame(hand, 0.0, 0.0)
    f = letters.Frame(hand, cx / F.S - f.x(0), base / F.S)
    ink = INKS[img]
    try:
        mine = F.raster(pen.outline(t.strokes(f), hand.nib()), 0.0, 0.0, size=(ink.shape[1], ink.shape[0]))
    except Exception:
        return 1.0, None
    x0, x1, y0, y1 = win
    a, b = ink[y0:y1, x0:x1], mine[y0:y1, x0:x1]
    return 1.0 - (a & b).sum() / (a | b).sum(), mine

def loss(p):
    return sum(one(img, cx, win, p[3 + i], p)[0] for i, (img, cx, win) in enumerate(CASES)) / 3

x0 = [1.63, 61.0, 1.06, 150.75, 345.0, 528.0]
print("before", [round(1 - one(img, cx, win, x0[3 + i], x0)[0], 3) for i, (img, cx, win) in enumerate(CASES)], flush=True)
best, val = F.nelder_mead(loss, x0, [0.15, 8.0, 0.15, 2.0, 2.0, 2.0], iters=300)
print("after ", [round(1 - one(img, cx, win, best[3 + i], best)[0], 3) for i, (img, cx, win) in enumerate(CASES)],
      [round(float(v), 3) for v in best], flush=True)
json.dump([float(v) for v in best], open("hook_fit.json", "w"))
# each one alone, from the joint fit, to see how much the scribe varies
for i, (img, cx, win) in enumerate(CASES):
    q0 = list(best[:3]) + [best[3 + i]]
    l1 = lambda q: one(img, cx, win, q[3], q)[0]
    b1, v1 = F.nelder_mead(l1, q0, [0.15, 8.0, 0.15, 2.0], iters=200)
    s, mine = one(img, cx, win, b1[3], b1)
    print(" alone", img, cx, round(1 - v1, 3), [round(float(v), 3) for v in b1], flush=True)
    s, mine = one(img, cx, win, best[3 + i], best)
    rgb = np.full(INKS[img].shape + (3,), 255, np.uint8)
    rgb[INKS[img] & ~mine] = (230, 120, 60); rgb[mine & ~INKS[img]] = (60, 110, 230); rgb[INKS[img] & mine] = (40, 40, 40)
    x0_, x1_, y0_, y1_ = win
    Image.fromarray(rgb[y0_:y1_, x0_:x1_]).resize(((x1_ - x0_) * 5, (y1_ - y0_) * 5), Image.NEAREST).save(f"hook_fit_{i}.png")
