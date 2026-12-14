"""Overlay the calibrated engine on the reference images.

black = both agree, red = reference only (engine misses), blue = engine only (overshoot).
    python calibration/overlay.py   -> calibration/overlay.png
"""
import pathlib
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from calibration.fit_textura import REFS, SCALE, components, ink_mask, iou, rasterize  # noqa: E402
from scriptorium.glyphs import textura  # noqa: E402


def dot_strokes(d, target):
    comps = [c for c in components(target) if len(c) > 200]
    # each diamond's own nib width = ring spacing scale; recover it from the ring itself
    cents = np.array([c.mean(0)[::-1] / SCALE for c in comps])
    ring = np.array(d["dot"]["ring"])
    centre = cents.mean(0)
    unit = np.abs(cents - centre).max(0)[0] / np.abs(ring).max(0)[0]
    return textura.dotted_circle(tuple(centre), unit, d), unit


def main():
    d = textura.load()
    panels = []
    for image in [*d["placements"], "dotcirc.png"]:
        t = ink_mask(REFS / image)
        if image == "dotcirc.png":
            st, w = dot_strokes(d, t)
        else:
            st, w = textura.reference_strokes(image, d)
        e = rasterize(st, w, t.shape)
        rgb = np.full(t.shape + (3,), 246, np.uint8)
        rgb[t & e] = (26, 20, 16); rgb[t & ~e] = (220, 40, 40); rgb[~t & e] = (40, 90, 230)
        print(f"{image}: IoU {iou(e, t):.4f}")
        panels.append(Image.fromarray(rgb))
    h = max(p.height for p in panels)
    sheet = Image.new("RGB", (sum(p.width for p in panels) + 20 * len(panels), h), (246, 246, 246))
    x = 0
    for p in panels:
        sheet.paste(p, (x, 0)); x += p.width + 20
    sheet.save(ROOT / "calibration" / "overlay.png")


if __name__ == "__main__":
    main()
