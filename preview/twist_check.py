"""Brute-force check of the twist: exact outline (rendered by Chrome at 4x) against dense
sampling of the nib's poses (rotated rectangles) and Liang-Barsky for lines."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repository
import pen

S = 4                       # pixels per unit
N = pen.Nib(20, 30, 2)
p = (40.0, 40.0)
cases = {
    "in place 90": [[p, pen.twist(*p, 90)]],
    "corner pivot 75": [[p, pen.twist(*pen.add(p, N.corners[1]), 75)]],
    "below 70 (hook)": [[p, pen.twist(p[0] + 9.16, p[1] + 20 - 5.0, 70)]],
    "side -120": [[p, pen.twist(p[0] - 15, p[1] + 4, -120)]],
    "line twist line": [[(15.0, 60.0), pen.line(40, 40), pen.twist(55, 52, 60), pen.line(70, 75)]],
    "far 200": [[p, pen.twist(p[0] + 3, p[1] + 6, 200)]],
    "edge-line centre": [[pen.Nib(16, -20, 3), p, pen.twist(*pen.add(p, (4 * math.cos(math.radians(20)), 4 * math.sin(math.radians(20)))), 140)]],
    "turn then twist": [[(10.0, 50.0), pen.turn(30, 50, 120), pen.twist(45, 30, -50), pen.line(60, 20)]],
    "two strokes": [[(10.0, 20.0), pen.line(60, 20)], [(30.0, 40.0), pen.twist(30, 20, 45)]],
}
W, H = 90, 90
bad = 0
for name, strokes in cases.items():
    loops = pen.outline(strokes, N)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*S}" height="{H*S}"><g transform="scale({S})">'
           f'<path d="{pen.svg_path(loops)}" fill="black"/></g></svg>')
    open("tw.svg", "w").write(svg)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={W*S},{H*S}", "--default-background-color=FFFFFFFF",
                    "--screenshot=tw.png", "file://" + os.path.abspath("tw.svg")], capture_output=True)
    drawn = np.array(Image.open("tw.png").convert("L")) < 128
    X, Y = np.meshgrid((np.arange(W * S) + 0.5) / S, (np.arange(H * S) + 0.5) / S)
    ink = np.zeros_like(X, bool)

    def rect(c, nib):
        u = (nib.h[0] / math.hypot(*nib.h), nib.h[1] / math.hypot(*nib.h))
        dx, dy = X - c[0], Y - c[1]
        return (np.abs(dx * u[0] + dy * u[1]) <= nib.width / 2) & (np.abs(-dx * u[1] + dy * u[0]) <= nib.thickness / 2)

    for piece, nib in pen.pieces(strokes, N):
        if isinstance(piece, pen.Swing):
            n = 4000
            for i in range(n + 1):
                t = i / n
                ink |= rect(piece.at(t), nib.turned(math.degrees(t * piece.sweep)))
        else:
            L = pen.length(piece)
            n = max(2, int(L * S * 8))
            for i in range(n + 1):
                ink |= rect(piece.at(i / n), nib)
    diff = ink != drawn
    edge = np.array(Image.fromarray((ink ^ np.array(Image.fromarray(ink.astype(np.uint8) * 255)
                    .filter(ImageFilter.MinFilter(3))) > 0).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))) > 0
    off = (diff & ~edge).sum()
    bad += off
    Image.fromarray(np.dstack([drawn * 0 + 255 - ink * 120, 255 - drawn * 200, 255 - diff * 255]).astype(np.uint8)).save(f"tw_{name.replace(' ', '_')}.png")
    print(f"{name:20s}: loops {len(loops)}, {diff.sum():5d} of {ink.sum():6d} px differ, off the edge {off}")
print("PASS" if bad == 0 else "FAIL")
