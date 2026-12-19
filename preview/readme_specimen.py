"""The specimen at the top of the README: a line written by the engine, as one exact SVG
path on a ruled, parchment-coloured ground.

Run from this folder:  python3 readme_specimen.py ["TEXT"]   → ../docs/specimen.svg
"""
import os, sys
import musica as M          # the preview alphabet (it also puts the repository on the path)
import letters, pen

GROUND, INK, RULE = "#f6efe0", "#1d1915", "#b4533a"


def specimen(text, filename, hand=letters.Hand(), scale=1.2, margin=2.0):
    alpha = M.piece_alphabet()
    strokes, frames, right = letters.assemble(M.contextual(text), hand, x0=margin * hand.W,
                                              baseline=0.0, alphabet=alpha)
    loops = pen.outline(strokes, hand.nib())
    ys = [e.at(t / 8)[1] for loop in loops for e in loop for t in range(9)]
    top, bottom = min(ys) - margin * hand.W, max(ys) + margin * hand.W
    width = right + margin * hand.W
    rules = "".join(f'<line x1="0" x2="{width:.2f}" y1="{-hand.heights[n]:.2f}" y2="{-hand.heights[n]:.2f}"/>'
                    for n in ("xheight", "baseline"))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width * scale:.0f}" '
           f'height="{(bottom - top) * scale:.0f}" viewBox="0 {top:.2f} {width:.2f} {bottom - top:.2f}">\n'
           f'  <rect x="0" y="{top:.2f}" width="{width:.2f}" height="{bottom - top:.2f}" fill="{GROUND}"/>\n'
           f'  <g stroke="{RULE}" stroke-width="0.6" opacity="0.35">{rules}</g>\n'
           f'  <path d="{pen.svg_path(loops)}" fill="{INK}"/>\n</svg>\n')
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, "w") as f:
        f.write(svg)
    return len(loops)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    text = " ".join(sys.argv[1:]) or "tabula raſa"
    print(specimen(text, os.path.join(here, "..", "docs", "specimen.svg")), "loops")
