"""Fol. 2v: broad-nib instrument on the black numeral blocks (each block alone, and all pooled).
Result: every case fails the validity gate; recorded in data/kells/f002v_nib_rejected.json.
Usage: python3 calibration/kells/f002v_nib.py OUT.json (needs the leaf image outside the repo)."""
import sys, json
sys.path.insert(0, '/home/user/english-blackletter/scriptorium')
import numpy as np
from PIL import Image
from calibration import broadnib
im = np.asarray(Image.open('/home/user/kells/full/p0005.jpg').convert('RGB'))
blocks = {  # full-res boxes x0,y0,x1,y1 of black numeral blocks
 'Mt1 r6-10':  (625,1700,772,1945), 'Mt1 r16-20': (625,2190,772,2440),
 'Mt2 r26-30': (835,1480,995,1720), 'Mt2 r48-52': (835,2445,960,2690),
 'Mk1 r6-10':  (1170,1700,1305,1945),'Mk1 r16-20': (1170,2190,1305,2440),
 'Mk2 r26-30': (1350,1480,1525,1720),'Mk2 r38-42': (1350,1950,1525,2190),
 'Mk2 r48-52': (1350,2445,1490,2715),'Lk2 r26-30': (1890,1480,2075,1720),
}
crops = [im[y0:y1, x0:x1] for (x0,y0,x1,y1) in blocks.values()]
bg = np.median(np.concatenate([c.reshape(-1,3) for c in crops]), 0).astype(np.uint8)
H = max(c.shape[0] for c in crops); pad = 20
W = sum(c.shape[1] + pad for c in crops) + pad
canvas = np.empty((H + 2*pad, W, 3), np.uint8); canvas[:] = bg
x = pad
for c in crops:
    canvas[pad:pad+c.shape[0], x:x+c.shape[1]] = c; x += c.shape[1] + pad
Image.fromarray(canvas).save('/home/user/kells/view/p0005_blackmosaic.jpg', quality=92)
Image.fromarray((broadnib.ink_mask(canvas)*255).astype(np.uint8)).save('/home/user/kells/view/p0005_blackmask.png')
out = {}
r = broadnib.measure(canvas); r.pop('profile', None); out['all black blocks'] = r
for k, c in zip(blocks, crops):
    rr = broadnib.measure(c); rr.pop('profile', None); out[k] = rr
for k, r in out.items():
    print(f"{k:18s} valid={r['valid']!s:5s} a={r['angle_deg']:6.1f} W={r['W_px']:5.2f} f={r['floor_px']:4.2f} rms_rel={r['rms_rel']:.3f} bins={r['bins']} n={r['samples']}")
json.dump({'boxes': blocks, 'results': out}, open(sys.argv[1], 'w'), indent=1, default=float)
