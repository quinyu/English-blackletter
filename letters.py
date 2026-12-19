"""The assembly layer: letters built from modular strokes, like bricks, on anchor points.

Three things, kept apart:

  Hand      the nib and the metrics, in nib widths: x-height, the counter (the white
            between two stems), the side bearings, and the sizes of the flag, the foot
            and the shoulder. A vertical stroke is W·cos(angle) wide, so stems stand
            counter + that apart. And the scribe's ways with the serifs: the pen's
            entry angle (the foot's cut down to the baseline), its exit angle (the flick
            out of the foot), and how far a flag dips into its stem.
  bricks    the strokes, each defined once: Stem, Arch, FootArch, Bowl, Floor,
            WedgeSerif, Flag, Bar, Tittle. A brick knows its place only through
            anchors: a stem column (0 is the letter's first stem) and a named height
            ("baseline", "xheight"), each with an optional offset in nib widths (the
            named heights are the Hand's: the baseline, the x-height, the ascender and
            descender lines, and the bowl: where a bowl's bottom hairline reaches the
            right-hand column). A Stem brings its Flag and WedgeSerif with it, unless
            told otherwise. A brick may also look at the letter that follows: the t's
            Bar runs on into the next letter of its word, and hooks down at the word's
            end.
  ALPHABET  each letter as a list of bricks: an n is Stem + Arch + Stem, an m is
            Stem + Arch + Stem + Arch + Stem, a u is Stem + Stem, the first stem's
            foot flicking on up into the second, an h is an n whose first stem rises
            to the ascender, an l a lone stem that does. b, d and q are each one
            Stem and one Bowl: the stem rises to the ascender (b, d) or drops to the
            descender (q), and the bowl springs from it to the right (b) or to the
            left (d, q). The d's ascender leans back over its bowl. A p is an n whose
            first stem drops to the descender, its bowl closed at the foot by a Floor:
            a light stroke that leaves the first stem level, dives to a point on the
            baseline and flicks up into the second stem, which ends there. So every
            upright of the p stands a full minim, and its point keeps the bottom's
            zig-zag.

A letter's frame turns anchors into points. Its left bearing is the letter's left
edge; its first stem stands one bearing to the right of it; its right bearing is one
bearing past its last stem, and the next letter starts there. With both bearings half a
counter, the white between letters equals the white inside them: the even fence of
Textura Quadrata. The bricks' strokes all go to the exact engine (pen.py), which unions
them: a brick can end exactly where the next begins (the u's first foot on the next
Stem), and their meeting is a sharp corner. Where the pen does not lift between two
bricks, they are one stroke: an Arch, the shoulder, leads into the head of the Stem it
reaches, and that stem draws it as the start of its own stroke.

Run:  python3 letters.py [TEXT ...]   → specimen.svg (default: n m i t u h l b d p q plumb quid),
      with the anchors
"""
import math
import sys
from dataclasses import dataclass, field, replace

import pen


# ---- the hand --------------------------------------------------------------------------

@dataclass(frozen=True)
class Hand:
    """The proportions are the manuscript's ("ſacrum"): with its nib 30 px wide, its stems
    are 28 px wide and stand 53 px apart, centre to centre, and a minim stands 123 px tall
    from the top of its head to the point of its foot; the ſ rises 38 px above the minims.
    That word has no descenders; for now they reach as far as the ascenders rise."""
    nib_width: float = 20.0
    nib_angle: float = 30.0         # degrees from the horizontal
    nib_thickness: float = 2.0      # what a hairline along the nib's edge leaves
    x_height: float = 3.4           # nib widths
    counter: float = 0.9            # nib widths: white between neighbouring stems
    bearing: float = 0.45           # nib widths: white each side of a letter (half a counter)
    flag: tuple = (-0.45, 0.15)     # nib widths: the flag starts this far left of and above the stem's top
    flag_dip: float = 0.0           # nib widths: how far a flag runs on down into the stem, merging with it
    foot: tuple = (-0.15, 0.35)     # nib widths: the foot starts this far right of (here: left of) the
                                    # stem's centre and this far above the baseline; low enough that its
                                    # flick leaves clear white before the next stem's foot
    serif_entry: float = None       # degrees below the horizontal: the foot's cut down to the baseline
                                    # (None: the pen angle)
    serif_exit: float = None        # degrees above the horizontal: the flick out of the foot (None: the
                                    # pen angle, so that it is a pure hairline along the nib's edge)
    foot_tail: float = 0.3          # nib widths: how long the flick is
    ascender: float = 1.25          # nib widths: how far ascenders (h, l, b, d) rise above the x-height
    descender: float = 1.25         # nib widths: how far descenders (p, q) reach below the baseline
    bowl_knee: float = 0.5          # nib widths: the radius of a bowl's knees, where the pen turns onto
                                    # and off its far side (0: broken knees, sharp as the joins)
    bowl_bow: float = 0.15          # nib widths: how far a bowl's top and bottom hairlines bow out from
                                    # the counter (the sagitta; negative: in; 0: straight)

    @property
    def W(self):
        return self.nib_width

    @property
    def stem(self):
        """How wide a vertical stroke is."""
        return self.W * math.cos(math.radians(self.nib_angle))

    @property
    def pitch(self):
        """Stem to stem, centre to centre."""
        return self.counter * self.W + self.stem

    @property
    def heights(self):
        """The named heights anchors refer to, above the baseline. The bowl is one
        shoulder's rise (a hairline along the nib's edge across one pitch) above the
        baseline: where a bowl's bottom hairline that leaves one column on the baseline
        reaches the next."""
        W = self.W
        return {"baseline": 0.0, "xheight": self.x_height * W,
                "ascender": (self.x_height + self.ascender) * W, "descender": -self.descender * W,
                "bowl": self.pitch * math.tan(math.radians(self.nib_angle))}

    @property
    def entry(self):
        return self.nib_angle if self.serif_entry is None else self.serif_entry

    @property
    def exit(self):
        return self.nib_angle if self.serif_exit is None else self.serif_exit

    def nib(self):
        return pen.Nib(self.W, self.nib_angle, self.nib_thickness)

    def tilted(self, width):
        """The quill tilted onto a corner: a contact `width` nib widths across, as thick
        as the flat quill's, at the same angle."""
        return pen.Nib(width * self.W, self.nib_angle, self.nib_thickness)


@dataclass
class Frame:
    """Where a letter stands: its left bearing at x0, its baseline at y0 (SVG coordinates,
    y down). Turns anchors into points."""
    hand: Hand
    x0: float
    y0: float

    def x(self, col, dx=0.0):
        """The centre line of stem `col`, moved dx nib widths."""
        h = self.hand
        return self.x0 + h.bearing * h.W + h.stem / 2 + col * h.pitch + dx * h.W

    def y(self, at, dy=0.0):
        """The named height, raised dy nib widths."""
        return self.y0 - (self.hand.heights[at] + dy * self.hand.W)


# ---- the bricks ------------------------------------------------------------------------

@dataclass
class Flag:
    """The head: a short stroke onto the top of a stem. With a dip (nib widths; None: the
    hand's) it runs on down into the stem instead of stopping at its top; as a stem's
    head, the pen then goes straight on down the stem, so that head and stem merge into
    one stroke. dx moves it sideways (nib widths), onto the top of a leaning stem."""
    col: int = 0
    at: str = "xheight"
    dy: float = 0.0
    dip: float = None
    dx: float = 0.0

    def merges(self, hand):
        return (hand.flag_dip if self.dip is None else self.dip) > 0

    def strokes(self, f):
        W = f.hand.W
        dip = f.hand.flag_dip if self.dip is None else self.dip
        x, y, (fx, fy) = f.x(self.col, self.dx), f.y(self.at, self.dy), f.hand.flag
        return [[(x + fx * W, y - fy * W), pen.line(x, y + dip * W)]]


@dataclass
class WedgeSerif:
    """The foot: a separate stroke that starts a little left of the stem's centre, low on
    the stem, cuts down to the baseline at the entry angle, and there turns (a break) and
    flicks out to the right at the exit angle in a short tail. Angles in degrees (None:
    the hand's).

    With a column `to`, the flick runs on up at the exit angle into that column's stem,
    the bottom of the counter between them (the u's first foot): the foot keeps its own
    shape, a spur to the left and its point under the stem, and the white above it comes
    down to a V."""
    col: int = 0
    at: str = "baseline"
    entry: float = None
    exit: float = None
    to: int = None

    def point(self, f):
        """Where the cut reaches the baseline: the foot's point, the turn into the flick."""
        h = f.hand
        entry = math.radians(h.entry if self.entry is None else self.entry)
        fx, fy = h.foot
        return f.x(self.col, fx) + fy * h.W / math.tan(entry), f.y(self.at)

    def strokes(self, f):
        h, W = f.hand, f.hand.W
        exit_ = math.radians(h.exit if self.exit is None else self.exit)
        fx, fy = h.foot
        x0, y0 = f.x(self.col, fx), f.y(self.at, fy)                     # the pen comes down
        x1, y1 = self.point(f)                                            # cut to the baseline
        if self.to is None:
            x2, y2 = x1 + h.foot_tail * W * math.cos(exit_), y1 - h.foot_tail * W * math.sin(exit_)
        else:
            x2 = f.x(self.to)
            y2 = y1 - (x2 - x1) * math.tan(exit_)
        return [[(x0, y0), pen.line(x1, y1), pen.line(x2, y2)]]           # and the flick


@dataclass
class Stem:
    """A vertical stroke in column `col`, from `top` down to `bottom` (named heights,
    raised by top_dy / bottom_dy nib widths), with a head and a foot: brick templates
    that the stem places at its own top and bottom (e.g. head=Flag(dip=0.3)); None for
    none.

    With a lean (degrees), the stem above the height `bend` leans back to the left
    that far from upright, its head with it, and stands upright below: one stroke that
    turns at the bend (as the d's ascender leans back over its bowl).

    Led by an Arch (the shoulder into this stem), the stroke begins on the Arch's left
    stem: the pen pulls the hairline up along the nib's edge to where this stem's head
    begins, makes the head, and goes on down, all without a lift.

    Closed by a Floor (a bowl's floor that flicks up into this stem), the stem ends where
    the flick meets it, and has no foot."""
    col: int
    top: str = "xheight"
    top_dy: float = 0.0
    bottom: str = "baseline"
    bottom_dy: float = 0.0
    head: Flag = field(default_factory=Flag)
    foot: WedgeSerif = field(default_factory=WedgeSerif)
    lean: float = 0.0
    bend: str = "xheight"

    def strokes(self, f, lead=None, floor=None):
        x = f.x(self.col)
        top = f.y(self.top, self.top_dy)
        foot = None if floor else self.foot
        if floor:
            bottom = floor.meet(f)[1]
        else:
            bottom = f.y(self.bottom, self.bottom_dy) - (f.hand.foot[1] * f.hand.W if foot else 0.0)
        spine = [(x, top), (x, bottom)]
        if self.lean:
            bend = f.y(self.bend)
            spine = [(x - (bend - top) * math.tan(math.radians(self.lean)), top), (x, bend), (x, bottom)]
        down = [pen.line(*p) for p in spine[1:]]
        out, first = [], [spine[0]]                  # the pen's way in, down to the top of the spine
        if self.head:
            dx = (spine[0][0] - x) / f.hand.W
            head = replace(self.head, col=self.col, at=self.top, dy=self.top_dy, dx=dx).strokes(f)
            if lead or (isinstance(self.head, Flag) and self.head.merges(f.hand)):
                # the pen does not lift: it makes the head (a dipping flag runs on into the
                # stem) and goes on down, so head and stem are one stroke with one top
                start, (_, end) = head[0][0], head[0][1]
                first = [start, end]
            else:
                out += head
        if lead:
            first = [lead_in(f, lead.left, first[0])] + first
        out.append([first[0]] + [pen.line(*p) for p in first[1:]] + down)
        if foot:
            out += replace(foot, col=self.col, at=self.bottom).strokes(f)
        return out


def lead_in(f, left, to):
    """Where on the centre line of stem `left` a hairline must leave it to arrive at the
    point `to` along the nib's edge."""
    x0 = f.x(left)
    return (x0, to[1] + (to[0] - x0) * math.tan(math.radians(f.hand.nib_angle)))


@dataclass
class Arch:
    """The broken shoulder, as the pen makes it: set on stem `left`, it pulls a hairline
    up along the nib's edge to where the head of stem `right` begins (that stem's top at
    the height `at`), and goes on, without a lift, into the head and down the stem. So
    where the hairline leaves stem `left` is not chosen: it is where a line at the pen
    angle back from the head's start meets it. Under the shoulder, hairline and head
    meet in a sharp corner.

    In a letter with a Stem in column `right`, that stem draws the Arch as the start of
    its own stroke; alone, an Arch draws its hairline, to where a hand's flag would
    begin."""
    left: int
    right: int
    at: str = "xheight"

    def strokes(self, f):
        fx, fy = f.hand.flag
        end = (f.x(self.right, fx), f.y(self.at) - fy * f.hand.W)
        return [[lead_in(f, self.left, end), pen.line(*end)]]


@dataclass
class FootArch:
    """The foot shoulder: the pen comes down stem `left` to the height `at`, turns
    sharply there, and rises in a hairline along the nib's edge to stem `right`, joining
    it partway up. A bowl's bottom hairline runs where one would. (The u no longer uses
    it: its first stem keeps its foot, whose flick runs on into the second.)"""
    left: int
    right: int
    at: str = "baseline"

    def strokes(self, f):
        x0, x1, y = f.x(self.left), f.x(self.right), f.y(self.at)
        rise = (x1 - x0) * math.tan(math.radians(f.hand.nib_angle))
        return [[(x0, y), pen.line(x1, y - rise)]]


@dataclass
class Floor:
    """A bowl closed at the foot, as the manuscript's p's are, in one light stroke: the pen
    enters `spur` nib widths left of stem `left`, `height` nib widths above the baseline,
    runs level to `run` right of that stem, dives along the foot's cut (the entry angle)
    to a point on the baseline, and flicks up along the nib's edge (the exit angle) into
    stem `right`. That stem draws no foot: it ends where the flick meets it. The level run
    is the counter's floor; the point stands on the baseline with every foot's, so the
    zig-zag of points along the bottom runs on unbroken under the bowl. Fitted to the p's
    of "templū" and "operū" (preview/p_fit.py)."""
    left: int
    right: int
    spur: float = 0.3
    height: float = 0.68
    run: float = 0.15

    def point(self, f):
        """Where the dive reaches the baseline."""
        dx = self.height * f.hand.W / math.tan(math.radians(f.hand.entry))
        return f.x(self.left, self.run) + dx, f.y("baseline")

    def meet(self, f):
        """Where the flick meets the centre line of stem `right`: that stem's end."""
        xp, yp = self.point(f)
        x = f.x(self.right)
        return x, yp - (x - xp) * math.tan(math.radians(f.hand.exit))

    def strokes(self, f):
        y = f.y("baseline", self.height)
        return [[(f.x(self.left, -self.spur), y), pen.line(f.x(self.left, self.run), y),
                 pen.line(*self.point(f)), pen.line(*self.meet(f))]]


def angle(a, b):
    """The angle from vector a round to vector b, radians, clockwise on the screen > 0."""
    return math.atan2(pen.cross(a, b), pen.dot(a, b))


class Hairline:
    """A bowl's top or bottom, from p to q: straight, or bowed `bow` (the sagitta, how
    far its middle stands off the straight line) away from the point `inside`, as an
    arc of a circle (negative: towards it)."""

    def __init__(self, p, q, bow, inside):
        self.p, self.q, self.bow = p, q, bow
        d, m = pen.sub(q, p), pen.mul(pen.add(p, q), 0.5)
        L = pen.norm(d)
        n = (-d[1] / L, d[0] / L)
        self.out = n if pen.dot(n, pen.sub(m, inside)) > 0 else pen.mul(n, -1)   # away from inside
        self.straight = abs(bow) < 1e-9
        if not self.straight:
            self.R = (L * L / 4 + bow * bow) / (2 * abs(bow))
            self.O = pen.sub(m, pen.mul(self.out, (L * L / 4 - bow * bow) / (2 * bow)))

    def param(self, pt):
        """Where a point on it lies, from 0 at p to 1 at q."""
        if self.straight:
            d = pen.sub(self.q, self.p)
            return pen.dot(pen.sub(pt, self.p), d) / pen.dot(d, d)
        a = pen.sub(self.p, self.O)
        return angle(a, pen.sub(pt, self.O)) / angle(a, pen.sub(self.q, self.O))

    def move(self, a, b):
        """The pen's move along it, from a to b."""
        if self.straight:
            return pen.line(*b)
        return pen.turn(*self.O, math.degrees(angle(pen.sub(a, self.O), pen.sub(b, self.O))))

    def knee(self, x, side, r):
        """The circle of radius r that touches both this and the upright line through x,
        on the counter's side of each (side: +1 if the counter lies to the right of the
        line, -1 to the left): its centre, where it touches this, and where it touches
        the line. None if there is no such circle."""
        cx, n = x + side * r, pen.mul(self.out, -1)
        cy = self.p[1] + (r - (cx - self.p[0]) * n[0]) / n[1]          # as if straight
        if not self.straight:
            # inside the circle when it bows out (its centre is on the counter's side),
            # outside it when it bows in; of the two places, the one by the corner
            D = self.R - r if self.bow > 0 else self.R + r
            if D * D < (cx - self.O[0]) ** 2:
                return None
            s = math.sqrt(D * D - (cx - self.O[0]) ** 2)
            cy = min(self.O[1] - s, self.O[1] + s, key=lambda y: abs(y - cy))
        c = (cx, cy)
        if self.straight:
            t = pen.sub(c, pen.mul(n, r))
        else:
            u = pen.sub(c, self.O)
            t = pen.add(self.O, pen.mul(u, self.R / pen.norm(u)))
        return c, t, (x, cy)


@dataclass
class Bowl:
    """The bowl of b, d and q: one stroke out of stem `col` and back into it, round
    column `far` (to its right for b and p, to its left for d and q).

    A broad-nib bowl, not a compass circle: the pen angle leans it. Its top and bottom
    are hairlines rising along the nib's edge, where an Arch and a FootArch between the
    two columns would be, so they leave the stem and rejoin it at about the pen angle,
    never along it: both joins are sharp corners, whatever the bow and the knees.

    The hairlines bow out from the counter by `bow` nib widths (the sagitta; None: the
    hand's; negative: in; 0: straight), as gentle arcs through the same ends. A bowed
    hairline leaves the stem steeper than the nib's edge and so swells a little there:
    the nib's own modulation, thinnest in the middle where it runs along the edge.

    The far side is upright, a stem's width, and the pen turns onto and off it round two
    knees of radius `knee` nib widths (None: the hand's), each touching the far side and
    its hairline, straight or bowed. The knees are not alike: the pen turns about
    90° + angle round one and 90° − angle round the other, so one is a broad curve and
    the other nearly a corner. At 0 both knees are broken; past the largest radius that
    fits, they take the largest, and the far side is all curve.

    The top hairline reaches the right-hand column at `top`, the bottom one at
    `bottom`, the bowl height, so that it leaves the left-hand column on the
    baseline.

    With `foot` (a bowl to the right of a stem that has the hand's foot: the b), the
    bottom is the foot's flick carried on: it runs straight down along the flick's
    line onto the foot's point, so that the stem's corner gives way to a spur to the
    left and a point under the stem, and the far side comes down to meet it.

    `low_knee` gives the lower knee a radius of its own (None: as the upper one; 0:
    broken, and with `foot` the whole bottom is a hexagon: the spur, the point, the
    hairline, the corner)."""
    col: int
    far: int
    top: str = "xheight"
    bottom: str = "bowl"
    knee: float = None
    bow: float = None
    foot: bool = False
    low_knee: float = None

    def strokes(self, f):
        h = f.hand
        left, right = sorted((self.col, self.far))
        xl, xr = f.x(left), f.x(right)
        rise = (xr - xl) * math.tan(math.radians(h.nib_angle))
        yt, yb = f.y(self.top), f.y(self.bottom)
        side = {left: ((xl, yt + rise), (xl, yb + rise)), right: ((xr, yt), (xr, yb))}
        (s0, s1), (k0, k1) = side[self.col], side[self.far]   # the joins on the stem, the knees
        middle = ((xl + xr) / 2, (yt + yb + rise) / 2)
        bow = (h.bowl_bow if self.bow is None else self.bow) * h.W
        low_bow = bow
        if self.foot:                                                 # onto the foot's point, along the flick
            s1 = WedgeSerif(self.col).point(f)
            k1 = (k1[0], s1[1] - (k1[0] - s1[0]) * math.tan(math.radians(h.exit)))
            low_bow = 0.0
        top, bottom = Hairline(s0, k0, bow, middle), Hairline(k1, s1, low_bow, middle)
        x, inward = k0[0], (1 if self.col > self.far else -1)

        def knees(s):
            a, b = top.knee(x, inward, s * r_top), bottom.knee(x, inward, s * r_low)
            fits = (a and b and -1e-9 <= top.param(a[1]) <= 1 + 1e-9 and -1e-9 <= bottom.param(b[1]) <= 1 + 1e-9
                    and a[2][1] <= b[2][1] + 1e-9)                   # on their hairlines, in order down the side
            return (a, b) if fits else None

        r_top = (h.bowl_knee if self.knee is None else self.knee) * h.W
        r_low = r_top if self.low_knee is None else self.low_knee * h.W
        s = 1.0
        if not knees(s):                                              # the largest that fits
            lo, hi = 0.0, s
            for _ in range(60):
                lo, hi = ((lo + hi) / 2, hi) if knees((lo + hi) / 2) else (lo, (lo + hi) / 2)
            s = lo
        (ca, ta, fa), (cb, tb, fb) = knees(s)
        stroke = [s0, top.move(s0, ta)]
        if s * r_top > 0:
            stroke.append(pen.turn(*ca, math.degrees(angle(pen.sub(ta, ca), pen.sub(fa, ca)))))
        stroke.append(pen.line(*fb))
        if s * r_low > 0:
            stroke.append(pen.turn(*cb, math.degrees(angle(pen.sub(fb, cb), pen.sub(tb, cb)))))
        stroke.append(bottom.move(tb, s1))
        return [stroke]


@dataclass
class Tittle:
    """The stroke over an i, as a scribe at speed makes it: the nib turned to run along
    the stroke, so that only a hairline shows, and carried round a slight arch, the pen
    already on its way down to the next letter. It sets off at `start` degrees above the
    horizontal and turns `sweep` degrees clockwise round a curve of radius `radius` nib
    widths, the pen turning in the hand as it goes so that the nib keeps running along
    the curve. Its middle stands dy nib widths above the x-height, dx right of the stem.

    The turn must be at least the angle the nib's own width spans at that radius:
    turned less, the nib's straight edge never reaches the middle of the curve's
    outside, and leaves a dent there."""
    col: int = 0
    dy: float = 1.2
    dx: float = 0.1
    start: float = 55.0
    sweep: float = 65.0
    radius: float = 1.0

    def strokes(self, f):
        h, W = f.hand, f.hand.W
        a = math.radians(self.start)
        c = (self.radius * W * math.sin(a), self.radius * W * math.cos(a))   # to the right of travel
        mid = pen.rotate((0.0, 0.0), c, math.radians(self.sweep) / 2)
        shift = pen.sub((f.x(self.col, self.dx), f.y("xheight", self.dy)), mid)
        return [[pen.Nib(W, self.start, h.nib_thickness), shift, pen.twist(*pen.add(c, shift), self.sweep)]]


@dataclass
class Bar:
    """The t's bar: a stroke of its own, drawn after the stem. The pen sets down on the
    centre of stem `col` (where the nib is lost in the stem) and moves straight across
    to the right, the nib at the pen angle, so the bar is half a nib width thick; dy
    nib widths below the x-height its top edge lies on the line.

    What follows decides its end. Within a word (`after`, the next letter, takes it)
    the bar runs on into the next letter's first column and the pen stops on its
    centre line, where the nib at the pen angle covers a stem's width exactly: the
    bar's end is lost in the stem (or the top) it meets, and the two letters are
    joined. The manuscript joins whatever follows, minims too: "templū", "thesau",
    "centum", "ſtolas", "[ar]genta", "ſacerdota". At a word's end the bar runs on `end`
    nib widths past its own stem and the pen pulls down to the left, hook_angle degrees
    below the horizontal, `hook` nib widths: a small hook that hangs below the bar's
    end. The bar's length is fitted to "et" twice and "Et"; the hook is measured on
    them (it hangs 0.2 to 0.5 nib widths below the bar)."""
    col: int = 0
    dy: float = 0.25
    end: float = 1.55
    hook_angle: float = 60.0
    hook: float = 0.44

    def strokes(self, f, after=None):
        W = f.hand.W
        x, y = f.x(self.col), f.y("xheight") + self.dy * W
        if after is not None and after.takes_bar():
            return [[(x, y), pen.line(f.x(self.col + 1), y)]]
        x1, a = x + self.end * W, math.radians(self.hook_angle)
        return [[(x, y), pen.line(x1, y),
                 pen.line(x1 - self.hook * W * math.cos(a), y + self.hook * W * math.sin(a))]]


# ---- letters ---------------------------------------------------------------------------

@dataclass
class Letter:
    bricks: list = field(default_factory=list)
    mark: bool = False              # a mark (punctuation), not a letter: it stands apart

    def columns(self):
        cols = [getattr(b, a) for b in self.bricks for a in ("col", "left", "right", "far") if hasattr(b, a)]
        return max(cols) + 1

    def advance(self, hand):
        """Left bearing to right bearing: the next letter's left bearing."""
        return 2 * hand.bearing * hand.W + hand.stem + (self.columns() - 1) * hand.pitch

    def takes_bar(self):
        """Whether a t's bar before it runs on into it. Every letter of the hand begins at
        the x-height with a stem or a top the bar can meet; a mark does not."""
        return not self.mark

    def strokes(self, frame, after=None):
        """The bricks' strokes. An Arch into a Stem of this letter is no stroke of its own:
        the pen goes on from it into that stem, so the stem draws it. A Floor that flicks
        up into a Stem of this letter ends that stem. `after` is the letter that follows
        in the word (None at its end), for the bricks whose ending depends on it."""
        stems = {b.col for b in self.bricks if isinstance(b, Stem)}
        leads = {b.right: b for b in self.bricks if isinstance(b, Arch) and b.right in stems}
        floors = {b.right: b for b in self.bricks if isinstance(b, Floor) and b.right in stems}
        out = []
        for b in self.bricks:
            if isinstance(b, Arch) and b.right in stems:
                continue
            if isinstance(b, Stem):
                out += b.strokes(frame, lead=leads.get(b.col), floor=floors.get(b.col))
            elif isinstance(b, Bar):
                out += b.strokes(frame, after=after)
            else:
                out += b.strokes(frame)
        return out


ALPHABET = {
    "i": Letter([Stem(0, head=Flag(dip=0.3)), Tittle(0)]),
    "n": Letter([Stem(0), Arch(0, 1), Stem(1)]),
    "m": Letter([Stem(0), Arch(0, 1), Stem(1), Arch(1, 2), Stem(2)]),
    "t": Letter([Stem(0), Bar(0)]),
    "u": Letter([Stem(0, foot=WedgeSerif(to=1)), Stem(1)]),
    "h": Letter([Stem(0, top="ascender"), Arch(0, 1), Stem(1)]),
    "l": Letter([Stem(0, top="ascender")]),
    "b": Letter([Stem(0, top="ascender"), Bowl(0, 1, foot=True, low_knee=0.0)]),
    "d": Letter([Stem(1, top="ascender", lean=10.0), Bowl(1, 0)]),
    "p": Letter([Stem(0, bottom="descender"), Arch(0, 1), Stem(1, foot=None), Floor(0, 1)]),
    "q": Letter([Stem(1, bottom="descender"), Bowl(1, 0)]),
}


def assemble(text, hand, x0=0.0, baseline=0.0, alphabet=ALPHABET):
    """The strokes of a line of text, each letter set at the previous one's right bearing
    (a space is a counter wide), and each letter's frame."""
    strokes, frames, x = [], [], x0
    for i, ch in enumerate(text):
        if ch == " ":
            x += 2 * hand.bearing * hand.W + hand.counter * hand.W
            continue
        letter = alphabet[ch]
        nxt = text[i + 1] if i + 1 < len(text) else " "
        frame = Frame(hand, x, baseline)
        strokes += letter.strokes(frame, after=None if nxt == " " else alphabet[nxt])
        frames.append((ch, frame, letter.advance(hand)))
        x += letter.advance(hand)
    return strokes, frames, x


def write_svg(filename, text, hand=Hand(), anchors=True, margin=1.5):
    """The text as one exact outline, with each letter's anchors drawn faintly: left and
    right bearings, and the ascender, x-height, baseline and descender lines."""
    W = hand.W
    guides = ("ascender", "xheight", "baseline", "descender") if anchors else ("xheight", "baseline")
    strokes, frames, right = assemble(text, hand, x0=margin * W, baseline=0.0)
    loops = pen.outline(strokes, hand.nib())
    ys = [e.at(t)[1] for loop in loops for e in loop for t in (0, 0.25, 0.5, 0.75, 1)]
    ys += [-hand.heights[name] for name in guides]               # room for the lines drawn, ink or no ink
    top = margin * W - min(ys)                                    # the baseline, below the tallest of them
    strokes, frames, right = assemble(text, hand, x0=margin * W, baseline=top)
    width, height = right + margin * W, top + max(ys) + margin * W
    d = pen.svg_path(pen.outline(strokes, hand.nib()))
    with open(filename, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}">\n')
        if anchors:
            f.write('  <g stroke="#2a78d6" stroke-width="0.4" fill="none" opacity="0.6">\n')
            for name in guides:
                y = top - hand.heights[name]
                f.write(f'    <line x1="0" y1="{y:.2f}" x2="{width:.2f}" y2="{y:.2f}"/>\n')
            for ch, fr, adv in frames:
                for x in (fr.x0, fr.x0 + adv):
                    f.write(f'    <line x1="{x:.2f}" y1="{top - hand.heights["xheight"] - 0.8 * W:.2f}" '
                            f'x2="{x:.2f}" y2="{top + 0.6 * W:.2f}" stroke-dasharray="2 2"/>\n')
            f.write('  </g>\n')
        f.write(f'  <path d="{d}" fill="black"/>\n</svg>\n')


if __name__ == "__main__":
    write_svg("specimen.svg", " ".join(sys.argv[1:]) or "n m i t u h l b d p q plumb quid")
