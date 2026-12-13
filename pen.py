"""Exact broad-nib strokes: the outline swept by a straight nib held at a fixed angle
(the Minkowski sum of the nib and the path), as one SVG path.

A letter is a list of strokes, and the pen lifts between strokes. A stroke is a start
point followed by moves: `line(x, y)` goes straight to a point, `turn(cx, cy, degrees)`
goes round a centre through an angle (positive is clockwise on the screen). Where two
moves meet at an angle the path has a corner, a break; nothing more is needed for it.

How the outline is found:
  * Every move is cut into pieces whose sweep is simple. A straight move sweeps a
    parallelogram. An arc is cut wherever it runs along the nib (its tangent parallel to
    the nib); each part sweeps the region between the arc shifted by -h and by +h, closed
    by the nib at its two ends (h is half the nib, as a vector).
  * The letter is the union of these regions. Their edges, straight lines and circular
    arcs, are cut wherever they cross, and a piece of edge is kept when the letter is
    inked on one side of it and not on the other. The kept pieces are joined end to end
    into closed loops: the outline runs clockwise on the screen, any enclosed counter
    anticlockwise, so the SVG fill paints exactly the letter.
Every step is exact up to floating-point rounding: the outline is made of the true lines
and arcs, not of samples.
"""
import math

TOL = 1e-5          # points closer than this are the same point (tangent crossings are
                    # found to about a millionth: the square root of rounding error)
SIDE = 1e-4         # how far to either side of an edge it is tested for ink


class Nib:
    """A straight nib `width` long, held at `angle` degrees anticlockwise from the horizontal."""

    def __init__(self, width, angle):
        self.width, self.angle = width, angle
        a = math.radians(angle)
        self.h = (width / 2 * math.cos(a), -width / 2 * math.sin(a))   # half the nib; SVG's y points down


def line(x, y):
    return ("line", (x, y))


def turn(cx, cy, degrees):
    return ("turn", (cx, cy), degrees)


# ---- vectors ---------------------------------------------------------------------------

def add(p, q): return (p[0] + q[0], p[1] + q[1])
def sub(p, q): return (p[0] - q[0], p[1] - q[1])
def mul(p, k): return (p[0] * k, p[1] * k)
def dot(p, q): return p[0] * q[0] + p[1] * q[1]
def cross(p, q): return p[0] * q[1] - p[1] * q[0]
def norm(p): return math.hypot(p[0], p[1])
def close(p, q, tol=TOL): return abs(p[0] - q[0]) <= tol and abs(p[1] - q[1]) <= tol


# ---- edges -----------------------------------------------------------------------------
# A Line runs from p to q. An Arc runs round centre c at radius r from angle a0 to a1
# (radians, measured as on the screen: growing angles turn clockwise).

class Line:
    def __init__(self, p, q):
        self.p, self.q = p, q

    def at(self, t):
        return add(self.p, mul(sub(self.q, self.p), t))

    def direction(self, t):
        return sub(self.q, self.p)

    def param(self, pt):
        d = sub(self.q, self.p)
        return dot(sub(pt, self.p), d) / dot(d, d)

    def part(self, t0, t1):
        return Line(self.at(t0), self.at(t1))

    def reversed(self):
        return Line(self.q, self.p)


class Arc:
    def __init__(self, c, r, a0, a1):
        self.c, self.r, self.a0, self.a1 = c, r, a0, a1

    def angle(self, t):
        return self.a0 + t * (self.a1 - self.a0)

    def at(self, t):
        a = self.angle(t)
        return (self.c[0] + self.r * math.cos(a), self.c[1] + self.r * math.sin(a))

    def direction(self, t):
        a, s = self.angle(t), math.copysign(1.0, self.a1 - self.a0)
        return (-s * math.sin(a), s * math.cos(a))

    def param(self, pt):
        """Where a point on the circle lies along the arc (0 at its start, 1 at its end;
        outside 0 … 1 when it is not on the arc)."""
        sweep = self.a1 - self.a0
        off = (math.atan2(pt[1] - self.c[1], pt[0] - self.c[0]) - self.a0) * math.copysign(1.0, sweep)
        off %= 2 * math.pi
        if off > abs(sweep) + 1e-12 and 2 * math.pi - off < 1e-9:   # just before the start
            off -= 2 * math.pi
        return off / abs(sweep)

    def part(self, t0, t1):
        return Arc(self.c, self.r, self.angle(t0), self.angle(t1))

    def reversed(self):
        return Arc(self.c, self.r, self.a1, self.a0)


# ---- what one move sweeps --------------------------------------------------------------

class Sweep:
    """The region a piece of path sweeps: its edges, and a test for a point inside it."""

    def __init__(self, piece, h):
        self.piece, self.h = piece, h
        if isinstance(piece, Line):
            p, q = piece.p, piece.q
            self.edges = [Line(sub(p, h), sub(q, h)), Line(sub(q, h), add(q, h)),
                          Line(add(q, h), add(p, h)), Line(add(p, h), sub(p, h))]
        else:
            c, r, a0, a1 = piece.c, piece.r, piece.a0, piece.a1
            s, e = piece.at(0), piece.at(1)
            self.edges = [Arc(sub(c, h), r, a0, a1), Line(sub(e, h), add(e, h)),
                          Arc(add(c, h), r, a1, a0), Line(add(s, h), sub(s, h))]

    def contains(self, pt):
        """Is pt inked: does the nib, centred on pt, touch this piece of path?"""
        h = self.h
        if isinstance(self.piece, Line):
            d = sub(self.piece.q, self.piece.p)
            det = cross(d, h)
            if abs(det) < 1e-12:
                return False                                   # moved along its own edge: no area
            f = sub(pt, self.piece.p)
            s, t = cross(f, h) / det, cross(d, f) / det
            return 0 <= s <= 1 and -1 <= t <= 1
        c, r = self.piece.c, self.piece.r
        f = sub(pt, c)
        a, b, k = dot(h, h), -2 * dot(f, h), dot(f, f) - r * r  # |f - t h|^2 = r^2
        disc = b * b - 4 * a * k
        if disc < 0:
            return False
        for t in ((-b - math.sqrt(disc)) / (2 * a), (-b + math.sqrt(disc)) / (2 * a)):
            if -1 <= t <= 1 and 0 <= self.piece.param(sub(pt, mul(h, t))) <= 1:
                return True
        return False


def pieces(strokes, nib):
    """The letter's moves as simple pieces: lines, and arcs cut where they run along the nib."""
    along = math.atan2(nib.h[1], nib.h[0])                  # the nib's direction, as on the screen
    out = []
    for stroke in strokes:
        cur = stroke[0]
        for move in stroke[1:]:
            if move[0] == "line":
                out.append(Line(cur, move[1]))
                cur = move[1]
                continue
            c, deg = move[1], move[2]
            r = norm(sub(cur, c))
            a0 = math.atan2(cur[1] - c[1], cur[0] - c[0])
            arc = Arc(c, r, a0, a0 + math.radians(deg))
            # the tangent at angle a is parallel to the nib where a = along ± 90°, every 180°
            cuts = []
            for k in range(-4, 5):
                t = arc.param((c[0] + math.cos(along + math.pi / 2 + k * math.pi),
                               c[1] + math.sin(along + math.pi / 2 + k * math.pi)))
                if 1e-9 < t < 1 - 1e-9:
                    cuts.append(t)
            ts = [0.0] + sorted(set(round(t, 12) for t in cuts)) + [1.0]
            out += [arc.part(t0, t1) for t0, t1 in zip(ts, ts[1:])]
            cur = arc.at(1)
    return out


# ---- where edges cross -----------------------------------------------------------------

def crossings(e, f):
    """Parameters along e and along f at which they meet (with the ends of any stretch
    they share)."""
    te, tf = [], []

    def on_both(pt):
        a, b = e.param(pt), f.param(pt)
        if -1e-9 <= a <= 1 + 1e-9 and -1e-9 <= b <= 1 + 1e-9 and close(e.at(a), pt) and close(f.at(b), pt):
            te.append(a); tf.append(b)

    if isinstance(e, Line) and isinstance(f, Line):
        d, g = sub(e.q, e.p), sub(f.q, f.p)
        den = cross(d, g)
        if abs(den) < 1e-12 * norm(d) * norm(g):
            if abs(cross(sub(f.p, e.p), d)) < 1e-9 * norm(d):     # the same line: shared stretch
                for pt in (e.p, e.q, f.p, f.q):
                    on_both(pt)
        else:
            on_both(add(e.p, mul(d, cross(sub(f.p, e.p), g) / den)))
    elif isinstance(e, Arc) and isinstance(f, Arc):
        d = norm(sub(f.c, e.c))
        if d < 1e-9 and abs(e.r - f.r) < 1e-9:                    # the same circle: shared stretch
            for pt in (e.at(0), e.at(1), f.at(0), f.at(1)):
                on_both(pt)
        elif d > 1e-12 and abs(e.r - f.r) - 1e-9 <= d <= e.r + f.r + 1e-9:
            a = (e.r ** 2 - f.r ** 2 + d * d) / (2 * d)
            hh = math.sqrt(max(e.r ** 2 - a * a, 0.0))
            u = mul(sub(f.c, e.c), 1 / d)
            m = add(e.c, mul(u, a))
            for s in ((1, -1) if hh > 1e-12 else (1,)):
                on_both(add(m, mul((-u[1], u[0]), s * hh)))
    else:
        ln, arc = (e, f) if isinstance(e, Line) else (f, e)
        d, g = sub(ln.q, ln.p), sub(ln.p, arc.c)
        a, b, k = dot(d, d), 2 * dot(d, g), dot(g, g) - arc.r ** 2
        disc = b * b - 4 * a * k
        if disc >= -1e-9:
            sq = math.sqrt(max(disc, 0.0))
            for t in {(-b - sq) / (2 * a), (-b + sq) / (2 * a)}:
                on_both(ln.at(t))
    return te, tf


def split(edges):
    """Every edge cut at every point where another edge meets it."""
    cuts = [[] for _ in edges]
    for i in range(len(edges)):
        for j in range(i + 1, len(edges)):
            ti, tj = crossings(edges[i], edges[j])
            cuts[i] += ti; cuts[j] += tj
    out = []
    for e, ts in zip(edges, cuts):
        size = length(e)
        keep = [0.0]
        for t in sorted(t for t in ts if 0 < t < 1) + [1.0]:
            if (t - keep[-1]) * size > TOL:                 # no scraps of no length
                keep.append(t)
        keep[-1] = 1.0
        out += [e.part(t0, t1) for t0, t1 in zip(keep, keep[1:]) if (t1 - t0) * size > TOL]
    return out


def length(e):
    return norm(sub(e.q, e.p)) if isinstance(e, Line) else e.r * abs(e.a1 - e.a0)


# ---- the outline -----------------------------------------------------------------------

def outline(strokes, nib):
    """The letter's outline: closed loops of Line and Arc edges."""
    sweeps = [Sweep(p, nib.h) for p in pieces(strokes, nib)]
    sweeps = [s for s in sweeps if not (isinstance(s.piece, Line) and abs(cross(sub(s.piece.q, s.piece.p), nib.h)) < 1e-12)]

    def inked(pt):
        return any(s.contains(pt) for s in sweeps)

    kept = []
    for e in split([e for s in sweeps for e in s.edges]):
        m, d = e.at(0.5), e.direction(0.5)
        n = mul((-d[1], d[0]), SIDE / norm(d))               # to the right of travel, on the screen
        right, left = inked(add(m, n)), inked(sub(m, n))
        if right == left:
            continue                                          # inside the letter, or outside it
        e = e if right else e.reversed()                      # keep the ink on the right
        if not any(close(e.at(0), k.at(0)) and close(e.at(1), k.at(1)) and close(e.at(0.5), k.at(0.5)) for k in kept):
            kept.append(e)                                    # (a stroke retraced: one copy)
    loops = []
    while kept:
        loop = [kept.pop(0)]
        while not close(loop[-1].at(1), loop[0].at(0)):
            nxt = [k for k in kept if close(k.at(0), loop[-1].at(1))]
            if not nxt:
                raise ValueError("the outline does not close")
            d = loop[-1].direction(1)
            # where several edges leave one point, take the sharpest turn to the right
            best = max(nxt, key=lambda k: math.atan2(cross(d, k.direction(0)), dot(d, k.direction(0))))
            kept.remove(best)
            loop.append(best)
        loops.append(merge(loop))
    return loops


def merge(loop):
    """Join neighbouring edges that continue each other (a line in line, an arc on round)."""
    out = [loop[0]]
    for e in loop[1:]:
        p = out[-1]
        if isinstance(p, Line) and isinstance(e, Line) and abs(cross(sub(p.q, p.p), sub(e.q, e.p))) < 1e-9 * norm(sub(p.q, p.p)) * norm(sub(e.q, e.p)) and dot(sub(p.q, p.p), sub(e.q, e.p)) > 0:
            out[-1] = Line(p.p, e.q)
        elif isinstance(p, Arc) and isinstance(e, Arc) and close(p.c, e.c) and abs(p.r - e.r) < 1e-9 and (p.a1 - p.a0) * (e.a1 - e.a0) > 0:
            out[-1] = Arc(p.c, p.r, p.a0, p.a1 + (e.a1 - e.a0))
        else:
            out.append(e)
    return out


def svg_path(loops):
    """SVG path data for the loops: M, L, A and Z commands."""
    def xy(p):
        return f"{p[0]:.3f} {p[1]:.3f}"
    d = []
    for loop in loops:
        d.append(f"M {xy(loop[0].at(0))}")
        for e in loop:
            if isinstance(e, Line):
                d.append(f"L {xy(e.q)}")
            else:
                sweep = e.a1 - e.a0
                d.append(f"A {e.r:.3f} {e.r:.3f} 0 {int(abs(sweep) > math.pi)} {int(sweep > 0)} {xy(e.at(1))}")
        d.append("Z")
    return " ".join(d)


def write_svg(filename, strokes, nib, width, height):
    """The letter as one SVG path."""
    with open(filename, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">\n'
                f'  <path d="{svg_path(outline(strokes, nib))}" fill="black"/>\n'
                '</svg>\n')
