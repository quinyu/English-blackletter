"""Sweep a broad nib along one vertical line and write the stroke as an SVG.

The nib is a straight edge of width W held at ANGLE degrees from the horizontal.
Moved along a straight line it sweeps a parallelogram: the nib where the line
starts, the nib where it ends, and the two edges its tips draw in between.
"""
import math

W = 20                      # nib width
ANGLE = 30                  # nib angle, degrees anticlockwise from the horizontal
X, Y0, Y1 = 50, 20, 120     # the line: from (X, Y0) down to (X, Y1)

# half the nib, as a vector (SVG's y axis points down, hence the minus)
dx = W / 2 * math.cos(math.radians(ANGLE))
dy = -W / 2 * math.sin(math.radians(ANGLE))

corners = [(X - dx, Y0 - dy), (X + dx, Y0 + dy),   # the nib at the start
           (X + dx, Y1 + dy), (X - dx, Y1 - dy)]   # the nib at the end
points = " ".join(f"{x:.2f},{y:.2f}" for x, y in corners)

with open("stroke.svg", "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="140">\n'
            f'  <polygon points="{points}" fill="black"/>\n'
            '</svg>\n')
