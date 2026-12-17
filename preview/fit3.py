"""Fitting against the second segment (user_img_3: "et dare in templū thesau- / rarium operū
ſacrum"), at the same 1.5 px per unit (the nib 30 px)."""
import numpy as np
from PIL import Image
import fit as F
import letters, pen

INK = np.asarray(Image.open("user_img_3.png").convert("L")).astype(float) < 140
SIZE = (INK.shape[1], INK.shape[0])


def place(letter_list, cols_px, base, hand):
    strokes = []
    for letter, cx in zip(letter_list, cols_px):
        f = letters.Frame(hand, 0.0, 0.0)
        f = letters.Frame(hand, cx / F.S - f.x(0), base / F.S)
        strokes += letter.strokes(f)
    return strokes


def score(strokes, window, hand):
    try:
        loops = pen.outline(strokes, hand.nib())
    except Exception:
        return 1.0, None
    mine = F.raster(loops, 0.0, 0.0, size=SIZE)
    x0, x1, y0, y1 = window
    a, b = INK[y0:y1, x0:x1], mine[y0:y1, x0:x1]
    return 1.0 - (a & b).sum() / (a | b).sum(), mine


def picture(name, mine, window, zoom=6):
    x0, x1, y0, y1 = window
    rgb = np.full(INK.shape + (3,), 255, np.uint8)
    rgb[INK & ~mine] = (230, 120, 60)
    rgb[mine & ~INK] = (60, 110, 230)
    rgb[INK & mine] = (40, 40, 40)
    im = Image.fromarray(rgb[y0:y1, x0:x1])
    im.resize((im.width * zoom, im.height * zoom), Image.NEAREST).save(name)
