"""Lay our 'ſacrum' (in the manuscript's proportions) over the photograph, at its scale."""
import sys, subprocess, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repository
import letters, pen
import musica as M

S = 1.5                                      # px per unit: the photograph's nib is 30 px wide
EX = letters.Hand(x_height=102 / 30, counter=0.89, bearing=0.445, ascender=1.6)


def ours(text, alpha, hand=EX, col0_px=35.5, base_px=163.0, size=(567, 175)):
    """Our outline of `text`, in the photograph's pixels: its first stem's centre at col0_px,
    its baseline at base_px."""
    strokes, frames, right = letters.assemble(text, hand, x0=0.0, baseline=0.0, alphabet=alpha)
    loops = pen.outline(strokes, hand.nib())
    dx = col0_px / S - frames[0][1].x(0)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size[0]}" height="{size[1]}" '
           f'viewBox="{-dx:.3f} {-base_px / S:.3f} {size[0] / S:.3f} {size[1] / S:.3f}">'
           f'<rect x="{-dx}" y="{-base_px / S}" width="1000" height="1000" fill="white"/>'
           f'<path d="{pen.svg_path(loops)}" fill="black"/></svg>')
    open("ov.svg", "w").write(svg)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={size[0]},{size[1]}", "--default-background-color=FFFFFFFF",
                    "--screenshot=ov.png", "file://" + os.path.abspath("ov.svg")], capture_output=True)
    return np.asarray(Image.open("ov.png").convert("L")) < 128


def compare(name, alpha, text="ſacrum", x1=567, zoom=3):
    ink = np.asarray(Image.open("user_img_2.png").convert("L")).astype(float) < 145
    mine = ours(text, alpha)
    both = ink & mine
    rgb = np.full(ink.shape + (3,), 255, np.uint8)
    rgb[ink & ~mine] = (230, 120, 60)        # the scribe's alone: orange
    rgb[mine & ~ink] = (60, 110, 230)        # ours alone: blue
    rgb[both] = (40, 40, 40)                 # both: dark
    im = Image.fromarray(rgb[:, :x1])
    im = im.resize((im.width * zoom, im.height * zoom), Image.NEAREST)
    im.save(name)
    iou = both[:, :x1].sum() / (ink | mine)[:, :x1].sum()
    return iou


if __name__ == "__main__":
    print("IoU", compare("ov_sacrum.png", M.alphabet()))
