from __future__ import annotations

from .backends import RENDERERS
from .hands import Hand
from .skeleton import Stroke, sample


def render_strokes(strokes: list[Stroke], hand: Hand, step: float = 0.5) -> list[dict]:
    fn = RENDERERS[hand.tool.kind]
    shapes: list[dict] = []
    for st in strokes:
        shapes += fn(sample(st, hand.angle, step), hand.tool)
    return shapes
