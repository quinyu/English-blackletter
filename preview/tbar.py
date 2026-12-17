"""The t's bar (preview): a flat stroke at the pen angle from the t's stem at the x-line. Joined:
it runs on into the next stem, the pen ending on that stem's centre line, where the nib
covers the stem's width exactly. Free: it runs on past the stem and turns down-left in a
short heavy stroke, the hook."""
import math
from dataclasses import dataclass
import letters, pen
from letters import Letter, Stem


@dataclass
class TBar:
    col: int = 0
    dy: float = 0.25          # the pen's line below the x-line (nib widths): 0.25 lays the bar's
                              # top edge on the x-line at the pen angle
    join: bool = False
    end: float = 1.6          # free: where the bar turns, nib widths right of the stem's centre
    hook_angle: float = 60.0  # free: the hook's way down, degrees below the horizontal, leftwards
    hook: float = 1.0         # free: how long the hook is (nib widths)

    def strokes(self, f):
        W = f.hand.W
        x, y = f.x(self.col), f.y("xheight") + self.dy * W
        if self.join:
            return [[(x, y), pen.line(f.x(self.col + 1), y)]]
        x1 = x + self.end * W
        a = math.radians(self.hook_angle)
        return [[(x, y), pen.line(x1, y), pen.line(x1 - self.hook * W * math.cos(a), y + self.hook * W * math.sin(a))]]


def t_letter(**kw):
    return Letter([Stem(0), TBar(**kw)])
