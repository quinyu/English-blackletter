"""Stroke width by direction: the ink against the fitted letters drawn with each pen.

For the training words of the given pages, at the placements of a fit, the fitted letters
are drawn at full page resolution with the segment pen (W - f swelled by a disc of f) and
with the elliptical pen (W x f), each glyph with its own weight. The ink of the same word
boxes and both drawings are read by the broadnib instrument's own sampler. Printed: mean
width (nib widths) in bands of the angle between stroke and nib edge, and the instrument's
pen fit (angle, W, floor) of each source, with directions rotated so that the page pen
sits at 16 deg. A pen that matches the ink reads the page angle and the ink's floor.

    python calibration/kells/pen_widths.py FIT.json 8v,11r
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import numpy as np
from PIL import Image, ImageDraw
from calibration import broadnib
from calibration.kells import fit_8v as F, fit_kells as K, weight_map as WM
from scriptorium.backends import nib
from scriptorium.skeleton import Stroke, sample
from scriptorium.tools import RigidNib
fit = json.load(open(sys.argv[1])); pages = sys.argv[2].split(',')
G = K.glyphs_of(fit); pl = fit['checks']['placements_train']
pens = {'segment': lambda W, f: RigidNib(W - f, flex=f, disc_points=12),
        'ellipse': lambda W, f: RigidNib(W, thickness=f, ellipse_points=32)}
acc = {k: ([], []) for k in ['ink', *pens]}
raw = {k: ([], []) for k in ['ink', *pens]}
for page in pages:
    img, lines, train, _t, nib_px = K.PAGES[page]
    rgb = np.asarray(Image.open(K.FULL / img).convert('RGB')); ln = json.load(open(K.ROOT / lines))
    a, W, f = WM.page_pen(page)
    for (line, x0, x1, keys) in train:
        p = pl.get(f'{page}:{line}:{keys}')
        if not p: continue
        top, base = F.body_rows(rgb, ln, line, x0, x1); y0, y1 = top - 40, base + 40
        band = broadnib.ink_mask(rgb[y0:y1, :]); oy = top - y0 + p['dy'] * F.W_PX
        box = np.zeros(band.shape, bool); box[:, x0:x1] = True
        masks = {'ink': band & box}
        for name, mk in pens.items():
            im = Image.new('L', (band.shape[1], band.shape[0]), 0); d = ImageDraw.Draw(im)
            for i, k in enumerate(keys):
                g = G[k]; lx = x0 + p['xs'][i] * F.W_PX
                Wg, fg = (W * g['weight']['width_nibs'], W * g['weight']['floor_nibs']) if g.get('weight') else (W, f)
                tool = mk(Wg, fg)
                for j, st in enumerate(g['strokes']):
                    pts = [(lx + px * F.W_PX, oy + py * F.W_PX) for px, py in st]
                    aa = F.edge_angle(pts) if j in g.get('edge', ()) else a
                    s = Stroke(pts, angle=[(0, aa), (1, aa)], smooth=len(pts) > 2)
                    for sh in nib.render(sample(s, aa, 0.5), tool): d.polygon(sh['points'], fill=255)
            masks[name] = (np.asarray(im) > 127) & box
        for name, m in masks.items():
            dirs, ws = broadnib.samples(m)
            rel = np.abs(((dirs - a) + 90) % 180 - 90)          # degrees off the nib edge, 0..90
            acc[name][0].extend(rel); acc[name][1].extend(ws / W)
            raw[name][0].extend((dirs - a + 16.0) % 180); raw[name][1].extend(ws / W)
edges = [0, 5, 10, 15, 20, 30, 45, 60, 75, 90]
print('deg off nib edge |' + ''.join(f' {k:>16s}' for k in acc) + '   (MEAN width, nib widths [n])')
for lo, hi in zip(edges, edges[1:]):
    row = []
    for k, (r, w) in acc.items():
        r = np.array(r); w = np.array(w); s = (r >= lo) & (r < hi)
        row.append(f' {np.mean(w[s]):.3f} [{s.sum():5d}]' if s.sum() >= 20 else ' ' * 17)
    print(f'{lo:3d}-{hi:<3d}          |' + ''.join(row))
for k, (r, w) in raw.items():
    res = broadnib.fit(np.array(r), np.array(w))   # directions rotated so the page pen sits at 16 deg
    print(f"{k:8s} instrument: angle {res['angle_deg']:.1f} (16 = page pen)  W {res['W_px']:.3f}  floor {res['floor_px']:.3f} nibs  rms/W {res['rms_rel']:.3f}  bins {res['bins']}  valid {res['valid']}")
