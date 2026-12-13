"""The letter m in Textura Quadrata, drawn with the exact engine (pen.py).

Spacing: the stems stand so that the white between the inner edges of two neighbours,
COUNTER, is the nib's width. A vertical stroke is W·cos(angle) wide, so the stems are
COUNTER + W·cos(angle) apart.

Strokes, with the pen lifted between them:
  flag      a short stroke at the top of each stem
  stem      the first stem, straight down
  shoulder  for the second and third stems: from the stem before, below its flag, a
            hairline rising to the right along the nib's edge (it leaves the nib's
            thickness), a sharp corner (a break) at the top, and the stem straight down
  foot      a short separate stroke down to the right at the bottom of each stem: the
            wedge
"""
import math

import pen

W, ANGLE = 20, 30           # nib width; nib angle, degrees from the horizontal
THICKNESS = W / 10          # the nib's thickness: what a hairline drawn along its edge leaves
COUNTER = W                 # white between the inner edges of neighbouring stems
X = 30                      # the first stem
TOP, BASE = 40, 140         # x-line and baseline: an x-height of five nib widths

FLAG = (-0.45 * W, -0.15 * W)   # the flag: from this far off the stem's top, to the top
SHOULDER = math.tan(math.radians(ANGLE))   # the shoulder leaves the stem before this far below
                                # the top, in stem spacings: so that it rises along the nib's edge,
                                # a pure hairline, as thick as the nib
FOOT = (0.4 * W, 0.45 * W)      # the foot: from the stem this far above the baseline, down to
                                # the baseline and this far to the right

STEM = W * math.cos(math.radians(ANGLE))    # width of a vertical stroke
PITCH = COUNTER + STEM                      # stem to stem, centre to centre
stems = [X + i * PITCH for i in range(3)]
foot_top = BASE - FOOT[1]

strokes = []
for i, x in enumerate(stems):
    strokes.append([(x + FLAG[0], TOP + FLAG[1]), pen.line(x, TOP)])              # flag
    if i == 0:
        strokes.append([(x, TOP), pen.line(x, foot_top)])                        # stem
    else:
        strokes.append([(stems[i - 1], TOP + SHOULDER * PITCH),                  # shoulder:
                        pen.line(x, TOP),                                        #   rise, corner,
                        pen.line(x, foot_top)])                                  #   stem
    strokes.append([(x, foot_top), pen.line(x + FOOT[0], BASE)])                 # foot

if __name__ == "__main__":
    nib = pen.Nib(W, ANGLE, THICKNESS)
    pen.write_svg("m.svg", strokes, nib, width=round(stems[-1] + W + 20), height=BASE + 25)
    print(f"stems {PITCH:.2f} apart; counters {COUNTER:.2f} wide; {len(strokes)} strokes")
