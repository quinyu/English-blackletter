"""Starting skeletons for the Kells 8v main hand, drawn by eye before any fitting.

Units are nib widths, y down, body from y=0 (top) to y=BODY (baseline); x from the
letter's left edge. Each letter is (advance, [stroke, ...]) and each stroke is a list of
points in writing order. These are guesses about the ductus; the fit only moves points,
it never adds or removes strokes, so the stroke structure stays a claim about how the
letter was written and can be checked against the page.
"""
BODY = 4.5

L_BOWL = [(2.4, 0.1), (0.9, 0.6), (0.3, 2.25), (0.9, 3.9), (2.5, 4.5)]
WEDGE = lambda x, y: [(x - 0.7, y - 0.35), (x + 0.6, y + 0.15)]
ASC = 2.0  # ascender height above the body line, nib widths (measured)
HEAD = lambda x: [(x - 0.8, -ASC), (x, -ASC + 0.5)]  # wedge head, start of the stem stroke

INIT = {
    "o": (5.0, [L_BOWL, [(2.4, 0.1), (3.9, 0.6), (4.5, 2.25), (3.9, 3.9), (2.5, 4.5)]]),
    "c": (4.2, [L_BOWL, [(2.3, 0.1), (3.4, 0.15), (4.0, 0.9)]]),
    "e": (4.3, [L_BOWL + [(3.8, 4.2)], [(0.8, 2.0), (2.8, 1.9), (3.7, 1.0), (2.6, 0.05)]]),
    "a": (5.2, [L_BOWL, [(2.4, 0.15), (3.6, 0.0), (4.1, 1.0), (4.1, 3.7), (4.8, 4.5)]]),
    "i": (1.9, [WEDGE(0.7, 0.0), [(0.7, 0.0), (0.7, 3.9), (1.3, 4.5)]]),
    # Ascenders (l, b, h, upright d): measured on 8v, 9r, 9v, the stem rises about 2 nib
    # widths above the body line (median 2.0 for l and D, 1.5-2.1 for b). Its head is a
    # wedge leaning up-left, made by the same stroke: the pen enters from the left and
    # turns down into the stem (HEAD). An earlier version had a 3.6-unit stem with a
    # separate dash on top; the fit left the dash floating.
    "l": (3.0, [HEAD(0.8) + [(0.8, 3.6), (1.6, 4.5), (2.8, 4.2)]]),
    "b": (4.9, [HEAD(0.8) + [(0.8, 4.4)],
                [(0.8, 1.2), (2.4, 0.0), (3.9, 1.0), (4.3, 2.5), (3.6, 4.0), (2.0, 4.5), (0.9, 4.3)]]),
    "h": (4.9, [HEAD(0.8) + [(0.8, 4.5)],
                [(0.8, 1.3), (2.4, 0.0), (3.6, 1.0), (3.6, 3.8), (4.4, 4.5)]]),
    # Round (uncial) d: the back rises on the right, runs flat over the top of the bowl
    # and ends in a point about one nib width left of the bowl, just above the body line
    # (ink above the body line: median 0.4 nib widths, 18 instances on 8v, 9r, 9v).
    # Its back is written in the pull direction (after 10v, from the user's uncial chart and
    # the point that a broad pen, a quill above all, pulls cleanly and catches when pushed):
    # from the point, right over the top, down the back to the foot of the bowl. The mark
    # is the same either way, so the ink cannot tell; this is the mechanics' claim.
    "d": (4.9, [L_BOWL, [(-0.7, -0.6), (1.2, -0.4), (3.0, -0.3), (4.0, 0.6), (4.3, 2.3),
                         (3.7, 3.9), (2.5, 4.5)]]),
    "D": (4.9, [L_BOWL, HEAD(3.8) + [(3.8, 3.9), (4.5, 4.5)]]),
    # N: the crossbar is a hairline from about 2/3 down the first stem to the foot of the
    # second (8v, 9r). A 16 deg nib cannot make a hairline on that slope, so it is drawn
    # edge-on (EDGE below): nib turned into the stroke direction, or its corner.
    "N": (4.6, [WEDGE(0.7, 0.0), [(0.7, 0.0), (0.7, 4.5)], [(0.9, 2.9), (3.5, 4.1)],
                WEDGE(3.7, 0.0), [(3.7, 0.0), (3.7, 4.5)]]),
    # Minuscule n (key "n"), first seen on 10v, where it stands beside the majuscule N (10
    # to 14 on the page; 8v-10r: N only): the first minim with its wedge head, then a second
    # stroke springing from the stem about a quarter down, arching over and down to the
    # baseline. Drawn as the first two minims of m.
    "n": (4.7, [WEDGE(0.7, 0.0), [(0.7, 0.0), (0.7, 4.5)],
                [(0.7, 1.3), (2.0, 0.0), (3.4, 0.8), (3.5, 3.9), (4.2, 4.5)]]),
    "m": (7.4, [WEDGE(0.7, 0.0), [(0.7, 0.0), (0.7, 4.5)],
                [(0.7, 1.3), (2.0, 0.0), (3.4, 0.8), (3.5, 4.5)],
                [(3.5, 1.3), (4.8, 0.0), (6.2, 0.8), (6.3, 3.9), (7.0, 4.5)]]),
    "u": (4.6, [WEDGE(0.7, 0.0), [(0.7, 0.0), (0.7, 3.5), (1.5, 4.5), (3.0, 4.3)],
                WEDGE(3.6, 0.0), [(3.6, 0.0), (3.6, 3.9), (4.3, 4.5)]]),
    "p": (4.9, [WEDGE(0.8, 0.0), [(0.8, 0.0), (0.8, 7.6)],
                [(0.8, 1.2), (2.4, 0.0), (3.9, 1.0), (4.3, 2.5), (3.4, 4.1), (1.0, 4.3)]]),
    "q": (4.7, [[(3.4, 0.5), (1.8, 0.0), (0.4, 1.5), (0.4, 3.2), (1.8, 4.5), (3.5, 4.0)],
                [(3.7, 0.0), (3.7, 7.6)]]),
    "R": (4.9, [WEDGE(0.7, 0.0), [(0.7, 0.0), (0.7, 4.5)],
                [(0.7, 0.3), (2.8, 0.0), (3.5, 1.2), (2.3, 2.4), (0.8, 2.4)],
                [(1.8, 2.4), (3.2, 4.0), (4.5, 4.6)]]),
    "S": (4.5, [[(3.7, 0.7), (2.6, 0.0), (1.0, 0.3), (0.6, 1.4), (2.4, 2.4), (3.8, 3.4),
                 (3.4, 4.3), (1.8, 4.6), (0.4, 4.0)]]),
    # st ligature (key "$"; 8v-9v, seen after the user pointed to *perangustam*): the long s
    # rises about 3 nib widths above the body and its head curls right and down into the
    # crossbar of the t. Every long s seen so far stands before t and joins it this way;
    # where s and t stand apart (*magister*, *stant*) the s is round. So the "long s
    # before t" count is the count of this ligature. It replaces a separate long s glyph.
    "$": (7.8, [[(0.9, -2.0), (0.8, 4.5)],
                [(0.8, 0.5), (1.0, -2.0), (1.8, -3.0), (3.0, -2.8), (3.6, -1.6), (3.9, 0.0)],
                [(3.6, 0.1), (7.4, 0.0)],
                [(5.6, 0.1), (4.6, 1.2), (4.4, 3.0), (5.2, 4.4), (7.0, 4.0)]]),
    "t": (4.3, [[(0.0, 0.25), (4.0, 0.0)], [(2.0, 0.1), (1.0, 1.2), (0.8, 3.0), (1.6, 4.4), (3.4, 4.0)]]),
    "g": (4.5, [[(0.0, 0.25), (4.0, 0.0)], [(2.0, 0.1), (2.0, 2.6), (3.6, 3.7), (3.0, 6.1), (1.4, 6.8), (0.4, 6.0)]]),
    "x": (4.6, [[(0.4, 0.0), (4.2, 4.5)], [(4.2, 0.0), (2.2, 2.6), (-0.4, 6.5)]]),
    "z": (4.5, [[(0.3, 0.2), (3.8, 0.2)], [(3.8, 0.2), (0.6, 4.4)], [(0.6, 4.4), (4.2, 4.4), (4.8, 5.2)]]),
    # Et sign (key "&"), first modelled on 10r: the word et ("and") only (13 of 13 on
    # 8v-10r), never the letters e+t inside a word. Traced at 5x on 10r lines 3, 6 and 8
    # (after the user asked for clear strokes): three strokes.
    #  1. The bowl: from the head, just right of the headline, up and left over the top
    #     (about 1.2 nib widths above the body), down the left side, round the bottom to
    #     meet the diagonal.
    #  2. The t's stem: a straight, thick diagonal from the inside top of the bowl down to
    #     the right, to the baseline, ending in a short downward tick (10r line 6). It is
    #     the right wall of the bowl's counter, which gives the "6 + alpha" look.
    #  3. The crossbar: a hairline just under the headline, from the end of the head to
    #     the right (its length varies with the space before the next word).
    # The long base strokes running right on lines 3 and 8 are joins into the next letter,
    # not part of the sign. Earlier versions drew the t as a c-curve (fit10 straightened it
    # into a kinked diagonal) and started the bar at the diagonal.
    # Second trace (after fit11 rendered as a "Q"): the diagonal starts inside the thick top
    # arc, not below it, so the counter is closed; the bowl's bottom curves up into the
    # diagonal instead of ending flat; its end runs into the diagonal's lower part, as on
    # the page (fit12 left a gap there, since the ink is the diagonal's and the fit gains
    # nothing by closing it). The diagonal is three points (after fit13): straight from where
    # it leaves the arc to the tick (the fitted middle points lay within 0.15 nib widths of
    # the chord, the fit noise), with the one consistent bend at its entry (0.34, sd 0.11
    # over 12 instances); six points let the spline turn noise into waves. (The thin top and bottom of the rendered bowl are
    # the fixed 16-degree nib's, as in o; the page's Et is thicker there.)
    "&": (8.7, [[(4.7, -0.2), (3.8, -0.9), (2.2, -1.2), (0.7, -0.8), (-0.2, 0.8), (-0.3, 2.7),
                 (0.4, 4.1), (1.6, 4.85), (3.2, 4.9), (4.4, 4.7), (5.3, 4.4)],
                [(3.0, -0.9), (3.45, 0.6), (5.8, 4.9)],
                [(4.8, 0.15), (6.6, 0.15), (8.4, 0.15)]]),
    # e joined to t inside a word (key "%"), seen 13 of 16 times on 8v-10r (petrum, petri,
    # petram, petunt, nazareth, bethsaida, ...; plain in rete, cauete, profetae). Not the
    # Et sign: a tall e, its back rising about 2 nib widths above the headline (1.6-2.7
    # on the overlays), its top arching over to the right and down into the t's
    # crossbar; its eye is a hairline at the headline that runs on as the crossbar. A
    # first version rose only 0.8 above the body with a diagonal tongue and no top arch;
    # the overlay showed the tongue in empty parchment and the arch's ink uncovered.
    "%": (6.8, [[(3.8, 0.0), (3.4, -1.4), (2.3, -2.1), (1.1, -1.8), (0.4, -0.4), (0.3, 1.6),
                 (0.8, 3.6), (2.0, 4.3), (3.3, 3.7)],
                [(0.9, -0.4), (3.8, -0.2), (6.6, 0.0)],
                [(4.3, 0.0), (3.6, 1.4), (3.6, 3.1), (4.5, 4.3), (6.2, 4.0)]]),
    "f": (4.3, [WEDGE(0.8, 0.0), [(0.8, 0.0), (0.8, 7.2)], [(0.8, 0.6), (1.8, -0.3), (3.6, 0.0)],
                [(0.8, 2.4), (3.2, 2.4)]]),
}

# Measured weight of a sign written heavier than the text (calibration/kells/weight_map.py:
# the broadnib instrument fitted on the sign's own samples, in page nib widths; the samples
# are the instrument's own, kept away from junctions and stroke ends). The Et in the
# training words (8 instances, 1060 samples): angle 13.0, nib 1.21, floor 0.25; the text's
# round letters on the same words: o 13.0 / 0.98 / 0.15, e 15.0 / 1.03 / 0.16,
# a 14.5 / 1.00 / 0.20, c 17.0 / 1.03 / 0.15; all pass the instrument's gate (36 bins,
# rms 5-7% of W). Same angle, broader mark: more ink or pressure on the same pen, not a
# turned pen. Fixed from the measurement, like the nib angle; not fitted. (An earlier
# sampler that kept junction and end pixels gave 1.19 / 0.34, used by fit14.)
WEIGHT = {"&": {"width_nibs": 1.21, "floor_nibs": 0.25}}

# Strokes drawn edge-on (nib angle = the stroke's own direction, leaving a hairline):
# glyph key -> stroke indices.
EDGE = {"N": [2]}
