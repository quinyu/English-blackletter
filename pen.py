"""Exact broad-nib strokes: the outline swept by a nib held at a fixed angle (the
Minkowski sum of the nib and the path), or turning in the hand, as one SVG path.

The nib is a thin rectangle: an edge `width` long at `angle`, and `thickness` across it,
so that a stroke drawn along the edge (a hairline) still leaves a trace. With no
thickness it is a bare edge.

A letter is a list of strokes, and the pen lifts between strokes. A stroke is a start
point followed by moves: `line(x, y)` goes straight to a point, `turn(cx, cy, degrees)`
goes round a centre through an angle (positive is clockwise on the screen), the nib
keeping its angle. Where two moves meet at an angle the path has a corner, a break;
nothing more is needed for it. A stroke may begin with a Nib of its own, for a stroke
made another way, such as with the quill tilted onto its corner (a narrower contact, the
same thickness).

The pen can also turn in the hand: `twist(cx, cy, degrees)` carries the nib round a
centre as if fixed to a spoke, so that it turns through the same angle as it goes. With
the centre on one of the nib's corners it is a pivot on that corner; on the nib's own
centre, a turn in place; at the centre of a curve the nib follows, it keeps its angle to
the path (an arched hairline, with the nib turned to run along it). The moves after a
twist are made with the nib as the twist left it.

How the outline is found:
  * A point is inked when the nib, centred on it, touches the path: for each straight
    move or arc, an exact test (does it cross the nib's edges, or lie within it).
  * The outline is made of two kinds of edge, and of nothing else. Along the path, each
    corner of the nib traces a copy of the path, shifted by that corner. And the nib's
    own edges, wherever the pen stops (at the ends of each move) or slides along one of
    them (where an arc's tangent runs parallel to it); everywhere else the nib moves
    across its edges and leaves ink on both sides. In a twist every point of the nib
    goes round the one centre, so the edges are arcs about it: those of the corners
    (the farthest reach) and of each edge's point nearest the centre (the nearest), and
    the nib's edges where the twist begins and ends. A point is inked by a twist when,
    carried back round the centre through the twist, it meets the nib where it began.
  * These candidate edges, straight lines and circular arcs, are cut wherever they
    cross, and a piece is kept when there is ink on one side of it and not on the
    other. The kept pieces are joined end to end into closed loops: the outline runs
    clockwise on the screen, any enclosed counter anticlockwise, so the SVG fill paints
    exactly the letter.
Every step is exact up to floating-point rounding: the outline is made of the true lines
and arcs, not of samples.
"""
import math

TOL = 1e-5          # points closer than this are the same point (tangent crossings are
                    # found to about a millionth: the square root of rounding error)
SIDE = 1e-4         # how far to either side of an edge it is tested for ink


class Nib:
    """A nib `width` long and `thickness` across, its edge held at `angle` degrees
    anticlockwise from the horizontal."""

    def __init__(self, width, angle, thickness=0.0):
        self.width, self.angle, self.thickness = width, angle, thickness
        a = math.radians(angle)
        # half the nib along its edge, and half across it (SVG's y points down)
        self.h = (width / 2 * math.cos(a), -width / 2 * math.sin(a))
        self.k = (thickness / 2 * math.sin(a), thickness / 2 * math.cos(a))
        h, k = self.h, self.k
        self.corners = [(h[0] + k[0], h[1] + k[1]), (h[0] - k[0], h[1] - k[1]),
                        (-h[0] - k[0], -h[1] - k[1]), (-h[0] + k[0], -h[1] + k[1])]

    def turned(self, degrees):
        """The same nib, turned `degrees` clockwise on the screen."""
        return Nib(self.width, self.angle - degrees, self.thickness)

    def holds(self, centre, pt):
        """Does the nib, centred on `centre`, cover pt?"""
        u = (self.h[0] / norm(self.h), self.h[1] / norm(self.h))
        d = sub(pt, centre)
        return abs(dot(d, u)) <= self.width / 2 and abs(dot(d, (-u[1], u[0]))) <= self.thickness / 2

    def edges_at(self, pt):
        """The nib's outline, centred on pt (no edges of no length)."""
        c = [(pt[0] + x, pt[1] + y) for x, y in self.corners]
        return [Line(c[i], c[(i + 1) % 4]) for i in range(4) if not close(c[i], c[(i + 1) % 4], 1e-12)]

    def directions(self):
        """The directions of the nib's edges, as angles on the screen."""
        out = [math.atan2(self.h[1], self.h[0])]
        if self.thickness > 0:
            out.append(math.atan2(self.k[1], self.k[0]))
        return out


def line(x, y):
    return ("line", (x, y))


def turn(cx, cy, degrees):
    return ("turn", (cx, cy), degrees)


def twist(cx, cy, degrees):
    return ("twist", (cx, cy), degrees)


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


def rotate(pt, c, a):
    """pt carried round c through a radians (clockwise on the screen when positive)."""
    d = sub(pt, c)
    return (c[0] + d[0] * math.cos(a) - d[1] * math.sin(a), c[1] + d[0] * math.sin(a) + d[1] * math.cos(a))


class Swing:
    """A twist: the nib, centred on p and held as `nib`, carried rigidly round c through
    `sweep` radians, so that it turns through that angle as it goes."""

    def __init__(self, c, p, nib, sweep):
        self.c, self.p, self.nib, self.sweep = c, p, nib, sweep

    def at(self, t):
        return rotate(self.p, self.c, t * self.sweep)

    def arc(self, pt, sweep):
        """The arc pt runs along when carried round the centre through `sweep`."""
        a = math.atan2(pt[1] - self.c[1], pt[0] - self.c[0])
        return Arc(self.c, norm(sub(pt, self.c)), a, a + sweep)

    def candidates(self):
        out = []
        corners = [add(self.p, v) for v in self.nib.corners]
        for v in corners:                                     # the farthest reach: the corners
            out.append(self.arc(v, self.sweep))
        for a, b in zip(corners, corners[1:] + corners[:1]):  # the nearest: each edge's foot
            d = sub(b, a)
            if dot(d, d) > 1e-24:
                t = dot(sub(self.c, a), d) / dot(d, d)
                if 1e-9 < t < 1 - 1e-9:
                    out.append(self.arc(add(a, mul(d, t)), self.sweep))
        out += self.nib.edges_at(self.p)                      # where it begins and ends
        out += self.nib.turned(math.degrees(self.sweep)).edges_at(self.at(1))
        return out

    def inks(self, pt):
        """Is pt covered by the nib at some moment of the twist? Carried back round the
        centre through the twist, it must meet the nib where the twist began."""
        if norm(sub(pt, self.c)) < 1e-12:
            return self.nib.holds(self.p, pt)
        back = self.arc(pt, -self.sweep)
        if self.nib.holds(self.p, back.at(0)) or self.nib.holds(self.p, back.at(1)):
            return True
        return any(crossings(back, e)[0] for e in self.nib.edges_at(self.p))


# ---- what the nib sweeps ---------------------------------------------------------------

def pieces(strokes, nib=None):
    """The letter's moves as Line, Arc and Swing pieces, each with the nib that draws it
    (the stroke's own, or `nib`, as turned by any twist before it)."""
    out = []
    for stroke in strokes:
        own = stroke[0] if isinstance(stroke[0], Nib) else nib
        stroke = stroke[1:] if isinstance(stroke[0], Nib) else stroke
        cur = stroke[0]
        for move in stroke[1:]:
            if move[0] == "line":
                out.append((Line(cur, move[1]), own))
                cur = move[1]
            elif move[0] == "turn":
                c, deg = move[1], move[2]
                a0 = math.atan2(cur[1] - c[1], cur[0] - c[0])
                arc = Arc(c, norm(sub(cur, c)), a0, a0 + math.radians(deg))
                out.append((arc, own))
                cur = arc.at(1)
            else:
                swing = Swing(move[1], cur, own, math.radians(move[2]))
                out.append((swing, own))
                cur, own = swing.at(1), own.turned(move[2])
    return out


def stops(piece, nib):
    """Where the nib's own edges may be part of the outline: the ends of the piece, and
    the points of an arc where its tangent runs parallel to an edge of the nib."""
    out = [piece.at(0), piece.at(1)]
    if isinstance(piece, Arc):
        for d in nib.directions():
            for m in range(-4, 5):
                a = d + math.pi / 2 + m * math.pi            # the tangent at angle a runs along d
                t = piece.param((piece.c[0] + math.cos(a), piece.c[1] + math.sin(a)))
                if 0 < t < 1:
                    out.append(piece.at(t))
    return out


def candidates(piece, nib):
    """Every edge the outline can be made of, for one piece of path."""
    if isinstance(piece, Swing):
        return [e for e in piece.candidates() if length(e) > TOL]
    out = []
    for v in nib.corners:                                     # the corners' traces
        if isinstance(piece, Line):
            out.append(Line(add(piece.p, v), add(piece.q, v)))
        else:
            out.append(Arc(add(piece.c, v), piece.r, piece.a0, piece.a1))
    for pt in stops(piece, nib):                              # the nib where it stops or slides
        out += nib.edges_at(pt)
    return [e for e in out if length(e) > TOL]


def touches(piece, pt, nib):
    """Does the nib, centred on pt, touch this piece of path? (For a twist: does the
    turning nib cover pt?)"""
    if isinstance(piece, Swing):
        return piece.inks(pt)
    u = (nib.h[0] / norm(nib.h), nib.h[1] / norm(nib.h))
    w = (-u[1], u[0])
    for end in (piece.at(0), piece.at(1)):                    # an end within the nib
        d = sub(end, pt)
        if abs(dot(d, u)) <= nib.width / 2 and abs(dot(d, w)) <= nib.thickness / 2:
            return True
    for e in nib.edges_at(pt):                                # the piece crossing its outline
        if crossings(piece, e)[0]:
            return True
    return False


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
            # within rounding of touching (inside or out), they touch at one point: not
            # two points a hair apart, which would leave a scrap too thin to test for ink
            tangent = min(e.r + f.r - d, d - abs(e.r - f.r)) <= 1e-9
            hh = 0.0 if tangent else math.sqrt(max(e.r ** 2 - a * a, 0.0))
            u = mul(sub(f.c, e.c), 1 / d)
            m = add(e.c, mul(u, a))
            for s in ((1, -1) if hh > 1e-12 else (1,)):
                on_both(add(m, mul((-u[1], u[0]), s * hh)))
    else:
        ln, arc = (e, f) if isinstance(e, Line) else (f, e)
        u = mul(sub(ln.q, ln.p), 1 / norm(sub(ln.q, ln.p)))
        g = sub(arc.c, ln.p)
        along, off = dot(g, u), cross(u, g)            # the centre's foot on the line, its distance off it
        if abs(off) <= arc.r + 1e-9:
            # within rounding of a tangent, they touch at the foot: one point (see above)
            s = 0.0 if arc.r - abs(off) <= 1e-9 else math.sqrt(arc.r ** 2 - off ** 2)
            for t in {along - s, along + s}:
                on_both(add(ln.p, mul(u, t)))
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
    if isinstance(e, Swing):                                  # how far its farthest corner goes
        return max(norm(sub(add(e.p, v), e.c)) for v in e.nib.corners) * abs(e.sweep)
    return norm(sub(e.q, e.p)) if isinstance(e, Line) else e.r * abs(e.a1 - e.a0)


# ---- the outline -----------------------------------------------------------------------

def outline(strokes, nib):
    """The letter's outline: closed loops of Line and Arc edges. `nib` draws every
    stroke that does not bring its own."""
    path = [(p, n) for p, n in pieces(strokes, nib) if length(p) > TOL]

    def inked(pt):
        return any(touches(p, pt, n) for p, n in path)

    kept = []
    for e in split([e for p, n in path for e in candidates(p, n)]):
        m, d = e.at(0.5), e.direction(0.5)
        n = mul((-d[1], d[0]), SIDE / norm(d))               # to the right of travel, on the screen
        right, left = inked(add(m, n)), inked(sub(m, n))
        if right == left:
            continue                                          # inside the letter, or outside it
        e = e if right else e.reversed()                      # keep the ink on the right
        if not any(close(e.at(0), k.at(0)) and close(e.at(1), k.at(1)) and close(e.at(0.5), k.at(0.5)) for k in kept):
            kept.append(e)                                    # (an edge found twice: one copy)

    # Where two edges run closer together than the ink test can see (a sliver thinner
    # than SIDE between them), a stretch of outline can be found twice, along two routes
    # a hair apart, or once whole and once in pieces. Such a second route lies along the
    # outline, within the test's reach of it: its loose ends are cut back, and what is
    # left of it once the loops are made is dropped. Any other loose end, or route that
    # does not close, is an error.
    def along(e, edges):
        return all(any(distance(e.at(t), k) <= 10 * SIDE for k in edges if k is not e) for t in (0, 0.5, 1))

    def ins(pt): return sum(close(k.at(1), pt) for k in kept)
    def outs(pt): return sum(close(k.at(0), pt) for k in kept)

    loose = True
    while loose:
        loose = [e for e in kept if not ins(e.at(0)) or not outs(e.at(1))]
        for e in loose:
            if not along(e, kept):
                raise ValueError("the outline does not close")
            kept.remove(e)
    loops, spare = [], []
    while kept:
        # begin where as many edges arrive as leave: on the outline, not on a second route
        first = next((k for k in kept if ins(k.at(0)) == outs(k.at(0))), kept[0])
        kept.remove(first)
        loop = [first]
        while not close(loop[-1].at(1), loop[0].at(0)):
            nxt = [k for k in kept if close(k.at(0), loop[-1].at(1))]
            if not nxt:
                spare += loop                                 # a route that does not close
                break
            d = loop[-1].direction(1)
            # where several edges leave one point, take the sharpest turn to the right
            best = max(nxt, key=lambda k: math.atan2(cross(d, k.direction(0)), dot(d, k.direction(0))))
            kept.remove(best)
            loop.append(best)
        else:
            loops.append(merge(loop))
    for e in spare:
        if not along(e, [k for loop in loops for k in loop]):
            raise ValueError("the outline does not close")
    return loops


def distance(pt, e):
    """How far pt is from the edge e."""
    if isinstance(e, Line):
        return norm(sub(pt, e.at(min(max(e.param(pt), 0.0), 1.0))))
    if 0 <= e.param(pt) <= 1:
        return abs(norm(sub(pt, e.c)) - e.r)
    return min(norm(sub(pt, e.at(0))), norm(sub(pt, e.at(1))))


def join(p, e):
    """p and e as one edge, if e continues p (a line in line, an arc on round), else None."""
    if isinstance(p, Line) and isinstance(e, Line):
        d, f = sub(p.q, p.p), sub(e.q, e.p)
        if abs(cross(d, f)) < 1e-9 * norm(d) * norm(f) and dot(d, f) > 0:
            return Line(p.p, e.q)
    elif isinstance(p, Arc) and isinstance(e, Arc):
        if close(p.c, e.c) and abs(p.r - e.r) < 1e-9 and (p.a1 - p.a0) * (e.a1 - e.a0) > 0:
            return Arc(p.c, p.r, p.a0, p.a1 + (e.a1 - e.a0))
    return None


def merge(loop):
    """Join neighbouring edges that continue each other, round the whole loop."""
    out = [loop[0]]
    for e in loop[1:]:
        j = join(out[-1], e)
        if j:
            out[-1] = j
        else:
            out.append(e)
    while len(out) > 1:                                       # where the loop closes on itself
        j = join(out[-1], out[0])
        if not j:
            break
        out = [j] + out[1:-1]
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
