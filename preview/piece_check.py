"""Brute force for the two-line piece: Chrome's rendering of the exact outline (3 px per unit)
against sampled nib poses on every piece (lines, arcs, swings)."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repository
import letters, pen
import musica as M

S = 3
def check(lines, alpha, hand, lead=9.5):
    strokes, frames, right = [], [], 0.0
    for i, text in enumerate(lines):
        s, fr, r = letters.assemble(text, hand, x0=30, baseline=200 + i * lead * hand.W, alphabet=alpha)
        strokes += s; right = max(right, r)
    loops = pen.outline(strokes, hand.nib())
    W, H = int(right + 30), int(200 + (len(lines) - 1) * lead * hand.W + 60)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*S}" height="{H*S}"><g transform="scale({S})">'
           f'<path d="{pen.svg_path(loops)}" fill="black"/></g></svg>')
    open("pc.svg", "w").write(svg)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={W*S},{H*S}", "--default-background-color=FFFFFFFF",
                    "--screenshot=pc.png", "file://" + os.path.abspath("pc.svg")], capture_output=True)
    drawn = np.array(Image.open("pc.png").convert("L")) < 128
    ink = np.zeros((H * S, W * S), bool)

    def rect(c, nib):
        ext = nib.width / 2 + nib.thickness / 2 + 1
        x0, x1 = max(0, int((c[0] - ext) * S)), min(W * S, int((c[0] + ext) * S) + 1)
        y0, y1 = max(0, int((c[1] - ext) * S)), min(H * S, int((c[1] + ext) * S) + 1)
        X, Y = np.meshgrid((np.arange(x0, x1) + 0.5) / S, (np.arange(y0, y1) + 0.5) / S)
        n = math.hypot(*nib.h); u = (nib.h[0] / n, nib.h[1] / n)
        dx, dy = X - c[0], Y - c[1]
        ink[y0:y1, x0:x1] |= (np.abs(dx * u[0] + dy * u[1]) <= nib.width / 2) & (np.abs(-dx * u[1] + dy * u[0]) <= nib.thickness / 2)

    for piece, nib in pen.pieces(strokes, hand.nib()):
        if isinstance(piece, pen.Swing):
            n = 1500
            for i in range(n + 1):
                rect(piece.at(i / n), nib.turned(math.degrees(i / n * piece.sweep)))
        else:
            n = max(2, int(pen.length(piece) * S * 6))
            for i in range(n + 1):
                rect(piece.at(i / n), nib)
    diff = ink != drawn
    edge = np.array(Image.fromarray((ink ^ np.array(Image.fromarray(ink.astype(np.uint8) * 255)
                    .filter(ImageFilter.MinFilter(3))) > 0).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))) > 0
    off = diff & ~edge
    print(f"{lines}: {diff.sum()} of {ink.sum()} px differ, off the edge {off.sum()}, loops {len(loops)}", flush=True)
    if off.sum():
        ys, xs = np.nonzero(off)
        print("  off-edge at units", sorted(set((int(x / S) // 10 * 10, int(y / S) // 10 * 10) for x, y in zip(xs, ys)))[:20])

if __name__ == "__main__":
    lines = [M.contextual(t) for t in ("Muſica", "ſacra,")]
    for kind in ("broken", "round"):
        check(lines, M.piece_alphabet(kind), M.CapHand(cap=1.5))
