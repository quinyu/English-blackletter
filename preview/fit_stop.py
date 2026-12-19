"""Refit the c's head and cap with its end tied to the next column: the cap's rightmost ink
stops at `stop` nib widths from the r's centre line."""
import json, sys
import numpy as np
import fit as F, musica as M, letters
from fit_run import C_FIT

R = M.alphabet()["r"]
STEM = F.EX.W * 0.866025 / 2 / F.EX.W          # half a stem, in nib widths

def c_letter(p, stop):
    ct = M.CTop(ll=(p[0], p[1]), ur=(p[2], p[3]), ctrl=(p[4], p[5]), end=(0.0, p[6]),
                a1=min(30.0, max(-10.0, p[7])), ease=min(3.0, max(0.5, p[8])), n=10, stop=stop)
    return M.Narrow([M.CBack(top=ct), ct])

WIN = (165, 232, 30, 175)
if __name__ == "__main__":
    out = {}
    for key in sys.argv[1:]:
        stop = {"A": -STEM, "B": STEM, "M": 0.0}[key]
        loss = lambda p: F.score([c_letter(p, stop), R], [190.5, 244.0], WIN)[0]
        x0 = C_FIT[:6] + [C_FIT[7], C_FIT[8], C_FIT[9]]
        before = loss(x0)
        best, val = F.nelder_mead(loss, x0, [0.08] * 7 + [4.0, 0.2], iters=300)
        s, mine = F.score([c_letter(best, stop), R], [190.5, 244.0], (165, 300, 30, 175))
        F.picture(f"fitstop_{key}.png", mine, (165, 300, 30, 175))
        out[key] = [round(float(v), 4) for v in best]
        print(key, "stop", round(stop, 3), "IoU", round(1 - before, 4), "->", round(1 - val, 4), out[key], flush=True)
    json.dump(out, open("fitstop_" + "_".join(sys.argv[1:]) + ".json", "w"))
