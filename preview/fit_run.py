import json, sys
import numpy as np
import fit as F, musica as M, letters
from letters import Letter, Stem

def s_letter(p):
    st = M.STop(ll=(p[0], p[1]), ur=(p[2], p[3]), tip=(p[4], p[5]))
    return M.Narrow([M.SStem(top=st, turn_at=p[6]), st])

def a_letter(p):
    return Letter([M.ARoof(ll=(p[0], p[1]), ur=(p[2], p[3]), dip=p[4]),
                   M.AHair(start=(p[5], p[6]), mid=(p[7], p[8]), end=(p[9], p[10]), contact=p[11]),
                   M.AWaist(waist=p[12])])

def c_letter(p):
    ct = M.CTop(ll=(p[0], p[1]), ur=(p[2], p[3]), ctrl=(p[4], p[5]), end=(p[6], p[7]),
                a1=min(30.0, max(-10.0, p[8])), ease=min(3.0, max(0.5, p[9])), n=10)
    return M.Narrow([M.CBack(top=ct), ct])

def r_letter(p):
    return M.Narrow([Stem(0), M.RArm(start=(p[0], p[1]), length=p[2], slope=p[3])])

R_DEFAULT = [0.95, -0.12, 0.6, 60.0]
C_FIT = [-0.4935, 0.5699, 0.8081, -0.5396, 0.6225, 0.198, 1.9936, 0.5393, 15.2637, 0.5]
JOBS = {
    "r": (r_letter, R_DEFAULT, [0.08, 0.08, 0.1, 6.0],
          lambda L: ([c_letter(C_FIT), L], [190.5, 244.0]), (232, 292, 30, 120)),
    "s": (s_letter, [-0.52, 1.42, 0.48, 0.0, 1.55, 0.23, 0.35], [0.08] * 6 + [0.1],
          lambda L: ([L], [35.5]), (5, 92, 0, 175)),
    "a": (a_letter, [-1.45, 0.25, -0.55, -0.55, 0.28, 0.45, 0.25, 0.12, 0.2, 0.75, 0.33, 0.35, 0.39],
          [0.08] * 4 + [0.05] + [0.08, 0.08, 0.08, 0.03, 0.08, 0.03, 0.05, 0.03],
          lambda L: ([L], [84.0]), (62, 158, 30, 175)),
    "c": (c_letter, [-0.433, 0.35, 0.62, -0.45, 0.75, 0.3, 1.55, 0.12, 4.0, 1.3], [0.08] * 8 + [4.0, 0.2],
          lambda L: ([L, r_letter(R_DEFAULT)], [190.5, 244.0]), (165, 232, 30, 175)),
}

if __name__ == "__main__":
    out = {}
    for key in sys.argv[1:]:
        make, x0, step, setup, win = JOBS[key]
        def loss(p):
            lets, cols = setup(make(p))
            return F.score(lets, cols, win)[0]
        before = loss(x0)
        best, val = F.nelder_mead(loss, x0, step, iters=260)
        lets, cols = setup(make(best))
        s, mine = F.score(lets, cols, win)
        F.picture(f"fit1_{key}.png", mine, win)
        out[key] = [round(float(v), 4) for v in best]
        print(key, "IoU", round(1 - before, 4), "->", round(1 - val, 4), out[key], flush=True)
    json.dump(out, open("fit_" + "_".join(sys.argv[1:]) + ".json", "w"))
