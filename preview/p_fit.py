"""The p's floor (letters.Floor) fitted to the manuscript's two p's: "templū" (segment 3, first
line) and "operū" (its second line), each placed by its own first stem and baseline. The
floor's height and its level run are fitted; its dive and flick keep the hand's entry and exit
angles (fitted freely, the dive came to 28.6 degrees, for no better score). The spur is held
at 0.3 nib widths: fitted freely it ran on to 0.6, through the stem, and the p read as a
per-bar's ꝑ. Writes p_fit.json and p_overlay.png: black both, orange the manuscript only,
blue ours only.

    python3 p_fit.py           the fit, from a first draft (a few minutes)
    python3 p_fit.py check     the p as committed (letters.ALPHABET), placement fitted only"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw
import fit as F
import letters, pen
from letters import Letter, Stem, Arch, Floor

hand = letters.Hand()
INK = np.asarray(Image.open("user_img_3.png").convert("L")).astype(float) < 140
SIZE = (INK.shape[1], INK.shape[0])
WINS = {"templū": (962, 1060, 22, 162), "operū": (712, 815, 218, 356)}     # x0, x1, y0, y1
PLACE = [988.1, 149.7, 744.2, 346.3]       # each p's first stem's centre line and baseline (px), as fitted


def p_of(height, run, spur=0.3):
    return Letter([Stem(0, bottom="descender"), Arch(0, 1), Stem(1, foot=None),
                   Floor(0, 1, spur=spur, height=height, run=run)])


def one(p, win, cx, base):
    f0 = letters.Frame(hand, 0.0, 0.0)
    f = letters.Frame(hand, cx / F.S - f0.x(0), base / F.S)
    try:
        mine = F.raster(pen.outline(p.strokes(f), hand.nib()), 0.0, 0.0, size=SIZE)
    except Exception:
        return 1.0, None
    x0, x1, y0, y1 = win
    a, b = INK[y0:y1, x0:x1], mine[y0:y1, x0:x1]
    return 1.0 - (a & b).sum() / (a | b).sum(), mine


def loss(p, place):
    return sum(one(p, win, *place[2 * k: 2 * k + 2])[0] for k, win in enumerate(WINS.values())) / len(WINS)


def overlay(p, place, label, zoom=5):
    tiles = []
    for k, (name, (x0, x1, y0, y1)) in enumerate(WINS.items()):
        s, mine = one(p, (x0, x1, y0, y1), *place[2 * k: 2 * k + 2])
        rgb = np.full(INK.shape + (3,), 255, np.uint8)
        rgb[INK & ~mine] = (230, 120, 60); rgb[mine & ~INK] = (60, 110, 230); rgb[INK & mine] = (40, 40, 40)
        im = Image.fromarray(rgb[y0:y1, x0:x1])
        im = im.resize((im.width * zoom, im.height * zoom), Image.NEAREST)
        ImageDraw.Draw(im).text((6, 4), f"{label}: {name}  IoU {1 - s:.3f}", fill=(200, 0, 0))
        tiles.append(im)
    out = Image.new("RGB", (sum(t.width for t in tiles) + 20, max(t.height for t in tiles)), "white")
    out.paste(tiles[0], (0, 0)); out.paste(tiles[1], (tiles[0].width + 20, 0))
    out.save("p_overlay.png")


def place_for(p, place):
    """The best placement near `place`: the search run twice, the second from the first's end."""
    for _ in range(2):
        place, val = F.nelder_mead(lambda q: loss(p, list(q)), place, [1.5] * 4, iters=100)
    return [float(x) for x in place], val


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        p = letters.ALPHABET["p"]
        place, val = place_for(p, PLACE)
        print("committed p: IoU", round(1 - val, 3), [round(v, 1) for v in place])
        overlay(p, place, "committed p")
    else:
        shape, place = [0.45, 0.2], PLACE
        for rnd in range(3):
            best, val = F.nelder_mead(lambda q: loss(p_of(*q), place), shape, [0.12, 0.15], iters=150)
            shape = [float(v) for v in best]
            place, val = place_for(p_of(*shape), place)
            print(rnd, "IoU", round(1 - val, 4), "height, run", [round(v, 3) for v in shape], flush=True)
        json.dump({"iou": 1 - val, "height_run": shape, "place": place}, open("p_fit.json", "w"))
        overlay(p_of(*shape), place, "fitted")
