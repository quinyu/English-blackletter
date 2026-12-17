"""Preview: the i's tittle, the c with its hook, and the -us sign (ʒ), for "inimicus"
written i n i m i c ʒ. Scratch bricks on top of letters.py; nothing here is in letters.py."""
import math, os, subprocess, sys
from dataclasses import dataclass, replace
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repository
import letters, pen
from letters import Hairline, Letter, Stem, Flag, angle

FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)


def round_side(top, bottom, x, inward, r):
    """The pen's moves from top.p round an upright side at x and on to bottom.q, as in
    letters.Bowl: knees of radius r (or the largest that fits)."""
    def knees(r):
        a, b = top.knee(x, inward, r), bottom.knee(x, inward, r)
        fits = (a and b and -1e-9 <= top.param(a[1]) <= 1 + 1e-9 and -1e-9 <= bottom.param(b[1]) <= 1 + 1e-9
                and a[2][1] <= b[2][1] + 1e-9)
        return (a, b) if fits else None
    if not knees(r):
        lo, hi = 0.0, r
        for _ in range(60):
            lo, hi = ((lo + hi) / 2, hi) if knees((lo + hi) / 2) else (lo, (lo + hi) / 2)
        r = lo
    (ca, ta, fa), (cb, tb, fb) = knees(r)
    moves = [top.move(top.p, ta)]
    if r > 0:
        moves.append(pen.turn(*ca, math.degrees(angle(pen.sub(ta, ca), pen.sub(fa, ca)))))
    moves.append(pen.line(*fb))
    if r > 0:
        moves.append(pen.turn(*cb, math.degrees(angle(pen.sub(fb, cb), pen.sub(tb, cb)))))
    moves.append(bottom.move(tb, bottom.q))
    return moves


# ---- the tittle ------------------------------------------------------------------------

@dataclass
class Tittle:
    """The stroke over an i, with the nib turned so that only a hairline shows.
    kind: "flag" (the old thick flag), "straight", "arched", or None (not written)."""
    col: int = 0
    kind: str = "straight"
    dy: float = 1.2            # nib widths above the x-height: the middle of the stroke
    dx: float = 0.0            # nib widths right of the stem's centre
    tilt: float = 60.0         # straight: the hairline's angle, the nib turned to it
    slide: float = 0.15        # straight: nib widths the pen slides along its edge
    start: float = 50.0        # arched: the angle the hairline sets off at
    sweep: float = 70.0        # arched: degrees the pen turns, clockwise, on its way to the next letter
    radius: float = 0.75       # arched: the radius of the curve, nib widths
    contact: float = 1.0       # nib widths of the nib's edge that touch (below 1: the quill on its corner)

    def strokes(self, f):
        h, W = f.hand, f.hand.W
        if self.kind is None:
            return []
        if self.kind == "flag":
            return Flag(self.col, dy=self.dy).strokes(f)
        x, y = f.x(self.col, self.dx), f.y("xheight", self.dy)
        if self.kind == "straight":
            a = math.radians(self.tilt)
            d = (math.cos(a) * self.slide * W / 2, -math.sin(a) * self.slide * W / 2)
            return [[pen.Nib(self.contact * W, self.tilt, h.nib_thickness), pen.sub((x, y), d), pen.line(*pen.add((x, y), d))]]
        a = math.radians(self.start)
        p0 = (0.0, 0.0)
        c = (self.radius * W * math.sin(a), self.radius * W * math.cos(a))      # to the right of travel
        mid = pen.rotate(p0, c, math.radians(self.sweep) / 2)
        shift = pen.sub((x, y), mid)                                              # its middle over the stem
        return [[pen.Nib(self.contact * W, self.start, h.nib_thickness), pen.add(p0, shift),
                 pen.twist(*pen.add(c, shift), self.sweep)]]


# ---- the c -----------------------------------------------------------------------------

@dataclass
class CBack:
    """The c's back: the head onto column `col`, down it, round a knee into the bottom
    hairline, which rises along the nib's edge towards column `far` and ends there, free."""
    col: int = 0
    far: int = 1
    knee: float = None
    bow: float = None

    def strokes(self, f):
        h, W = f.hand, f.hand.W
        x0, x1 = f.x(self.col), f.x(self.far)
        fx, fy = h.flag
        start, top = (x0 + fx * W, f.y("xheight") - fy * W), (x0, f.y("xheight"))
        middle = ((x0 + x1) / 2, (f.y("xheight") + f.y("baseline")) / 2)
        bow = (h.bowl_bow if self.bow is None else self.bow) * W
        bottom = Hairline((x0, f.y("baseline")), (x1, f.y("bowl")), bow, middle)
        r = (h.bowl_knee if self.knee is None else self.knee) * W
        cb, tb, fb = bottom.knee(x0, 1, r)
        return [[start, pen.line(*top), pen.line(*fb),
                 pen.turn(*cb, math.degrees(angle(pen.sub(fb, cb), pen.sub(tb, cb)))),
                 bottom.move(tb, bottom.q)]]


@dataclass
class CCap:
    """The c's cap: from where the head begins, straight across to the right; there the
    pen turns in the hand, `hook` degrees clockwise, round a centre `radius` nib widths
    below the nib's top corner, so the stroke arches down and runs out in a tip. The
    hook reaches the right edge of column `far`'s stem."""
    col: int = 0
    far: int = 1
    hook: float = 90.0
    radius: float = 1.0
    reach: float = 0.0          # nib widths: the hook's reach past the right edge of column far

    def strokes(self, f):
        h, W = f.hand, f.hand.W
        nib = h.nib()
        corner = min(nib.corners, key=lambda v: v[1])                     # the nib's top corner
        rho = self.radius * W
        out = rho * (1.0 if self.hook >= 90 else math.sin(math.radians(self.hook)))
        cx = f.x(self.far) + h.stem / 2 + self.reach * W - out
        fx, fy = h.flag
        y = f.y("xheight") - fy * W
        ex = cx - corner[0]
        return [[(f.x(self.col, fx), y), pen.line(ex, y), pen.twist(cx, y + corner[1] + rho, self.hook)]]


# ---- the -us sign ----------------------------------------------------------------------

@dataclass
class Us:
    """ʒ, the -us sign: an upper part in the x-height and a bowl that hangs below the
    baseline, meeting at the waist. upper: "angular" (a bar and a diagonal, an ezh) or
    "round" (a bowl: a lowered 3)."""
    col: int = 0
    far: int = 1
    upper: str = "round"
    waist: float = 1.0          # nib widths above the baseline
    waist_x: float = 0.35       # where the waist is, from column col (0) to column far (1)
    knee: float = None
    upper_knee: float = 9.0     # round: the largest that fits
    bow: float = None

    def strokes(self, f):
        h, W = f.hand, f.hand.W
        x0, x1 = f.x(self.col), f.x(self.far)
        tan = math.tan(math.radians(h.nib_angle))
        bow = (h.bowl_bow if self.bow is None else self.bow) * W
        r = (h.bowl_knee if self.knee is None else self.knee) * W
        xw, yw = x0 + self.waist_x * (x1 - x0), f.y("baseline", self.waist)
        yd = f.y("descender")
        lower_mid = ((x0 + x1) / 2, (yw + yd) / 2)
        lower_top = Hairline((xw, yw), (x1, yw - (x1 - xw) * tan), bow, lower_mid)
        lower_bottom = Hairline((x1, yd - (x1 - x0) * tan), (x0, yd), bow, lower_mid)
        lower = round_side(lower_top, lower_bottom, x1, -1, r)
        if self.upper == "angular":
            fx, fy = h.flag
            y = f.y("xheight") - fy * W
            return [[(x0 + fx * W, y), pen.line(x1, y), pen.line(xw, yw)] + lower]
        yt = f.y("xheight")
        upper_mid = ((x0 + x1) / 2, (yt + yw) / 2)
        upper_top = Hairline((x0, yt + (x1 - x0) * tan), (x1, yt), bow, upper_mid)
        upper_bottom = Hairline((x1, yw - (x1 - xw) * tan), (xw, yw), bow, upper_mid)
        ru = (h.bowl_knee if self.upper_knee is None else self.upper_knee) * W
        return [[upper_top.p] + round_side(upper_top, upper_bottom, x1, -1, ru) + lower]


def alphabet(tittle=None, hook=None, us=None):
    tittle = tittle or Tittle()
    return dict(letters.ALPHABET,
                i=Letter([Stem(0, head=Flag(dip=0.3)), tittle]),
                c=Letter([CBack(), hook or CCap()]),
                ʒ=Letter([us or Us()]))


def render(name, text, hand, alpha, scale, pad=0.75):
    strokes, _, right = letters.assemble(text, hand, x0=1.5 * hand.W, baseline=0.0, alphabet=alpha)
    loops = pen.outline(strokes, hand.nib())
    ys = [e.at(t / 8)[1] for l in loops for e in l for t in range(9)]
    ys += [-hand.heights["xheight"], hand.descender * hand.W]
    top, bottom = min(ys) - pad * hand.W, max(ys) + pad * hand.W
    width = right + 1.5 * hand.W
    w, h = width * scale, (bottom - top) * scale
    guides = "".join(f'<line x1="0" x2="{width:.2f}" y1="{-hand.heights[n]:.2f}" y2="{-hand.heights[n]:.2f}"/>'
                     for n in ("xheight", "baseline", "descender"))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" '
           f'viewBox="0 {top:.2f} {width:.2f} {bottom - top:.2f}">\n'
           f'  <g stroke="#2a78d6" stroke-width="{0.6 / scale * 2:.2f}" opacity="0.35">{guides}</g>\n'
           f'  <path d="{pen.svg_path(loops)}" fill="black"/>\n</svg>\n')
    open(name + ".svg", "w").write(svg)
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={w:.0f},{h:.0f}", "--default-background-color=FFFFFFFF",
                    f"--screenshot={name}.png", "file://" + os.path.abspath(name + ".svg")], capture_output=True)
    return Image.open(name + ".png").convert("RGB"), len(loops)


def labelled(im, label):
    row = Image.new("RGB", (im.width, 40 + im.height), "white")
    ImageDraw.Draw(row).text((16, 8), label, fill=(200, 30, 30), font=FONT)
    row.paste(im, (0, 40))
    return row


def stack(rows, name, gap=8):
    sheet = Image.new("RGB", (max(r.width for r in rows), sum(r.height + gap for r in rows)), "white")
    y = 0
    for r in rows:
        sheet.paste(r, (0, y))
        y += r.height
        ImageDraw.Draw(sheet).line((0, y + gap // 2, sheet.width, y + gap // 2), fill=(210, 210, 210), width=2)
        y += gap
    sheet.save(name)
    return sheet


if __name__ == "__main__":
    HAND = letters.Hand()
    im, n = render("inim_try", "inimicʒ", HAND, alphabet(), 2.0)
    print(im.size, n, "loops")


# ---- the c's cap, concave (after "sacrum") -----------------------------------------------

def rightmost(stroke, nib):
    loops = pen.outline([stroke], nib)
    return max(e.at(t / 16)[0] for l in loops for e in l for t in range(17))


@dataclass
class CCap2:
    """The c's cap as a concave stroke: from where the head begins, the hand carries the
    pen (held at its angle) along a curve that sags a little and rises, so that the stroke
    thins as its direction comes round to the nib's edge, and runs out in a tip.
    kind: "sag" (one arc, heading a little down at first), "flat" (straight across, then
    up round a curve of `radius` nib widths), "raised" (the sag, and at its end the pen
    turns in the hand `lift` degrees, carrying the hairline on up round the same curve).
    `end`: the direction the hand's curve ends in (degrees; the pen angle: a pure hairline).
    `rise`: nib widths the end of the hand's curve stands above where it began.
    The tip reaches the right edge of column `far`'s stem (+ reach nib widths)."""
    col: int = 0
    far: int = 1
    kind: str = "sag"
    end: float = None
    rise: float = 0.0
    radius: float = 1.0
    lift: float = 30.0
    reach: float = 0.0

    def stroke(self, f, length):
        h, W = f.hand, f.hand.W
        fx, fy = h.flag
        S = (f.x(self.col, fx), f.y("xheight") - fy * W)
        end = math.radians(h.nib_angle if self.end is None else self.end)
        if self.kind == "flat":
            r = self.radius * W
            P = (S[0] + length, S[1])
            c = (P[0], P[1] - r)                                           # above: the curve turns up
            return [S, pen.line(*P), pen.turn(*c, -math.degrees(end))]
        E = (S[0] + length, S[1] - self.rise * W)
        chord = math.atan2(S[1] - E[1], E[0] - S[0])                      # visual angle, up > 0
        phi = 2 * (end - chord)                                           # the hand's turn
        start = chord - phi / 2
        R = pen.norm(pen.sub(E, S)) / (2 * math.sin(phi / 2))
        c = (S[0] - R * math.sin(start), S[1] - R * math.cos(start))       # to the left of travel: above
        out = [S, pen.turn(*c, -math.degrees(phi))]
        if self.kind == "raised":
            out.append(pen.twist(*c, -self.lift))
        return out

    def strokes(self, f):
        h = f.hand
        target = f.x(self.far) + h.stem / 2 + self.reach * h.W
        lo, hi = 5.0, 6 * h.W
        for _ in range(40):                                               # how long, for the tip to reach
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if rightmost(self.stroke(f, mid), h.nib()) < target else (lo, mid)
        return [self.stroke(f, lo)]


def turning(start, end, a0, a1, n=12, ease=1.0):
    """The pen's moves from `start` to `end` while the nib turns from a0 to a1 degrees:
    n twists, each carrying the nib exactly from one pose to the next (its pole: the one
    point that pose and the next leave where it is). ease > 1: more of the turn early."""
    out = []
    for i in range(n):
        s0, s1 = i / n, (i + 1) / n
        c0 = complex(*pen.add(start, pen.mul(pen.sub(end, start), s0)))
        c1 = complex(*pen.add(start, pen.mul(pen.sub(end, start), s1)))
        g0, g1 = 1 - (1 - s0) ** ease, 1 - (1 - s1) ** ease
        phi = (a0 - a1) * (g1 - g0)                                  # degrees, clockwise on the screen
        if abs(phi) < 1e-12:
            out.append(pen.line(c1.real, c1.imag))
            continue
        w = complex(math.cos(math.radians(phi)), math.sin(math.radians(phi)))
        pole = (c0 * w - c1) / (w - 1)
        out.append(pen.twist(pole.real, pole.imag, phi))
    return out


@dataclass
class CCap3:
    """The c's cap as the scribe makes it: from where the head begins, the hand carries the
    pen across while the wrist turns the nib from the pen angle to `flat` degrees, almost
    horizontal: the stroke thins as the nib comes round to its own direction, and its top
    runs in a slight hollow. Standing alone, the stroke ends there. `rise`: nib widths the
    end stands above the start; `ease` > 1 turns more of the nib early. The end reaches
    the right edge of column `far`'s stem (+ reach nib widths)."""
    col: int = 0
    far: int = 1
    flat: float = 5.0
    rise: float = 0.0
    ease: float = 1.0
    n: int = 12
    reach: float = 0.0

    def stroke(self, f, length):
        h, W = f.hand, f.hand.W
        fx, fy = h.flag
        S = (f.x(self.col, fx), f.y("xheight") - fy * W)
        E = (S[0] + length, S[1] - self.rise * W)
        return [S] + turning(S, E, h.nib_angle, self.flat, self.n, self.ease)

    def strokes(self, f):
        h = f.hand
        target = f.x(self.far) + h.stem / 2 + self.reach * h.W
        lo, hi = 5.0, 6 * h.W
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if rightmost(self.stroke(f, mid), h.nib()) < target else (lo, mid)
        return [self.stroke(f, lo)]


# ---- the -us sign on the fence ------------------------------------------------------------

@dataclass
class UsTucked:
    """ʒ in one column: its upright, the right side of the lower bowl, stands on column
    `col`, the next of the fence; its upper part lies in the counter it shares with the
    letter before, and begins where that letter's top ends (the right edge of column
    col - 1, at the height a head begins), so that the two join. The waist, where the
    upper part comes back to the left, stands `waist` nib widths above the baseline,
    `waist_x` of the way across the counter; the lower bowl hangs to the descender line.
    upper: "angular" (a bar and a diagonal) or "round" (a bar into a round shoulder)."""
    col: int = 0
    upper: str = "angular"
    waist: float = 1.5
    waist_x: float = 0.25
    knee: float = None
    upper_knee: float = 9.0
    bow: float = None

    def strokes(self, f):
        h, W = f.hand, f.hand.W
        x0, xp = f.x(self.col), f.x(self.col - 1)
        tan = math.tan(math.radians(h.nib_angle))
        bow = (h.bowl_bow if self.bow is None else self.bow) * W
        r = (h.bowl_knee if self.knee is None else self.knee) * W
        fx, fy = h.flag
        J = (xp + h.stem / 2, f.y("xheight") - fy * W)                     # where the letter before ends
        left = xp + h.stem / 2                                             # the counter's left side
        xw, yw = left + self.waist_x * (x0 - left), f.y("baseline", self.waist)
        yd = f.y("descender")
        lower_mid = ((xw + x0) / 2, (yw + yd) / 2)
        lower_top = Hairline((xw, yw), (x0, yw - (x0 - xw) * tan), bow, lower_mid)
        lower_bottom = Hairline((x0, yd - (x0 - left) * tan), (left, yd), bow, lower_mid)
        lower = round_side(lower_top, lower_bottom, x0, -1, r)
        if self.upper == "angular":
            return [[J, pen.line(x0, J[1]), pen.line(xw, yw)] + lower]
        upper_mid = ((left + x0) / 2, (J[1] + yw) / 2)
        upper_top = Hairline(J, (x0, J[1]), 0.0, upper_mid)
        upper_bottom = Hairline((x0, yw - (x0 - xw) * tan), (xw, yw), bow, upper_mid)
        ru = (h.bowl_knee if self.upper_knee is None else self.upper_knee) * W
        return [[J] + round_side(upper_top, upper_bottom, x0, -1, ru) + lower]


def fence_render(name, text, alpha, scale, hand=letters.Hand(), pad=0.6):
    """render(), with each letter's columns drawn as faint uprights: the fence."""
    im, n = render(name, text, hand, alpha, scale, pad)
    svg = open(name + ".svg").read()
    _, frames, _ = letters.assemble(text, hand, x0=1.5 * hand.W, baseline=0.0, alphabet=alpha)
    import re
    vb = list(map(float, re.search(r'viewBox="([^"]+)"', svg).group(1).split()))
    lines = "".join(f'<line x1="{fr.x(c):.2f}" x2="{fr.x(c):.2f}" y1="{vb[1]:.2f}" y2="{vb[1] + vb[3]:.2f}"/>'
                    for ch, fr, adv in frames for c in range(alpha[ch].columns()))
    svg = svg.replace("<path", f'<g stroke="#d04040" stroke-width="{1.2 / scale * 2:.2f}" opacity="0.45">{lines}</g>\n  <path', 1)
    open(name + ".svg", "w").write(svg)
    w, h = re.search(r'width="(\d+)" height="(\d+)"', svg).groups()
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={w},{h}", "--default-background-color=FFFFFFFF",
                    f"--screenshot={name}.png", "file://" + os.path.abspath(name + ".svg")], capture_output=True)
    return Image.open(name + ".png").convert("RGB"), n


# ---- the c in one column --------------------------------------------------------------------

class OneColumn(Letter):
    """A letter of one column whose arms reach across the counter after it."""
    def columns(self):
        return 1


@dataclass
class CBack1:
    """The c's back in one column: head, down column `col`, a knee, and the bottom hairline
    rising along the nib's edge across the counter, its ink ending at the left edge of the
    next column's upright (where, in a word, it meets the next letter)."""
    col: int = 0
    knee: float = None
    bow: float = None

    def strokes(self, f):
        h, W = f.hand, f.hand.W
        x0, xn = f.x(self.col), f.x(self.col + 1)
        tan = math.tan(math.radians(h.nib_angle))
        fx, fy = h.flag
        start, top = (x0 + fx * W, f.y("xheight") - fy * W), (x0, f.y("xheight"))
        end = (xn - h.stem, f.y("baseline") - (xn - h.stem - x0) * tan)      # ink to the next upright's edge
        middle = ((x0 + xn) / 2, (f.y("xheight") + f.y("baseline")) / 2)
        bow = (h.bowl_bow if self.bow is None else self.bow) * W
        bottom = Hairline((x0, f.y("baseline")), end, bow, middle)
        r = (h.bowl_knee if self.knee is None else self.knee) * W
        cb, tb, fb = bottom.knee(x0, 1, r)
        return [[start, pen.line(*top), pen.line(*fb),
                 pen.turn(*cb, math.degrees(angle(pen.sub(fb, cb), pen.sub(tb, cb)))),
                 bottom.move(tb, bottom.q)]]


def c1(cap=None, **kw):
    """The one-column c: its cap reaches the left edge of the next column's upright."""
    cap = cap or CCap3()
    cap = replace(cap, far=cap.col + 1, reach=-letters.Hand().stem / letters.Hand().W)
    return OneColumn([CBack1(**kw), cap])
