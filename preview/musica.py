"""Preview: "Muſica / ſacra," -- the ſ, a, c and r forged after the manuscript's "ſacrum", the e
fitted to its "et", the o fitted to its "operū" and "ſtolas" (and the p's bite into it), an
improvised capital M, and a comma. Scratch bricks on top of letters.py; nothing here is in
letters.py.

Coordinates in the bricks are in nib widths, measured from a stem's centre line (right +) and
from a named line (down +), as the manuscript was measured."""
import math, os, re, subprocess, sys
from dataclasses import dataclass, field, replace
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repository
import letters, pen
from letters import Letter, Stem, Flag, WedgeSerif, FootArch, Arch, lead_in

TAN = math.tan(math.radians(30.0))


# ---- the nib carried from pose to pose ---------------------------------------------------------

def chain(f, poses, width=None):
    """One stroke through the nib's poses (x, y, angle): where the angle holds, the pen slides
    straight on; where it changes, the pen turns in the hand, a twist that carries the nib
    exactly from one pose to the next (round the one point the two poses share)."""
    h = f.hand
    x, y, a = poses[0]
    out = [pen.Nib(width or h.W, a, h.nib_thickness), (x, y)]
    for (x0, y0, a0), (x1, y1, a1) in zip(poses, poses[1:]):
        phi = a0 - a1
        if abs(phi) < 1e-9:
            out.append(pen.line(x1, y1))
            continue
        w = complex(math.cos(math.radians(phi)), math.sin(math.radians(phi)))
        pole = (complex(x0, y0) * w - complex(x1, y1)) / (w - 1)
        out.append(pen.twist(pole.real, pole.imag, phi))
    return out


def quad(p0, p1, p2, t):
    return tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2))


def sweep(p0, ctrl, p1, a0, a1, n, ease=1.0):
    """Poses along a curve from p0 to p1 (bent towards ctrl), the nib turning from a0 to a1;
    ease > 1 turns more of it early."""
    return [quad(p0, ctrl, p1, i / n) + (a0 + (a1 - a0) * (1 - (1 - i / n) ** ease),) for i in range(1, n + 1)]


def unit(a):
    """The nib's edge, lower-left corner to upper-right, one nib width long, at a degrees (y down)."""
    return (math.cos(math.radians(a)), -math.sin(math.radians(a)))


def edge(ll, ur):
    """A nib edge laid from its lower-left corner ll towards ur (nib widths): its angle, and how
    far past one nib width the pen must slide along it to reach ur."""
    d = (ur[0] - ll[0], ur[1] - ll[1])
    return math.degrees(math.atan2(-d[1], d[0])), math.hypot(*d) - 1.0


def arc3(p0, pm, p1):
    """The pen's move from p0 to p1 round the circle through pm."""
    ax, ay = p0; bx, by = pm; cx, cy = p1
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    c = (ux, uy)
    sweep_ = letters.angle(pen.sub(p0, c), pen.sub(pm, c)) + letters.angle(pen.sub(pm, c), pen.sub(p1, c))
    return pen.turn(ux, uy, math.degrees(sweep_))


class Frame2:
    """Points in nib widths from a stem's centre line and a named line."""
    def __init__(self, f):
        self.f, self.W = f, f.hand.W

    def __call__(self, col, dx, line, dy):
        return (self.f.x(col) + dx * self.W, self.f.y(line) + dy * self.W)


# ---- c: the back, and the head running on into the cap ----------------------------------------

@dataclass
class CTop:
    """The c's head and cap, one movement. The nib, turned to the angle of the head's edge,
    is set down where that edge leaves the back (ll: its lower-left corner), slides up along
    its own edge to the head's top (ur: its upper-right corner), and from there the hand
    carries it down and across the counter while the wrist turns it flat (to a1 degrees):
    the stroke is heavy where it leaves the head and runs out thin, its top a hollow curve.
    Before r (and its kin) the next letter's head takes the end into itself."""
    col: int = 0
    ll: tuple = (-0.49, 0.57)        # fitted to the manuscript's "cr"
    ur: tuple = (0.81, -0.54)
    ctrl: tuple = (0.62, 0.2)
    end: tuple = (1.99, 0.54)
    a1: float = 15.0
    n: int = 10
    ease: float = 0.5
    line: str = "xheight"
    stop: float = None               # where the end's rightmost ink stands, in nib widths from
                                     # the next column's centre line (None: end[0] as given)

    def end_point(self, f):
        """The end pose's point. With `stop`, its x is set so that the nib's rightmost corner
        there (the nib at a1, its width and thickness) stands exactly at the stop."""
        P = Frame2(f)
        x, y = P(self.col, self.end[0], self.line, self.end[1])
        if self.stop is not None:
            h, t = f.hand, math.radians(self.a1)
            reach = 0.5 * h.W * abs(math.cos(t)) + 0.5 * h.nib_thickness * abs(math.sin(t))
            x = f.x(self.col + 1) + self.stop * h.W - reach
        return x, y

    def start(self, f):
        P = Frame2(f)
        a, slide = edge(self.ll, self.ur)
        u = unit(a)
        A = (self.ll[0] + u[0] / 2, self.ll[1] + u[1] / 2)
        T = (self.ur[0] - u[0] / 2, self.ur[1] - u[1] / 2)
        return a, P(self.col, A[0], self.line, A[1]), P(self.col, T[0], self.line, T[1])

    def strokes(self, f):
        P = Frame2(f)
        a, A, T = self.start(f)
        ctrl, end = P(self.col, self.ctrl[0], self.line, self.ctrl[1]), self.end_point(f)
        poses = [A + (a,), T + (a,)] + sweep(T, ctrl, end, a, self.a1, self.n, self.ease)
        return [chain(f, poses)]


@dataclass
class LongFoot:
    """The hand's foot (as WedgeSerif: from a little left of the stem's centre, low on the stem,
    a cut down to the baseline at the entry angle, a turn, and a flick out at the exit angle),
    its flick run on up along the nib's edge across the counter as the bottom of a bowl: into
    the stem of column `far` (into=True, the a's lower bowl), or until its ink meets that
    column's left edge (into=False, the c: in a word, the next letter's foot)."""
    col: int = 0
    far: int = 1
    into: bool = True

    def strokes(self, f):
        h, W = f.hand, f.hand.W
        entry, exit_ = math.radians(h.entry), math.radians(h.exit)
        fx, fy = h.foot
        x0, y0 = f.x(self.col, fx), f.y("baseline", fy)                  # the pen comes down
        x1, y1 = x0 + fy * W / math.tan(entry), f.y("baseline")           # cut to the baseline
        xe = f.x(self.far) if self.into else f.x(self.far) - h.stem
        return [[(x0, y0), pen.line(x1, y1), pen.line(xe, y1 - (xe - x1) * math.tan(exit_))]]


@dataclass
class CBack:
    """The c's back: from the head's pose the pen comes down, turning back to the pen angle,
    down column `col` to where the foot begins; the foot's flick runs on up along the nib's
    edge across the counter, its ink ending at the next column's left edge."""
    col: int = 0
    top: CTop = field(default_factory=CTop)

    def strokes(self, f):
        h = f.hand
        a, A, _ = self.top.start(f)
        x0 = f.x(self.col)
        bottom = f.y("baseline") - h.foot[1] * h.W
        return [chain(f, [A + (a,), (x0, A[1] + 0.3 * h.W, h.nib_angle)]) + [pen.line(x0, bottom)]] \
            + LongFoot(self.col, self.col + 1, into=False).strokes(f)


# ---- e: the c's back and head, the eye closed by a tongue --------------------------------

@dataclass
class ETongue:
    """The e's tongue: the quill tilted onto its corner, a hairline from the cap's end down to
    the left into the back, closing the eye. It lands `end` (x nib widths from the column; y a
    share of the x-height down from it)."""
    col: int = 0
    top: CTop = None
    end: tuple = (0.34, 0.53)        # fitted to the manuscript's "et"
    contact: float = 0.34

    def strokes(self, f):
        h = f.hand
        p0 = self.top.end_point(f)
        p1 = Frame2(f)(self.col, self.end[0], "xheight", self.end[1] * h.x_height)
        return [[h.tilted(self.contact), p0, pen.line(*p1)]]


# ---- ſ: the turned nib's arm over the stem ------------------------------------------------

@dataclass
class STop:
    """The long s's top, one movement with the nib turned steep: set down at the nub (ll,
    its lower-left corner, by the stem's left edge), slid up along its own edge to the top
    (ur), then carried across in the thick arm to the tip; lifted there, its edge leaves the
    arm's end cut back down-left, the beak. Heights from the ink's top (the ascender's)."""
    col: int = 0
    ll: tuple = (-0.48, 1.42)        # fitted to the manuscript's long s
    ur: tuple = (0.52, -0.01)
    tip: tuple = (1.55, 0.18)
    top_dy: float = -0.4             # the ink's top, nib widths above the ascender line (down +)

    def pose(self, f):
        a, slide = edge(self.ll, self.ur)
        u = unit(a)
        P = Frame2(f)
        N = P(self.col, self.ll[0] + u[0] / 2, "ascender", self.top_dy + self.ll[1] + u[1] / 2)
        T = P(self.col, self.ur[0] - u[0] / 2, "ascender", self.top_dy + self.ur[1] - u[1] / 2)
        R = P(self.col, self.tip[0] - u[0] / 2, "ascender", self.top_dy + self.tip[1] - u[1] / 2)
        return a, N, T, R

    def strokes(self, f):
        a, N, T, R = self.pose(f)
        return [chain(f, [N + (a,), T + (a,), R + (a,)])]


@dataclass
class SStem:
    """The long s's stem: from the top's first pose, turning back to the pen angle on the
    way down, then down column `col` to its foot."""
    col: int = 0
    top: STop = field(default_factory=STop)
    turn_at: float = 0.37            # nib widths below the first pose where the nib is back at the pen angle

    def strokes(self, f):
        h = f.hand
        a, N, _, _ = self.top.pose(f)
        x0 = f.x(self.col)
        bottom = f.y("baseline") - h.foot[1] * h.W
        return [chain(f, [N + (a,), (x0, N[1] + self.turn_at * h.W, h.nib_angle)]) + [pen.line(x0, bottom)]] \
            + WedgeSerif(self.col).strokes(f)


# ---- a: the roof, the hairline, the waist -----------------------------------------------

@dataclass
class ARoof:
    """The a's head and right stem, one stroke: the nib, turned to the head's edge, set down
    over the left column (ll), slid up to the peak (ur), then carried down-right into the
    top of column `col` while turning back to the pen angle, and on down the stem."""
    col: int = 1
    ll: tuple = (-1.43, 0.24)        # fitted to the manuscript's a
    ur: tuple = (-0.64, -0.57)
    dip: float = 0.35
    n: int = 10
    line: str = "xheight"

    def strokes(self, f):
        h, P = f.hand, Frame2(f)
        a, slide = edge(self.ll, self.ur)
        u = unit(a)
        A = P(self.col, self.ll[0] + u[0] / 2, self.line, self.ll[1] + u[1] / 2)
        T = P(self.col, self.ur[0] - u[0] / 2, self.line, self.ur[1] - u[1] / 2)
        S = P(self.col, 0.0, self.line, self.dip)
        mid = ((T[0] + S[0]) / 2, (T[1] + S[1]) / 2)
        poses = [A + (a,), T + (a,)] + sweep(T, mid, S, a, h.nib_angle, self.n)
        bottom = f.y("baseline") - h.foot[1] * h.W
        return [chain(f, poses) + [pen.line(f.x(self.col), bottom)]] + WedgeSerif(self.col).strokes(f)


@dataclass
class AHair:
    """The hairline that closes the a's upper counter: the quill tilted onto its corner, drawn
    down from under the roof, bowing out to the left, and round into the waist."""
    col: int = 0
    start: tuple = (0.42, 0.19)      # nib widths from the x-height line (fitted)
    mid: tuple = (0.26, 0.18)        # x in nib widths, y as a share of the x-height
    end: tuple = (0.72, 0.35)
    contact: float = 0.34

    def strokes(self, f):
        h, P = f.hand, Frame2(f)
        xh = h.x_height
        p0, pm, p1 = (P(self.col, self.start[0], "xheight", self.start[1]),
                      P(self.col, self.mid[0], "xheight", self.mid[1] * xh), P(self.col, self.end[0], "xheight", self.end[1] * xh))
        return [[h.tilted(self.contact), p0, arc3(p0, pm, p1)]]


@dataclass
class AWaist:
    """The a's lower bowl: from inside the right stem the pen draws the waist back to the left
    and turns down the left column to where the foot begins; the foot's flick runs on up along
    the nib's edge into the right stem."""
    col: int = 0
    far: int = 1
    waist: float = 0.39              # how far down the x-height the waist runs (a share of it)

    def strokes(self, f):
        h = f.hand
        x0, x1, base = f.x(self.col), f.x(self.far), f.y("baseline")
        yw = f.y("xheight") + self.waist * h.x_height * h.W
        bottom = base - h.foot[1] * h.W
        return [[(x1, yw), pen.line(x0, yw), pen.line(x0, bottom)]] + LongFoot(self.col, self.far).strokes(f)


# ---- r: the arm -------------------------------------------------------------------------

@dataclass
class RArm:
    """The r's arm: a hairline pulled up along the nib's edge from the stem to the arm's start,
    and a short heavy stroke down to the right."""
    col: int = 0
    start: tuple = (0.95, -0.06)     # fitted to the manuscript's r
    length: float = 0.88
    slope: float = 53.5

    def strokes(self, f):
        P = Frame2(f)
        q0 = P(self.col, self.start[0], "xheight", self.start[1])
        s = math.radians(self.slope)
        q1 = (q0[0] + self.length * f.hand.W * math.cos(s), q0[1] + self.length * f.hand.W * math.sin(s))
        return [[lead_in(f, self.col, q0), pen.line(*q0), pen.line(*q1)]]


# ---- the comma --------------------------------------------------------------------------

@dataclass
class Comma:
    """The punctus, a diamond: the full nib set down a little above the baseline and drawn a
    short way down to the right, as the r's arm is; and from under it a tail drawn down to the
    left with the quill tilted onto its corner."""
    col: int = 0
    dab: tuple = (-0.2, -0.55)       # nib widths from the column and the baseline (down +)
    length: float = 0.5
    slope: float = 55.0
    tail: tuple = ((0.05, -0.05), (-0.05, 0.45), (-0.45, 0.85))
    contact: float = 0.3

    def strokes(self, f):
        h, P = f.hand, Frame2(f)
        d0 = P(self.col, self.dab[0], "baseline", self.dab[1])
        s = math.radians(self.slope)
        d1 = (d0[0] + self.length * h.W * math.cos(s), d0[1] + self.length * h.W * math.sin(s))
        t0, tm, t1 = (P(self.col, x, "baseline", y) for x, y in self.tail)
        return [[d0, pen.line(*d1)], [h.tilted(self.contact), t0, arc3(t0, tm, t1)]]


class Narrow(Letter):
    """A letter of `cols` columns whose advance is set apart (a mark: less than a stem's room)."""
    def __init__(self, bricks, cols=1, advance=None):
        super().__init__(bricks)
        self.cols, self.adv = cols, advance

    def columns(self):
        return self.cols

    def advance(self, hand):
        return super().advance(hand) if self.adv is None else self.adv * hand.W


FREE_CAP = dict(ctrl=(0.55, 0.3), end=(1.1, 0.4), a1=0.0, ease=1.0, n=12)


def c_letter(free=False, **kw):
    """c, its cap joined (run on into the next letter's head, as before r) or free (turned flat
    and run out to a tip, standing alone or before a letter whose head stands off)."""
    ct = CTop(**dict(FREE_CAP if free else {}, **kw))
    return Narrow([CBack(top=ct), ct])


E_CAP = dict(FREE_CAP, end=(1.36, 0.68), a1=19.5)   # fitted to the manuscript's "et"


def e_letter(stop=False):
    """e: the c's back and head, its cap run on across to the next column, where the next
    letter's stem takes it in (in the manuscript's "et", the t's); the tongue drops from the
    cap's end to the back, so that the eye is an open triangle. With `stop`, before a letter
    with no stem to take it, the cap ends at the edge of its own room."""
    ct = CTop(**dict(E_CAP, stop=-0.433 if stop else None))
    return Narrow([CBack(top=ct), ct, ETongue(top=ct)])


# ---- o: a hexagon two columns wide, and the p's bite into it ----------------------------------

def o_point(f, col, fy, entry):
    """The o's point: its foot's cut starts on column `col` (at the hand's foot, fy nib widths
    up) and runs down at `entry` degrees to the baseline, where it lands."""
    h = f.hand
    return f.x(col, h.foot[0]) + fy * h.W / math.tan(math.radians(entry)), f.y("baseline")


def o_meet(f, left, right, fy, entry):
    """Where the flick from the o's point, below column `left`, meets the centre line of column
    `right`, rising along the nib's edge."""
    xp, yp = o_point(f, left, fy, entry)
    return yp - (f.x(right) - xp) * math.tan(math.radians(f.hand.exit))


@dataclass
class OFoot:
    """The o's bottom: from the foot of its left side (column `left`) the cut down to its
    point, and the flick up into its right side (column `right`)."""
    left: int = 0
    right: int = 1
    fy: float = 0.82                 # nib widths above the baseline: where the cut starts
    entry: float = 27.4              # the cut's angle below the horizontal

    def strokes(self, f):
        start = (f.x(self.left, f.hand.foot[0]), f.y("baseline", self.fy))
        return [[start, pen.line(*o_point(f, self.left, self.fy, self.entry)),
                 pen.line(f.x(self.right), o_meet(f, self.left, self.right, self.fy, self.entry))]]


@dataclass
class ORoof:
    """The o's roof and right side, one stroke: the nib, turned to the roof's edge, set down
    over the left column (ll, its lower-left corner), slid up to the peak (ur), carried down
    into the top of column `col` while it turns back to the pen angle, and on down the right
    side until it meets the foot's flick. Points in nib widths from column `col` and the
    x-height (down +)."""
    col: int = 1
    ll: tuple = (-2.35, 0.07)
    ur: tuple = (-0.92, -0.41)       # the peak: its ink level with the minims' heads
    dip: float = 0.23                # where the right side's top meets column `col`
    n: int = 10
    foot: OFoot = field(default_factory=OFoot)

    def start(self, f):
        P = Frame2(f)
        a, _ = edge(self.ll, self.ur)
        u = unit(a)
        A = P(self.col, self.ll[0] + u[0] / 2, "xheight", self.ll[1] + u[1] / 2)
        T = P(self.col, self.ur[0] - u[0] / 2, "xheight", self.ur[1] - u[1] / 2)
        return a, A, T

    def strokes(self, f):
        h, P = f.hand, Frame2(f)
        a, A, T = self.start(f)
        S = P(self.col, 0.0, "xheight", self.dip)
        mid = ((T[0] + S[0]) / 2, (T[1] + S[1]) / 2)
        poses = [A + (a,), T + (a,)] + sweep(T, mid, S, a, h.nib_angle, self.n)
        end = o_meet(f, self.col - 1, self.col, self.foot.fy, self.foot.entry)
        return [chain(f, poses) + [pen.line(f.x(self.col), end)]]


@dataclass
class OLeft:
    """The o's left side: from the roof's first pose the pen comes down, turning back to the
    pen angle, down column `col` to where the foot begins; then the foot."""
    col: int = 0
    roof: ORoof = field(default_factory=ORoof)
    turn_at: float = 0.3

    def strokes(self, f):
        a, A, _ = self.roof.start(f)
        x0, foot = f.x(self.col), self.roof.foot
        side = chain(f, [A + (a,), (x0, A[1] + self.turn_at * f.hand.W, f.hand.nib_angle)])
        return [side + [pen.line(x0, f.y("baseline", foot.fy))]] + foot.strokes(f)


def o_letter():
    """o, fitted to the manuscript's o's in "operū" and "ſtolas" (o_fit.py), its peak held
    level with the minims' heads."""
    roof = ORoof()
    return Letter([OLeft(roof=roof), roof])


@dataclass
class OBittenRoof:
    """The roof of an o bitten by the p before it: from the top of the upright they share,
    under its head, straight across and down to the o's right side (the nib at the pen
    angle), and on down that side to the foot's flick."""
    left: int = 0
    right: int = 1
    dip: float = ORoof.dip
    foot: OFoot = field(default_factory=OFoot)

    def strokes(self, f):
        end = o_meet(f, self.left, self.right, self.foot.fy, self.foot.entry)
        return [[(f.x(self.left), f.y("xheight")), pen.line(f.x(self.right), f.y("xheight", -self.dip)),
                 pen.line(f.x(self.right), end)]]


class Biting(Letter):
    """A letter that bites into the next: its last column is the next letter's first, the
    upright they share written on the same line by both."""
    def advance(self, hand):
        return (self.columns() - 1) * hand.pitch


def bitten_o():
    """The o after a biting p: its left side is the p's right upright, head and all; it keeps
    its own roof, run down from that head, and its own bottom."""
    return Letter([OBittenRoof(), OFoot()])


def alphabet(**over):
    a = dict(letters.ALPHABET)
    ct = CTop()
    st = STop()
    a.update({
        "c": Narrow([CBack(top=ct), ct]),
        "ſ": Narrow([SStem(top=st), st]),
        "a": Letter([ARoof(), AHair(), AWaist()]),
        "e": e_letter(),
        "ė": e_letter(stop=True),
        "r": Narrow([Stem(0), RArm()]),
        "o": o_letter(),
        "ṗ": Biting(letters.ALPHABET["p"].bricks),     # p biting into a p or an o
        "ǒ": bitten_o(),                                # the o it bites
        ",": Narrow([Comma()], advance=1.4),
    })
    a.update(over)
    return a


# ---- rendering ----------------------------------------------------------------------------

def outline_lines(lines, hand, alpha, x0=None, lead=9.5):
    """The strokes of several lines, set one below the other `lead` nib widths apart."""
    x0 = 1.5 * hand.W if x0 is None else x0
    strokes, frames, right = [], [], 0.0
    for i, text in enumerate(lines):
        s, fr, r = letters.assemble(text, hand, x0=x0, baseline=i * lead * hand.W, alphabet=alpha)
        strokes += s
        frames += fr
        right = max(right, r)
    return strokes, frames, right


def render_lines(name, lines, hand, alpha, scale, lead=9.5, pad=0.8, guides=True, fence=False, ink="black"):
    strokes, frames, right = outline_lines(lines, hand, alpha, lead=lead)
    loops = pen.outline(strokes, hand.nib())
    ys = [e.at(t / 8)[1] for l in loops for e in l for t in range(9)]
    top, bottom = min(ys) - pad * hand.W, max(ys) + pad * hand.W
    width = right + 1.5 * hand.W
    w, hh = width * scale, (bottom - top) * scale
    g = ""
    if guides:
        for i in range(len(lines)):
            for n in ("xheight", "baseline"):
                y = i * lead * hand.W - hand.heights[n]
                g += f'<line x1="0" x2="{width:.2f}" y1="{y:.2f}" y2="{y:.2f}"/>'
    fl = ""
    if fence:
        fl = "".join(f'<line x1="{fr.x(c):.2f}" x2="{fr.x(c):.2f}" y1="{fr.y0 - hand.heights["ascender"]:.2f}" '
                     f'y2="{fr.y0 + 0.5 * hand.W:.2f}"/>'
                     for ch, fr, adv in frames for c in range(alpha[ch].columns()))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{hh:.0f}" '
           f'viewBox="0 {top:.2f} {width:.2f} {bottom - top:.2f}">\n'
           f'  <rect x="0" y="{top:.2f}" width="{width:.2f}" height="{bottom - top:.2f}" fill="white"/>\n'
           f'  <g stroke="#2a78d6" stroke-width="{1.2 / scale:.2f}" opacity="0.35">{g}</g>\n'
           f'  <g stroke="#d04040" stroke-width="{2.0 / scale:.2f}" opacity="0.35">{fl}</g>\n'
           f'  <path d="{pen.svg_path(loops)}" fill="{ink}"/>\n</svg>\n')
    open(name + ".svg", "w").write(svg)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={w:.0f},{hh:.0f}", "--default-background-color=FFFFFFFF",
                    f"--screenshot={name}.png", "file://" + os.path.abspath(name + ".svg")], capture_output=True)
    return Image.open(name + ".png").convert("RGB"), len(loops)


if __name__ == "__main__":
    hand = letters.Hand()
    im, n = render_lines("musica_try", ["ſacra,", "ſacrum"], hand, alphabet(), 2.0, fence=True)
    print(im.size, n, "loops")


# ---- the capital M (improvised) -----------------------------------------------------------

@dataclass(frozen=True)
class CapHand(letters.Hand):
    cap: float = 2.0                 # nib widths: how far capitals rise above the x-height

    @property
    def heights(self):
        d = dict(super().heights)
        d["cap"] = (self.x_height + self.cap) * self.W
        return d


def fillet(points, r):
    """The pen's moves along the polyline through `points`, each corner rounded by a circle of
    radius r touching both its sides (or the largest that fits)."""
    out = []
    for i in range(1, len(points) - 1):
        p, q, s = points[i - 1], points[i], points[i + 1]
        u, v = pen.sub(p, q), pen.sub(s, q)
        lu, lv = pen.norm(u), pen.norm(v)
        u, v = pen.mul(u, 1 / lu), pen.mul(v, 1 / lv)
        half = math.acos(max(-1.0, min(1.0, pen.dot(u, v)))) / 2
        if half < 1e-6 or abs(half - math.pi / 2) < 1e-6:
            out.append(pen.line(*q))
            continue
        rr = min(r, 0.45 * min(lu, lv) * math.tan(half))
        d = rr / math.tan(half)
        a, b = pen.add(q, pen.mul(u, d)), pen.add(q, pen.mul(v, d))
        bis = pen.add(u, v)
        c = pen.add(q, pen.mul(bis, (rr / math.sin(half)) / pen.norm(bis)))
        out.append(pen.line(*a))
        out.append(pen.turn(*c, math.degrees(letters.angle(pen.sub(a, c), pen.sub(b, c)))))
    out.append(pen.line(*points[-1]))
    return out


@dataclass
class MBow:
    """The M's left side: a heavy bow, one stroke from the top, out to the left and down, and
    round at the bottom into a flick up along the nib's edge. kind "broken": three straight
    runs joined by knees of radius `knee` (the Quadrata's way with curves); "round": one arc."""
    col: int = 0
    kind: str = "broken"
    top: tuple = (0.5, 0.1)          # nib widths from the column and the cap line
    out: float = -0.5                # how far left of the column the bow stands
    shoulder: float = 1.1            # nib widths below the cap line where the bow stands upright
    hip: float = 1.0                 # nib widths above the baseline where it leaves the upright
    bottom: tuple = (0.35, 0.0)      # from the column and the baseline
    flick: float = 0.8
    knee: float = 0.45

    def strokes(self, f):
        W, P = f.hand.W, Frame2(f)
        s = P(self.col, self.top[0], "cap", self.top[1])
        b = P(self.col, self.bottom[0], "baseline", -self.bottom[1])
        fl = (b[0] + self.flick * W, b[1] - self.flick * W * TAN)
        if self.kind == "round":
            mid = P(self.col, self.out, "baseline", -(f.hand.heights["cap"] / W) / 2)
            return [[s, arc3(s, mid, b), pen.line(*fl)]]
        p1 = P(self.col, self.out, "cap", self.shoulder)
        p2 = P(self.col, self.out, "baseline", -self.hip)
        return [[s] + fillet([s, p1, p2, b, fl], self.knee * W)]


@dataclass
class MOrnament:
    """A hairline drawn down the bow's counter with the quill tilted onto its corner, and a dab
    of the full nib halfway down it: the Textura capital's thin second line."""
    col: int = 0
    x: float = 0.75
    top: float = 1.6                 # nib widths below the cap line
    bottom: float = 1.4              # nib widths above the baseline
    dab: bool = True
    contact: float = 0.25

    def strokes(self, f):
        h, P = f.hand, Frame2(f)
        a, b = P(self.col, self.x, "cap", self.top), P(self.col, self.x, "baseline", -self.bottom)
        out = [[h.tilted(self.contact), a, pen.line(*b)]]
        if self.dab:
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            out.append([(m[0] - 0.08 * h.W, m[1] - 0.2 * h.W), pen.line(m[0] + 0.08 * h.W, m[1] + 0.2 * h.W)])
        return out


def capital_m(kind="broken", ornament=True, **kw):
    bricks = [MBow(kind=kind, **kw), Arch(0, 1, at="cap"), Stem(1, top="cap"), Arch(1, 2, at="cap"), Stem(2, top="cap")]
    if ornament:
        bricks.append(MOrnament())
    return Letter(bricks)


def capital_m2(kind="broken", ornament=False, roof=None, **kw):
    """M with heavy roofs: the bow hangs from the first roof's start (as the a's hairline does),
    and each stem's head is a roof begun over the column before it."""
    roof = roof or dict(ll=(-1.45, 0.25), ur=(-0.6, -0.57), dip=0.28)
    bow = dict(top=(0.5, 0.55), out=-0.5, shoulder=1.6)
    bow.update(kw)
    bricks = [MBow(kind=kind, **bow), ARoof(col=1, line="cap", **roof), ARoof(col=2, line="cap", **roof)]
    if ornament:
        bricks.append(MOrnament(dab=False, x=0.7, top=1.9, bottom=1.5))
    return Letter(bricks)


JOINS_C = set("rinmuptl")            # letters whose first stem's head takes the c's cap into itself
JOINS_E = JOINS_C | set("bh")        # letters with a stem at the x-height to take the e's cap
BITTEN_BY_P = set("po")              # letters the p bites into: its right upright is their left


def contextual(text):
    """c before a letter that takes its cap: the joined c; elsewhere the free one (written ϲ).
    e before a letter that takes its cap, or at a word's end, where nothing follows: the full
    head; before any other letter, the cap stopped at the edge of its room (written ė).
    p before a p or an o bites into it (written ṗ): its right upright, head and all, is the
    next letter's left, so the heads and the points both run on one pitch apart; the o it
    bites (written ǒ) keeps its own roof and bottom."""
    def form(i, ch):
        nxt = text[i + 1] if i + 1 < len(text) else " "
        prv = text[i - 1] if i else " "
        if ch == "c" and nxt not in JOINS_C:
            return "ϲ"
        if ch == "e" and nxt != " " and nxt not in JOINS_E:
            return "ė"
        if ch == "p" and nxt in BITTEN_BY_P:
            return "ṗ"
        if ch == "o" and prv == "p":
            return "ǒ"
        return ch
    return "".join(form(i, ch) for i, ch in enumerate(text))


def piece_alphabet(m_kind="broken", **over):
    a = alphabet(M=capital_m2(m_kind))
    a["ϲ"] = c_letter(free=True)
    a.update(over)
    return a
