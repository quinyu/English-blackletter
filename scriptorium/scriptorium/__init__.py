"""Scriptorium: a kinematic model of handwriting with tool-specific renderers.

Layers:
  skeleton  -> where the pen goes and how it is held (tool-agnostic)
  backends  -> what mark a given tool leaves (rigid nib | brush)
  hands     -> per-script/per-hand defaults that choose a backend + parameters
"""
from .skeleton import Stroke, PenState, sample
from .tools import RigidNib, Brush
from .hands import HANDS, Hand

__all__ = ["Stroke", "PenState", "sample", "RigidNib", "Brush", "HANDS", "Hand"]
