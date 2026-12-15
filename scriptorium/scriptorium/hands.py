"""Hand profiles: the tool is chosen per HAND, not per script.

Scripts don't map one-to-one onto tools. Tibetan, for instance, is traditionally written
with a cut bamboo pen (a rigid nib) as well as with brushes; Latin has both broad-edge
and pointed-pen hands. So a profile names a script AND a hand.

Every number here is a starting default and is marked unverified. Calibrate each against
exemplars from your chosen sources before treating it as authoritative.
"""
from __future__ import annotations
from dataclasses import dataclass, field

from .tools import Brush, RigidNib


@dataclass
class Hand:
    script: str
    name: str
    tool: RigidNib | Brush
    angle: float = 0.0            # default nib angle / brush axis (deg)
    direction: str = "ltr"        # ltr | rtl | ttb
    verified: bool = False
    notes: str = ""
    extra: dict = field(default_factory=dict)


HANDS: dict[str, Hand] = {h.name: h for h in [
    Hand("Latin", "latin_foundational", RigidNib(10), 30, notes="Round hand, constant angle."),
    Hand("Latin", "latin_italic", RigidNib(9), 45),
    Hand("Latin", "latin_textura", RigidNib(14), 36, verified=True,
         notes="Textura quadrata. Calibrated to the repo's n.png/m.png/inodot.png/dotcirc.png "
               "(see data/hands/latin_textura.json): nib 36 deg in head and stem, twisting to "
               "45 deg in the foot. Glyphs: scriptorium.glyphs.textura."),
    Hand("Latin", "latin_insular_majuscule", RigidNib(9.1), 16,
         notes="Book of Kells fol. 8v main hand. Nib angle and width measured on the page "
               "(calibration/broadnib.py, 17 of 19 lines valid, 11.5-20.5 deg, pooled 16); "
               "skeletons fitted to words, scriptorium.glyphs.insular. Angle/width are "
               "measurements; the skeletons are a fit, see data/hands/kells_8v_majuscule.json."),
    Hand("Latin", "latin_pointed", RigidNib(0.8, flex=7), 0, notes="Pointed pen: contrast from pressure, not edge."),
    Hand("Greek", "greek_uncial", RigidNib(10), 20, notes="Some hands need angle changes within strokes."),
    Hand("Cyrillic", "cyrillic_ustav", RigidNib(10), 25),
    Hand("Ge'ez", "geez_reed", RigidNib(8), 30),
    Hand("Georgian", "georgian_mkhedruli", RigidNib(8), 30),
    Hand("Arabic", "arabic_naskh", RigidNib(8), 70, direction="rtl",
         notes="Reed qalam; strokes routinely rotate the nib, so use per-stroke angle schedules."),
    Hand("Tibetan", "tibetan_uchen_pen", RigidNib(9), 40, notes="Bamboo pen; also written with brush."),
    Hand("Tibetan", "tibetan_brush", Brush(radius=6), 0),
    Hand("Chinese", "chinese_kaishu", Brush(), 0, direction="ttb"),
]}
