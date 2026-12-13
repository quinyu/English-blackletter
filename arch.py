"""Sweep a broad nib along a stroke that goes straight up, turns over to the right in a
half circle, and comes straight down: the shoulder of an n or m. The pen angle stays
fixed throughout.

The path is cut into short straight pieces. Along each piece the nib sweeps a
parallelogram, as in sweep.py; the stroke is all of them together.
"""
import math

W = 20                      # nib width
ANGLE = 30                  # nib angle, degrees anticlockwise from the horizontal
X = 40                      # the left stem
BOTTOM, TOP = 130, 60       # the stems run between these heights
R = 25                      # radius of the turn; the right stem is at X + 2R
STEPS = 90                  # straight pieces in the half circle

# the path (SVG's y axis points down): up the left stem, over the top, down the right
path = [(X, BOTTOM)]
for i in range(STEPS + 1):
    a = math.pi * (1 - i / STEPS)                 # from the left of the turn (180°) to its right (0°)
    path.append((X + R + R * math.cos(a), TOP - R * math.sin(a)))
path.append((X + 2 * R, BOTTOM))

# half the nib, as a vector
dx = W / 2 * math.cos(math.radians(ANGLE))
dy = -W / 2 * math.sin(math.radians(ANGLE))

pieces = []
for (x0, y0), (x1, y1) in zip(path, path[1:]):
    corners = [(x0 - dx, y0 - dy), (x0 + dx, y0 + dy),   # the nib where the piece starts
               (x1 + dx, y1 + dy), (x1 - dx, y1 - dy)]   # the nib where it ends
    pieces.append(" ".join(f"{x:.2f},{y:.2f}" for x, y in corners))

with open("arch.svg", "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" width="130" height="150">\n')
    # a hair of outline in the same black hides the seams between neighbouring pieces
    f.write('<g fill="black" stroke="black" stroke-width="0.3" stroke-linejoin="round">\n')
    for p in pieces:
        f.write(f'  <polygon points="{p}"/>\n')
    f.write('</g>\n</svg>\n')
