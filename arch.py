"""Sweep a broad nib along a stroke that goes straight up, turns over to the right in a
half circle, and comes straight down: the shoulder of an n or m. The pen angle stays
fixed throughout. The output is the stroke's exact outline (the Minkowski sum of the
nib and the path) as one closed SVG path of straight lines and circular arcs.

The nib is a straight edge from -h to +h. Its two tips trace the path shifted by -h and
by +h: along the stems two vertical lines each, and along the turn two circles of
radius R, centred at C - h and C + h (C is the centre of the turn). The outline is made
of pieces of these traces:

  outer edge   up the left stem on the -h trace, over the turn on the circle about
               C - h, then on the circle about C + h, and down the right stem on the +h
               trace. The two circles are joined by a straight run of the nib's own
               length, where the pen moves along its edge (the tangent there is the nib
               angle): it touches both circles, so the edge has no corner anywhere.
  inner edge   up the right stem on the -h trace, round the circle about C - h, then the
               circle about C + h, and down the left stem on the +h trace. A point under
               the turn stays unpainted only while the whole nib centred on it fits
               inside the turn, that is inside both circles, so the two inner arcs meet
               in one sharp corner: the circles' upper crossing.
  ends         the nib itself, where the stroke starts and ends.

Valid for a nib angle between 0 and 90 degrees and a turn wider than the nib (R > W/2).
"""
import math

W = 20                      # nib width
ANGLE = 30                  # nib angle, degrees anticlockwise from the horizontal
X = 40                      # the left stem
BOTTOM, TOP = 130, 60       # the stems run between these heights
R = 25                      # radius of the turn; the right stem is at X + 2R

def xy(p):
    return f"{p[0]:.3f} {p[1]:.3f}"


def arch_outline(x, bottom, top, r, w=W, angle=ANGLE):
    """The exact outline of one arch stroke as SVG path data: up a stem at x from
    bottom to top, over a half circle of radius r, down a stem at x + 2r. The outline
    runs clockwise on the screen, so outlines of several strokes in one path fill as
    their union."""
    assert 0 < angle < 90 and r > w / 2

    # SVG's y axis points down: a point at angle a (degrees, anticlockwise) on a circle
    # of radius r about (cx, cy) is (cx + r cos a, cy - r sin a)
    def on_circle(cx, cy, a):
        return cx + r * math.cos(math.radians(a)), cy - r * math.sin(math.radians(a))

    hx = w / 2 * math.cos(math.radians(angle))      # half the nib, as a vector
    hy = -w / 2 * math.sin(math.radians(angle))
    cx, cy = x + r, top                             # centre of the turn
    minus = (cx - hx, cy - hy)                      # centre of the -h tip's circle
    plus = (cx + hx, cy + hy)                       # centre of the +h tip's circle

    switch = angle + 90                             # where the turn runs along the nib
    d = math.sqrt(r ** 2 - (w / 2) ** 2)            # the circles cross this far from the centre
    corner = (cx + d * math.cos(math.radians(switch)), cy - d * math.sin(math.radians(switch)))

    # arcs: "A rx ry rotation large-arc sweep x y"; sweep 1 runs clockwise on the screen
    return " ".join([
        f"M {xy((x - hx, bottom - hy))}",                     # the nib where the stroke starts
        f"L {xy(on_circle(*minus, 180))}",                    # up the left stem, outer edge
        f"A {r} {r} 0 0 1 {xy(on_circle(*minus, switch))}",   # over the turn, outer edge
        f"L {xy(on_circle(*plus, switch))}",                  # the straight run: the nib along its edge
        f"A {r} {r} 0 0 1 {xy(on_circle(*plus, 0))}",         # on over the turn and down to the right
        f"L {xy((x + 2 * r + hx, bottom + hy))}",             # down the right stem, outer edge
        f"L {xy((x + 2 * r - hx, bottom - hy))}",             # the nib where the stroke ends
        f"L {xy(on_circle(*minus, 0))}",                      # up the right stem, inner edge
        f"A {r} {r} 0 0 0 {xy(corner)}",                      # under the turn to the sharp corner
        f"A {r} {r} 0 0 0 {xy(on_circle(*plus, 180))}",       # and down to the left stem
        f"L {xy((x + hx, bottom + hy))}",                     # down the left stem, inner edge
        "Z",
    ])


if __name__ == "__main__":
    with open("arch.svg", "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="130" height="150">\n'
                f'  <path d="{arch_outline(X, BOTTOM, TOP, R)}" fill="black"/>\n'
                '</svg>\n')
