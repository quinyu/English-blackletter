import json, sys
import numpy as np
import fit as F, fit3 as G, letters
from tbar import t_letter
hand = letters.Hand()
A = letters.ALPHABET
key = sys.argv[1]
if key == "et":
    win = (104, 200, 20, 175)
    def build(p):
        return G.place([t_letter(dy=p[1], end=p[2], hook_angle=p[3], hook=p[4])], [117.5], p[0], hand)
    x0, step = [152.0, 0.25, 1.6, 60.0, 1.0], [2.0, 0.08, 0.15, 8.0, 0.15]
elif key == "th":
    win = (1268, 1352, 20, 175)
    def build(p):
        return G.place([t_letter(dy=p[1], join=True), A["h"]], [1280, 1338], p[0], hand)
    x0, step = [152.0, 0.25], [2.0, 0.08]
elif key == "te":
    win = (701, 755, 20, 175)
    def build(p):
        return G.place([t_letter(dy=p[1], join=True)], [713.5], p[0], hand)
    x0, step = [152.0, 0.25], [2.0, 0.08]
loss = lambda p: G.score(build(p), win, hand)[0]
before = loss(x0)
best, val = F.nelder_mead(loss, x0, step, iters=250)
s, mine = G.score(build(best), win, hand)
G.picture(f"tbar_fit_{key}.png", mine, win)
print(key, "IoU", round(1 - before, 4), "->", round(1 - val, 4), [round(float(v), 3) for v in best], flush=True)
json.dump([float(v) for v in best], open(f"tbar_fit_{key}.json", "w"))
