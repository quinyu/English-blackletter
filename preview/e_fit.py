"""The e's head fitted to the manuscript's "et" (segment 4, second line): the cap's end (x, y),
the angle it turns to, and where the tongue lands on the back; the two letters' placement is
fitted with them. Writes e_fit.json and e_overlay.png: black both, orange the manuscript only,
blue ours only.

    python3 e_fit.py           the fit (a few minutes), from the first draft's head
    python3 e_fit.py check     the e as committed (musica.e_letter), placement fitted only"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
import musica as M, fit as F
import letters, pen

hand = letters.Hand()
INK = np.asarray(Image.open("user_img_4.png").convert("L")).astype(float) < 140
SIZE = (INK.shape[1], INK.shape[0])
WIN = (330, 480, 215, 375)                       # "et": x0, x1, y0, y1


def strokes(e, t, e_cx, t_cx, base):
    f = letters.Frame(hand, 0.0, 0.0)
    fe = letters.Frame(hand, e_cx / F.S - f.x(0), base / F.S)
    ft = letters.Frame(hand, t_cx / F.S - f.x(0), base / F.S)
    return e.strokes(fe, after=t) + t.strokes(ft)


def one(e, p):
    try:
        mine = F.raster(pen.outline(strokes(e, letters.ALPHABET["t"], *p), hand.nib()), 0.0, 0.0, size=SIZE)
    except Exception:
        return 1.0, None
    x0, x1, y0, y1 = WIN
    a, b = INK[y0:y1, x0:x1], mine[y0:y1, x0:x1]
    return 1.0 - (a & b).sum() / (a | b).sum(), mine


def overlay(mine, label, zoom=4):
    x0, x1, y0, y1 = WIN
    rgb = np.full(INK.shape + (3,), 255, np.uint8)
    rgb[INK & ~mine] = (230, 120, 60); rgb[mine & ~INK] = (60, 110, 230); rgb[INK & mine] = (40, 40, 40)
    im = Image.fromarray(rgb[y0:y1, x0:x1])
    im = im.resize((im.width * zoom, im.height * zoom), Image.NEAREST)
    ImageDraw.Draw(im).text((6, 4), label, fill=(200, 0, 0))
    return im


def e_of(q):
    ex, ey, a1, tx, ty = q
    ct = M.CTop(**dict(M.FREE_CAP, end=(ex, ey), a1=a1))
    return M.Narrow([M.CBack(top=ct), ct, M.ETongue(top=ct, end=(tx, ty))])


PLACE = [355.7, 411.8, 353.0]                    # e's and t's centre lines, baseline (px)

if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        e = M.e_letter()
        best, val = F.nelder_mead(lambda p: one(e, p)[0], PLACE, [2.0, 2.0, 2.0], iters=150)
        print("committed e: IoU", round(1 - val, 3), [round(float(v), 1) for v in best])
        overlay(one(e, best)[1], f"committed e  IoU {1 - val:.3f}").save("e_overlay.png")
    else:
        p0 = PLACE + [1.3, 0.5, 15.0, 0.3, 0.45]
        loss = lambda p: one(e_of(p[3:]), p[:3])[0]
        best, val = F.nelder_mead(loss, p0, [2.0, 2.0, 2.0, 0.2, 0.15, 8.0, 0.1, 0.06], iters=400)
        print("IoU", round(1 - val, 3), [round(float(v), 3) for v in best])
        json.dump({"iou": 1 - val, "p": [float(v) for v in best]}, open("e_fit.json", "w"))
        overlay(one(e_of(best[3:]), best[:3])[1], f"fitted  IoU {1 - val:.3f}").save("e_overlay.png")
