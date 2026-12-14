"""Handwritten or typeset? Count ink shapes that have a near-identical twin.

A hand never repeats a sign pixel for pixel; a typeface does. For each connected ink
shape (>= 150 px) look for another of the same size (+-1 px) overlapping it by IoU >= 0.97.

    python calibration/typeset_check.py IMAGE [IMAGE ...] [--crop x0 y0 x1 y1]

Validated 2026-12-14: MS 1057/29 p0027 text block (handwritten) 0% of 257 shapes;
three typeset Tibetan dbu-med pages 59% (lossy WebP), 84% and 76%. Lossy compression
lowers the typeset score, so judge against a control of the same image quality.
"""
from __future__ import annotations
import argparse
from collections import deque

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def shapes(mask, min_px=150):
    H, W = mask.shape
    seen = np.zeros_like(mask)
    out = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        q = deque([(y0, x0)]); seen[y0, x0] = True; pix = []
        while q:
            y, x = q.popleft(); pix.append((y, x))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and mask[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = True; q.append((yy, xx))
        if len(pix) >= min_px:
            p = np.array(pix); o = p.min(0)
            b = np.zeros(tuple(p.max(0) - o + 1), bool); b[p[:, 0] - o[0], p[:, 1] - o[1]] = True
            out.append(b)
    return out


def twin_fraction(S, iou_min=0.97):
    twin = 0
    for i, a in enumerate(S):
        for j, b in enumerate(S):
            if i == j or abs(a.shape[0] - b.shape[0]) > 1 or abs(a.shape[1] - b.shape[1]) > 1:
                continue
            h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
            A, B = a[:h, :w], b[:h, :w]
            if (A & B).sum() / max((A | B).sum(), 1) >= iou_min:
                twin += 1; break
    return twin / max(len(S), 1), len(S)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--crop", nargs=4, type=float, help="fractions x0 y0 x1 y1")
    args = ap.parse_args()
    for f in args.images:
        im = Image.open(f).convert("L")
        if args.crop:
            w, h = im.size; x0, y0, x1, y1 = args.crop
            im = im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))
        frac, n = twin_fraction(shapes(np.asarray(im) < 128))
        print(f"{f}: {n} shapes, {frac:.0%} with a near-identical twin")


if __name__ == "__main__":
    main()
