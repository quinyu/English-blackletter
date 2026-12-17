"""Measure an ink image the same way as the manuscript: stem widths and centres along rows in the
x-height's middle, and each stem column's unbroken ink height."""
import numpy as np

def runs(row, minw=6):
    out, x = [], 0
    while x < len(row):
        if row[x]:
            s = x
            while x < len(row) and row[x]:
                x += 1
            if x - s >= minw:
                out.append((s, x - 1))
        x += 1
    return out

def stems(ink, y):
    return [((a + b) / 2, b - a + 1) for a, b in runs(ink[y]) if b - a + 1 < 40]

def height(ink, cx, ymid):
    cols = ink[:, int(cx - 14):int(cx + 14)]
    top = bot = ymid
    while top > 0 and cols[top - 1].sum() >= 3:
        top -= 1
    while bot < ink.shape[0] - 1 and cols[bot + 1].sum() >= 3:
        bot += 1
    return top, bot, bot - top + 1

def report(name, ink, ymid):
    st = stems(ink, ymid)
    cs = [c for c, w in st]
    ws = [w for c, w in st]
    hs = [height(ink, c, ymid) for c in cs]
    tops = [h[0] for h in hs]
    print(f"{name}: stems {np.round(cs, 1).tolist()}")
    print(f"   stem width mean {np.mean(ws):.1f}  pitches {np.round(np.diff(cs), 1).tolist()}")
    print(f"   minim heights {[h[2] for h in hs]}  tops {tops}")
    return cs, ws, hs
