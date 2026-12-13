"""The assembly layer: letters built from modular strokes, like bricks, on anchor points.

Three things, kept apart:

  Hand      the nib and the metrics, in nib widths: x-height, the counter (the white
            between two stems), the side bearings, and the sizes of the flag, the foot
            and the shoulder. A vertical stroke is W·cos(angle) wide, so stems stand
            counter + that apart.
  bricks    the strokes, each defined once: Stem, Arch, WedgeSerif, Flag, Crossbar. A
            brick knows its place only through anchors: a stem column (0 is the
            letter's first stem) and a named height ("baseline", "xheight"), each with
            an optional offset in nib widths (the named heights are the Hand's: the
            baseline, the x-height, and the top of a t). A Stem brings its Flag and
            WedgeSerif with it, unless told otherwise.
  ALPHABET  each letter as a list of bricks: an n is Stem + Arch + Stem, an m is
            Stem + Arch + Stem + Arch + Stem.

A letter's frame turns anchors into points. Its left bearing is the letter's left
edge; its first stem stands one bearing to the right of it; its right bearing is one
bearing past its last stem, and the next letter starts there. With both bearings half a
counter, the white between letters equals the white inside them: the even fence of
Textura Quadrata. The bricks' strokes all go to the exact engine (pen.py), which unions
them: a brick can end exactly where the next begins (an Arch at the top of the next
Stem), and their meeting is a sharp corner.

Run:  python3 letters.py [TEXT ...]   → specimen.svg (default: n m i t minim), with the anchors
"""
import math
import sys
from dataclasses import dataclass, field

import pen


# ---- the hand --------------------------------------------------------------------------

@dataclass(frozen=True)
class Hand:
    nib_width: float = 20.0
    nib_angle: float = 30.0         # degrees from the horizontal
    nib_thickness: float = 2.0      # what a hairline along the nib's edge leaves
    x_height: float = 5.0           # nib widths
    counter: float = 1.0            # nib widths: white between neighbouring stems
    bearing: float = 0.5            # nib widths: white each side of a letter (half a counter)
    flag: tuple = (-0.45, 0.15)     # nib widths: the flag starts this far left of and above the stem's top
    foot: tuple = (0.4, 0.45)       # nib widths: the wedge starts this far up the stem, ends this far right on the baseline
    t_rise: float = 0.35            # nib widths: how far a t's stem rises above the x-height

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
        """The named heights anchors refer to, above the baseline."""
        return {"baseline": 0.0, "xheight": self.x_height * self.W, "ttop": (self.x_height + self.t_rise) * self.W}

    def nib(self):
        return pen.Nib(self.W, self.nib_angle, self.nib_thickness)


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
    """The head: a short stroke onto the top of a stem."""
    col: int
    at: str = "xheight"
    dy: float = 0.0

    def strokes(self, f):
        x, y, (fx, fy) = f.x(self.col), f.y(self.at, self.dy), f.hand.flag
        return [[(x + fx * f.hand.W, y - fy * f.hand.W), pen.line(x, y)]]


@dataclass
class WedgeSerif:
    """The foot: a short separate stroke from low on the stem down to the right, onto
    the baseline."""
    col: int
    at: str = "baseline"

    def strokes(self, f):
        x, y, (fx, fy) = f.x(self.col), f.y(self.at), f.hand.foot
        return [[(x, y - fy * f.hand.W), pen.line(x + fx * f.hand.W, y)]]


@dataclass
class Stem:
    """A vertical stroke in column `col`, from `top` down to `bottom` (named heights,
    raised by top_dy / bottom_dy nib widths), with its head and foot bricks (None for
    none)."""
    col: int
    top: str = "xheight"
    top_dy: float = 0.0
    bottom: str = "baseline"
    bottom_dy: float = 0.0
    head: type = Flag
    foot: type = WedgeSerif

    def strokes(self, f):
        x = f.x(self.col)
        top = f.y(self.top, self.top_dy)
        bottom = f.y(self.bottom, self.bottom_dy) - (f.hand.foot[1] * f.hand.W if self.foot else 0.0)
        out = self.head(self.col, self.top, self.top_dy).strokes(f) if self.head else []
        out.append([(x, top), pen.line(x, bottom)])
        if self.foot:
            out += self.foot(self.col, self.bottom).strokes(f)
        return out


@dataclass
class Arch:
    """The broken shoulder: a hairline rising along the nib's edge from stem `left`,
    below the height `at`, to the top of stem `right`, where it meets that stem in a
    sharp corner."""
    left: int
    right: int
    at: str = "xheight"

    def strokes(self, f):
        x0, x1, top = f.x(self.left), f.x(self.right), f.y(self.at)
        rise = (x1 - x0) * math.tan(math.radians(f.hand.nib_angle))
        return [[(x0, top + rise), pen.line(x1, top)]]


@dataclass
class Crossbar:
    """A hairline crossbar across stem `col` at the height `at`: from dx0 to dx1 nib
    widths either side of the stem's centre, rising along the nib's edge."""
    col: int
    at: str = "xheight"
    dx0: float = -0.5
    dx1: float = 0.9

    def strokes(self, f):
        x0, x1, y = f.x(self.col, self.dx0), f.x(self.col, self.dx1), f.y(self.at)
        rise = (x1 - x0) * math.tan(math.radians(f.hand.nib_angle))
        return [[(x0, y + rise / 2), pen.line(x1, y - rise / 2)]]


# ---- letters ---------------------------------------------------------------------------

@dataclass
class Letter:
    bricks: list = field(default_factory=list)

    def columns(self):
        cols = [getattr(b, a) for b in self.bricks for a in ("col", "left", "right") if hasattr(b, a)]
        return max(cols) + 1

    def advance(self, hand):
        """Left bearing to right bearing: the next letter's left bearing."""
        return 2 * hand.bearing * hand.W + hand.stem + (self.columns() - 1) * hand.pitch

    def strokes(self, frame):
        return [s for b in self.bricks for s in b.strokes(frame)]


ALPHABET = {
    "i": Letter([Stem(0), Flag(0, dy=1.2)]),
    "n": Letter([Stem(0), Arch(0, 1), Stem(1)]),
    "m": Letter([Stem(0), Arch(0, 1), Stem(1), Arch(1, 2), Stem(2)]),
    "t": Letter([Stem(0, top="ttop", head=None), Crossbar(0)]),
}


def assemble(text, hand, x0=0.0, baseline=0.0, alphabet=ALPHABET):
    """The strokes of a line of text, each letter set at the previous one's right bearing
    (a space is a counter wide), and each letter's frame."""
    strokes, frames, x = [], [], x0
    for ch in text:
        if ch == " ":
            x += 2 * hand.bearing * hand.W + hand.counter * hand.W
            continue
        letter = alphabet[ch]
        frame = Frame(hand, x, baseline)
        strokes += letter.strokes(frame)
        frames.append((ch, frame, letter.advance(hand)))
        x += letter.advance(hand)
    return strokes, frames, x


def write_svg(filename, text, hand=Hand(), anchors=True, margin=1.5):
    """The text as one exact outline, with each letter's anchors drawn faintly: left and
    right bearings, baseline and x-height."""
    W = hand.W
    strokes, frames, right = assemble(text, hand, x0=margin * W, baseline=0.0)
    loops = pen.outline(strokes, hand.nib())
    ys = [e.at(t)[1] for loop in loops for e in loop for t in (0, 0.25, 0.5, 0.75, 1)]
    top = margin * W - min(ys + [-hand.heights["xheight"]])     # the baseline, below the tallest ink
    strokes, frames, right = assemble(text, hand, x0=margin * W, baseline=top)
    width, height = right + margin * W, top + max(ys) + margin * W
    d = pen.svg_path(pen.outline(strokes, hand.nib()))
    with open(filename, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}">\n')
        if anchors:
            f.write('  <g stroke="#2a78d6" stroke-width="0.4" fill="none" opacity="0.6">\n')
            for name in ("baseline", "xheight"):
                y = top - hand.heights[name]
                f.write(f'    <line x1="0" y1="{y:.2f}" x2="{width:.2f}" y2="{y:.2f}"/>\n')
            for ch, fr, adv in frames:
                for x in (fr.x0, fr.x0 + adv):
                    f.write(f'    <line x1="{x:.2f}" y1="{top - hand.heights["xheight"] - 0.8 * W:.2f}" '
                            f'x2="{x:.2f}" y2="{top + 0.6 * W:.2f}" stroke-dasharray="2 2"/>\n')
            f.write('  </g>\n')
        f.write(f'  <path d="{d}" fill="black"/>\n</svg>\n')


if __name__ == "__main__":
    write_svg("specimen.svg", " ".join(sys.argv[1:]) or "n m i t minim")
