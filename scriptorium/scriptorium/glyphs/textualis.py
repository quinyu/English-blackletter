"""Parametric Textualis lowercase built on the calibrated minim, with *executions*.

An execution is a way of moving the pen, not a font: how heads and feet are made, whether
the nib twists, whether the pen lifts between letters, how i is marked, slant, drift of
the wrist angle along the word, and small hand variation. Same letters, different motion.

Units: nib widths; y down. Stem body runs y=1.24..2.54 (from the fitted minim).
Letters so far: i n c p t (enough for "incipit"); others raise KeyError.
"""
from __future__ import annotations
import math
from dataclasses import dataclass

import numpy as np

from ..skeleton import Stroke, vertex_keys

TOP, BOT = 1.236, 2.539          # stem top / bottom of the fitted minim
PERIOD = 1.55                    # fitted minim period


@dataclass
class Execution:
    name: str
    angle: float = 0.0           # offset added to every nib angle (deg)
    head: str = "diamond"        # diamond | soft
    foot: str = "diamond"        # diamond | soft | flat (prescissa: nib twisted flat)
    imark: str = "none"          # none | hair | dot
    spacing: float = 1.0         # multiplies letter advances (<1 makes letters bite)
    slant: float = 0.0           # deg, positive leans right
    continuous: bool = False     # pen stays down between letters (hairline connectors)
    descender: str = "flat"      # flat | taper   (end of p)
    drift: float = 0.0           # deg amplitude of wrist-angle drift along the word
    jitter: float = 0.0          # nib widths, hand variation of skeleton points
    seed: int = 0


def _minim(x, ex: Execution):
    pts, ang = [], []
    if ex.head == "diamond":
        pts += [(x - 0.042, 0.296), (x + 0.509, TOP)]; ang += [36.0, 36.0]
    else:
        pts += [(x + 0.05, 0.75), (x + 0.42, 0.98), (x + 0.5, TOP + 0.1)]; ang += [36.0, 36.0, 36.0]
    if ex.foot == "diamond":
        pts += [(x + 0.5, BOT), (x + 0.227, 2.883), (x + 0.905, 3.477)]; ang += [34.7, 30.7, 45.0]
    elif ex.foot == "soft":
        pts += [(x + 0.5, BOT), (x + 0.62, 3.0), (x + 1.05, 3.2)]; ang += [34.7, 34.0, 34.0]
    else:  # flat: run the stem to the baseline and twist the nib flat to cut it square
        pts += [(x + 0.5, BOT + 0.25), (x + 0.5, BOT + 0.62)]; ang += [34.7, 0.0]
    smooth = ex.head == "soft" or ex.foot == "soft"
    return [(pts, ang, smooth)]


def _imark(x, ex: Execution):
    if ex.imark == "hair":
        return [([(x + 0.55, -0.05), (x + 1.15, -0.75)], [40.0, 40.0], False)]
    if ex.imark == "dot":
        h = math.radians(-41.2); c = (x + 0.55, -0.25); t = 0.4
        return [([(c[0] - t * math.cos(h), c[1] + t * math.sin(h)),
                  (c[0] + t * math.cos(h), c[1] - t * math.sin(h))], [43.4, 43.4], False)]
    return []


def _join(x0):
    return [([(x0 + 0.834, 0.971), (x0 + 1.154, 0.612)], [32.9, 32.9], False)]


def letter(ch, x, ex: Execution):
    """Strokes (points, angles, smooth) and advance for one letter at x."""
    if ch == "i":
        return _minim(x, ex) + _imark(x, ex), PERIOD
    if ch == "n":
        return _minim(x, ex) + _join(x) + _minim(x + PERIOD, ex), 2 * PERIOD
    if ch == "c":
        # left side as a minim, but the foot runs on to the right to close the lower bow
        pts, ang, sm = _minim(x, ex)[0]
        if ex.foot == "flat":
            pts = pts[:-1] + [(x + 0.5, BOT + 0.25), (x + 0.75, BOT + 0.62), (x + 1.45, BOT + 0.5)]
            ang = ang[:-1] + [34.7, 30.0, 30.0]
        else:
            pts = pts + [(x + 1.5, pts[-1][1] - 0.3)]
            ang = ang + [ang[-1]]
        cap = ([(x + 0.5, TOP - 0.1), (x + 1.3, 0.92), (x + 1.6, 1.32)], [36.0, 36.0, 36.0],
               ex.head == "soft")
        return [(pts, ang, sm), cap], 2.15
    if ch == "t":
        stem = _minim(x, ex)[0]
        pts, ang, sm = stem
        pts = [(x + 0.5, 0.35)] + pts[2 if ex.head == "diamond" else 3:]
        ang = [34.7] + ang[2 if ex.head == "diamond" else 3:]
        bar = ([(x - 0.1, TOP - 0.02), (x + 1.35, TOP - 0.02)], [30.0, 30.0], False)
        return [(pts, ang, sm), bar], 1.9
    if ch == "p":
        head = _minim(x, ex)[0]
        n_head = 2 if ex.head == "diamond" else 3
        pts = head[0][:n_head] + [(x + 0.5, 3.9), (x + 0.5, 4.75)]
        end = 0.0 if ex.descender == "flat" else 88.0
        ang = head[1][:n_head] + [34.7, end]
        bowl_pts = [(x + 0.5, TOP + 0.05), (x + 1.25, 0.95), (x + 1.75, 1.45), (x + 1.75, BOT),
                    (x + 1.2, 3.2), (x + 0.55, 3.15)]
        bowl = (bowl_pts, [36.0] * len(bowl_pts), ex.head == "soft")
        return [(pts, ang, ex.head == "soft"), bowl], 2.45
    raise KeyError(ch)


def word(text: str, ex: Execution, unit: float = 1.0, origin=(0.0, 0.0)) -> list[Stroke]:
    rng = np.random.default_rng(ex.seed)
    strokes, x, prev_end = [], 0.0, None
    for ch in text:
        parts, adv = letter(ch, x, ex)
        if ex.continuous and prev_end is not None:
            first = parts[0][0][0]
            # pen stays down: a hairline from the last foot up to the next head
            parts = [([prev_end, first], [40.0, 40.0], False)] + parts
        strokes += parts
        body = [p for p in parts if p[0][0][1] >= 0.2]        # skip i-marks
        prev_end = body[-1][0][-1] if ch != "p" else parts[-1][0][-1]
        x += adv * ex.spacing
    t = math.tan(math.radians(ex.slant))
    out = []
    for pts, ang, smooth in strokes:
        P = np.array(pts, float) + rng.normal(0, ex.jitter, (len(pts), 2))
        P[:, 0] += (BOT - P[:, 1]) * t                          # lean right about the baseline
        A = [a + ex.angle + ex.drift * math.sin(0.45 * px) for a, (px, _) in zip(ang, P)]
        A = [a + rng.normal(0, 1.5 * ex.jitter / 0.03) if ex.jitter else a for a in A]
        P = [(px * unit + origin[0], py * unit + origin[1]) for px, py in P]
        out.append(Stroke(P, angle=vertex_keys(P, A), smooth=smooth))
    return out


def spacing_for(period_over_stem: float, stem_angle: float) -> float:
    """Spacing factor that reproduces a measured stem-to-stem / stem-width ratio."""
    return period_over_stem * math.cos(math.radians(stem_angle)) / PERIOD


EXECUTIONS = [
    # i and ii take their spacing from MS 1057/29 (period/stem 2.08 and 2.14, measured);
    # their nib angles are not yet measured reliably (see notes), so these are guesses.
    Execution("i. MS 1057/29 main scribe: joined, unmarked i", angle=-7,
              spacing=spacing_for(2.08, 29.0), slant=1.5, continuous=False, jitter=0.012, seed=1),
    Execution("ii. its second scribe: lifted, soft feet, hairline i", angle=-3, head="soft",
              foot="soft", imark="hair", spacing=spacing_for(2.14, 33.0), slant=2.0,
              jitter=0.015, seed=2),
    Execution("iii. reference quadrata: diamonds, dotted i", imark="dot", seed=3),
    Execution("iv. prescissa: nib twisted flat at the baseline", angle=-2, foot="flat",
              imark="hair", seed=4),
    Execution("v. fast hand: pen kept down, slanted, drifting wrist", angle=-4, head="soft",
              foot="soft", imark="hair", spacing=1.05, slant=9.0, continuous=True,
              descender="taper", drift=6.0, jitter=0.03, seed=5),
]
