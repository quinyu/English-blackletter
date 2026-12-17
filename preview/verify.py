"""Brute-force check: render the specimen's SVG in Chrome, and compare it, pixel by pixel,
with exact coverage computed directly (is any piece within the nib rectangle centred at the
pixel?). Lines by Liang-Barsky; arcs as 400-chord polylines (sagitta < 1e-4 px)."""
import math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repository
import letters, pen

text = sys.argv[1] if len(sys.argv) > 1 else "n m i t u h l b d p q plumb quid"
hand = letters.Hand()
letters.write_svg("check.svg", text, hand, anchors=False)
svg = open("check.svg").read()
w, h = map(int, re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                f"--window-size={w},{h}", "--default-background-color=FFFFFFFF",
                "--screenshot=check.png", "file://" + os.path.abspath("check.svg")], capture_output=True)
drawn = np.array(Image.open("check.png").convert("L")) < 128

# the same strokes the SVG was made from (write_svg's second assembly)
W, margin = hand.W, 1.5
strokes, _, _ = letters.assemble(text, hand, x0=margin * W, baseline=0.0)
loops = pen.outline(strokes, hand.nib())
ys = [e.at(t)[1] for loop in loops for e in loop for t in (0, .25, .5, .75, 1)] + [-hand.heights[n] for n in ("xheight", "baseline")]
top = margin * W - min(ys)
strokes, _, _ = letters.assemble(text, hand, x0=margin * W, baseline=top)

segs = []
for piece, nib in pen.pieces(strokes, hand.nib()):
    if isinstance(piece, pen.Line):
        segs.append((piece.p, piece.q, nib))
    else:
        pts = [piece.at(i / 400) for i in range(401)]
        segs += [(a, b, nib) for a, b in zip(pts, pts[1:])]

ink = np.zeros((h, w), bool)
for p, q, nib in segs:
    hx, hy = nib.h; kx, ky = nib.k
    a, b = math.hypot(hx, hy), math.hypot(kx, ky)
    ux, uy = hx / a, hy / a                       # nib axes
    vx, vy = kx / b if b else -uy, ky / b if b else ux
    ext = a + b + 1
    x0, x1 = int(max(0, min(p[0], q[0]) - ext)), int(min(w, max(p[0], q[0]) + ext + 1))
    y0, y1 = int(max(0, min(p[1], q[1]) - ext)), int(min(h, max(p[1], q[1]) + ext + 1))
    X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
    Px, Py = (p[0] - X) * ux + (p[1] - Y) * uy, (p[0] - X) * vx + (p[1] - Y) * vy
    dx, dy = (q[0] - p[0]) * ux + (q[1] - p[1]) * uy, (q[0] - p[0]) * vx + (q[1] - p[1]) * vy
    lo, hi = np.zeros_like(X), np.ones_like(X)
    ok = np.ones_like(X, bool)
    for P, d, half in ((Px, dx, a), (Py, dy, b)):
        if abs(d) < 1e-12:
            ok &= np.abs(P) <= half
        else:
            t0, t1 = (-half - P) / d, (half - P) / d
            lo, hi = np.maximum(lo, np.minimum(t0, t1)), np.minimum(hi, np.maximum(t0, t1))
    ink[y0:y1, x0:x1] |= ok & (lo <= hi)

diff = ink != drawn
edge = np.array(Image.fromarray((ink ^ np.array(Image.fromarray(ink.astype(np.uint8) * 255)
                .filter(ImageFilter.MinFilter(3))) > 0).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))) > 0
print(f"{w}x{h}: {diff.sum()} of {ink.sum()} ink px differ; off the edge: {(diff & ~edge).sum()}; loops: {len(loops)}")
