# Scriptorium: a kinematic calligraphy engine

A model of *how a tool moves and what mark it leaves*, aimed at Latin (incl. English
blackletter), Greek, Cyrillic, Arabic, Ge'ez, Georgian, Tibetan and Chinese.

![specimen](specimen.png)

## Architecture: one kinematics layer, two physics backends

```
 ductus data (strokes: path + schedules)
          │
   ┌──────▼───────┐   tool-agnostic: path, arc length, direction,
   │  skeleton.py │   angle / pressure / speed keyframes over t∈[0,1]
   └──────┬───────┘
          │ list[PenState]
   ┌──────┴──────────────────────┐
   ▼                             ▼
backends/nib.py              backends/brush.py
rigid edge: exact swept      parametric soft brush: splay, trailing
hulls; contrast, twist and   tip, per-bristle ink depletion,
flex swell from geometry     dry-brush (feibai)
```

* **Hands choose the backend, scripts don't.** Tibetan is written with a cut bamboo pen
  *and* with brushes; Latin has broad-edge and pointed-pen hands. `hands.py` keys on the
  hand (`latin_textura`, `arabic_naskh`, `tibetan_uchen_pen`, `tibetan_brush`, ...).
* **Nib twist is data, not code.** A stroke's `angle` schedule rotates the nib along the
  path (needed for Arabic and some Greek/Cyrillic hands). See the naskh bowl in the specimen.
* **The brush model is a stand-in with a stable interface.** It consumes the same
  `PenState` stream as the nib renderer, so a true bristle/soft-body simulation can
  replace it later without touching stroke data.
* **Every hand default is `verified=False`** until it has been checked against exemplars.

## Textura calibration

The `latin_textura` hand is fitted to the reference drawings in the repository root
(`calibration/fit_textura.py`, results in `data/hands/latin_textura.json`). One minim
(5-vertex skeleton, a nib angle per vertex), one hairline join and one dot are fitted by
maximising pixel overlap (IoU); letters are compositions of them.

| reference | what is fitted | IoU |
|---|---|---|
| `n.png` | minim, join, nib width, period | 0.965 |
| `m.png` | placement only (same minim) | 0.963 |
| `inodot.png` | placement only (same minim) | 0.926 |
| `dotcirc.png` | dot (nib angle, travel, heading) + ring | 0.967 |

Findings: nib width = one ruling unit (1.05); nib at **36°** through head and stem
(stem width 0.86 nib widths), **twisting to 45°** in the foot, which is what makes the
diamond. A dot is the nib moved ~1.06 nib widths almost perpendicular to its edge.
`inodot.png`'s head is steeper (~44°) than the n/m heads, hence its lower score.

![overlay](calibration/overlay.png)
*black = agreement, red = reference only, blue = engine only*

```bash
python calibration/fit_textura.py     # refit (about 30 s; needs numpy + Pillow)
python calibration/overlay.py         # regenerate the overlay
```

## Executions: same letters, different motion

`scriptorium/glyphs/textualis.py` builds *i n c p t* on the calibrated minim. An
**execution** sets how the pen moves:
* how heads and feet are made, and whether the nib twists;
* whether the pen lifts between letters;
* how *i* is marked;
* slant, wrist-angle drift and hand variation.

The spacing of i and ii comes from measurements of MS 1057/29 (see `notes/`); their nib
angles are guesses until the main-hand minims are fitted.

![five executions of incipit](incipit.png)

## Usage

```bash
cd scriptorium
python examples/specimen.py      # writes specimen.svg
python -m pytest -q tests        # geometry invariants (no dependencies besides pytest)
```

## Keeping the project safe

* All stroke data is plain text (Python/JSON) in git: no binary project files, no
  account-bound storage, nothing that only one tool can open.
* Work happens on branches and is pushed to GitHub, so a lost machine or session
  loses no work.
* Tests check physical invariants (flat nib on a horizontal stroke = hairline, etc.),
  so regressions show up immediately.

## Roadmap

1. ~~Calibrate Textura against the reference drawings~~ (done, see above). Next: a
   lighter *textualis formata* variant from manuscript evidence (see `notes/`).
2. **Ductus data format:** move strokes from code into JSON per glyph (path, angle,
   pressure, speed, stroke order), keyed by Unicode / MUFI code point.
3. **CJK data:** import stroke medians and order from an openly licensed dataset
   (e.g. Make Me a Hanzi; check its license) and drive the brush backend from it.
4. **Exact outlines:** boolean-union the swept hulls into clean outlines for font export.
5. **Per-script hands:** Greek uncial, Cyrillic ustav, Ge'ez, Mkhedruli, naskh, Uchen.
6. **Physical brush:** replace the parametric brush behind the same interface.
