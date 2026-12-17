import json
import fit as F
from hook_fit import one, CASES
import numpy as np
def clamp(p):
    return [p[0], min(80.0, max(40.0, p[1])), min(0.8, max(0.0, p[2]))] + list(p[3:])
def loss(p):
    q = clamp(p)
    return sum(one(img, cx, win, q[3 + i], q)[0] for i, (img, cx, win) in enumerate(CASES)) / 3
x0 = [1.45, 60.0, 0.35, 151.2, 354.2, 534.7]
q = clamp(x0)
print("start", [round(1 - one(img, cx, win, q[3 + i], q)[0], 3) for i, (img, cx, win) in enumerate(CASES)], flush=True)
best, val = F.nelder_mead(loss, x0, [0.1, 6.0, 0.1, 1.0, 1.0, 1.0], iters=300)
q = clamp(best)
print("short hook", [round(1 - one(img, cx, win, q[3 + i], q)[0], 3) for i, (img, cx, win) in enumerate(CASES)],
      [round(float(v), 3) for v in q], flush=True)
json.dump([float(v) for v in q], open("hook_fit2.json", "w"))
# against no hook at all, the bar's length refitted
nh = lambda p: sum(one(img, cx, win, p[1 + i], [p[0], 0.0, 0.0])[0] for i, (img, cx, win) in enumerate(CASES)) / 3
b2, v2 = F.nelder_mead(nh, [1.6, 151.2, 354.2, 534.7], [0.1, 1.0, 1.0, 1.0], iters=200)
print("no hook", [round(1 - one(img, cx, win, b2[1 + i], [b2[0], 0, 0])[0], 3) for i, (img, cx, win) in enumerate(CASES)],
      [round(float(v), 3) for v in b2], flush=True)
for i, (img, cx, win) in enumerate(CASES):
    s, mine = one(img, cx, win, q[3 + i], q)
    ink = __import__("hook_fit").INKS[img]
    rgb = np.full(ink.shape + (3,), 255, np.uint8)
    rgb[ink & ~mine] = (230, 120, 60); rgb[mine & ~ink] = (60, 110, 230); rgb[ink & mine] = (40, 40, 40)
    x0_, x1_, y0_, y1_ = win
    from PIL import Image
    Image.fromarray(rgb[y0_:y1_, x0_:x1_]).resize(((x1_ - x0_) * 5, (y1_ - y0_) * 5), Image.NEAREST).save(f"hook_fit2_{i}.png")
