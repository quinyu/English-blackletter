"""The o (musica.o_letter) fitted to the manuscript's o's in "operū" (segment 3, second line) and
"ſtolas" (segment 4, second line), each placed by its own left column and baseline. Fitted:
the roof's lower-left corner (ll) and the peak's x, the roof's dip into the right side, and the
foot (where its cut starts, fy, and the cut's angle). The peak's height is held level with the
minims' heads: the ink of both 0.44 nib widths above the x-height. Fitted freely (FREE, below:
overlap 0.840), the peak rose 0.4 nib widths above the heads; this fit starts from there with
the peak brought down. Writes o_fit.json and o_overlay.png: black both, orange the manuscript
only, blue ours only.

    python3 o_fit.py           the fit, from the free fit (several minutes)
    python3 o_fit.py check     the o as committed, placement fitted only"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
import musica as M, fit as F
import letters, pen

hand = letters.Hand()
def ink(path): return np.asarray(Image.open(path).convert("L")).astype(float) < 140
CASES = {"operū": (ink("user_img_3.png"), (628, 714, 212, 362)),            # x0, x1, y0, y1
         "ſtolas": (ink("user_img_4.png"), (596, 686, 218, 368))}
PEAK = -0.408                      # the peak's corner (ur), nib widths above the x-height (up -):
                                   # its ink 0.035 higher, 0.443, as the heads' ink
# the free fit: ll (2), ur (2), dip, fy, entry; and each o's left column and baseline (px)
FREE = [-2.1961881281244464, 0.4238463583665112, -0.9595678108944634, -0.805572030248654,
        0.3984523970392789, 0.8245010304163878, 28.161598778558115]
PLACE = [649.1442976418516, 348.42652514465607, 613.8589676016958, 353.7247399277586]


def o_of(ll_x, ll_y, ur_x, dip, fy, entry):
    roof = M.ORoof(ll=(ll_x, ll_y), ur=(ur_x, PEAK), dip=dip, foot=M.OFoot(fy=fy, entry=entry))
    return letters.Letter([M.OLeft(roof=roof), roof])


def one(o, INK, win, cx, base):
    f0 = letters.Frame(hand, 0.0, 0.0)
    f = letters.Frame(hand, cx / F.S - f0.x(0), base / F.S)
    try:
        mine = F.raster(pen.outline(o.strokes(f), hand.nib()), 0.0, 0.0, size=(INK.shape[1], INK.shape[0]))
    except Exception:
        return 1.0, None
    x0, x1, y0, y1 = win
    a, b = INK[y0:y1, x0:x1], mine[y0:y1, x0:x1]
    return 1.0 - (a & b).sum() / (a | b).sum(), mine


def loss(o, place):
    return sum(one(o, INK, win, *place[2 * k: 2 * k + 2])[0] for k, (INK, win) in enumerate(CASES.values())) / len(CASES)


def overlay(o, place, label, zoom=4):
    tiles = []
    for k, (name, (INK, (x0, x1, y0, y1))) in enumerate(CASES.items()):
        s, mine = one(o, INK, (x0, x1, y0, y1), *place[2 * k: 2 * k + 2])
        rgb = np.full(INK.shape + (3,), 255, np.uint8)
        rgb[INK & ~mine] = (230, 120, 60); rgb[mine & ~INK] = (60, 110, 230); rgb[INK & mine] = (40, 40, 40)
        im = Image.fromarray(rgb[y0:y1, x0:x1])
        im = im.resize((im.width * zoom, im.height * zoom), Image.NEAREST)
        ImageDraw.Draw(im).text((6, 4), f"{label}: {name}  IoU {1 - s:.3f}", fill=(200, 0, 0))
        tiles.append(im)
    out = Image.new("RGB", (sum(t.width for t in tiles) + 20, max(t.height for t in tiles)), "white")
    out.paste(tiles[0], (0, 0)); out.paste(tiles[1], (tiles[0].width + 20, 0))
    out.save("o_overlay.png")


def place_for(o, place):
    """The best placement near `place`: the search run twice, the second from the first's end."""
    for _ in range(2):
        place, val = F.nelder_mead(lambda q: loss(o, list(q)), place, [1.5] * 4, iters=100)
    return [float(x) for x in place], val


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        o = M.o_letter()
        place, val = place_for(o, PLACE)
        print("committed o: IoU", round(1 - val, 3), [round(v, 1) for v in place])
        overlay(o, place, "committed o")
    else:
        shape = FREE[:3] + FREE[4:]
        place = PLACE
        for rnd in range(3):
            best, val = F.nelder_mead(lambda q: loss(o_of(*q), place), shape,
                                      [0.15, 0.1, 0.15, 0.1, 0.12, 4.0], iters=220)
            shape = [float(v) for v in best]
            best, val = F.nelder_mead(lambda q: loss(o_of(*shape), list(q)), place, [1.5] * 4, iters=100)
            place = [float(v) for v in best]
            print(rnd, "IoU", round(1 - val, 4), [round(v, 3) for v in shape], flush=True)
        json.dump({"iou": 1 - val, "ll_x ll_y ur_x dip fy entry": shape, "place": place}, open("o_fit.json", "w"))
        overlay(o_of(*shape), place, "fitted")
