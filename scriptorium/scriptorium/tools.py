"""Tool parameter sets. Pure data: the backends own the physics."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass
class RigidNib:
    """Broad edge (steel, reed qalam, bamboo) with optional pointed-pen flex.

    width : edge length of the nib
    flex  : extra swell diameter at pressure=1 (0 for a hard broad edge; >0 approximates
            flexible tines, e.g. pointed-pen hands, or the hairline floor of ink spread: a
            segment of width - f swelled by a disc of f gives (width - f)|sin| + f)
    """
    width: float = 10.0
    flex: float = 0.0
    disc_points: int = 12     # polygon resolution of the flex disc (6 is enough below ~2 px)
    kind: str = "rigid_nib"


@dataclass
class Brush:
    """Parametric soft brush: a splaying, trailing bundle of bristles that runs out of ink.

    radius     : half-width of the contact patch at pressure=1
    elongation : how far the belly trails behind the handle point, as a multiple of radius
    bristles   : number of simulated bristles
    ink        : starting ink load per bristle (arbitrary units)
    deposit    : ink lost per unit length at pressure=1
    dry_at     : below this ink level a bristle starts skipping (flying white / feibai)
    follow     : 0..1, how quickly the tip realigns to a new direction (stiffness)
    """
    radius: float = 7.0
    elongation: float = 1.6
    bristles: int = 28
    ink: float = 1.0
    deposit: float = 0.006
    dry_at: float = 0.35
    follow: float = 0.18
    seed: int = 7
    kind: str = "brush"
