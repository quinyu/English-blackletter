"""The letter m, drawn with the exact engine of arch.py.

Two arch strokes: the first goes up the first stem, over a half circle and down the
second stem; the second goes up the second stem, over and down the third. The middle
stem is written twice, down and then up again, as a pen writing an m goes. Each stroke
is its exact outline (arch.arch_outline); both go into one SVG path. They run the same
way round, so the path's default (nonzero) fill paints their union in one piece, with
no seam where they overlap.
"""
import arch

X = 30                      # the first stem
BOTTOM, TOP = 130, 60       # the stems run between these heights
R = 25                      # radius of each turn: the stems are 2R apart

strokes = [arch.arch_outline(X, BOTTOM, TOP, R),
           arch.arch_outline(X + 2 * R, BOTTOM, TOP, R)]

with open("m.svg", "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" width="170" height="150">\n'
            f'  <path d="{" ".join(strokes)}" fill="black"/>\n'
            '</svg>\n')
