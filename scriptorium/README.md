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

1. **Calibrate Textura** against `../n.png` / `../m.png` (nib width ratio, x-height in
   nib widths, angle) and set `verified=True`.
2. **Ductus data format:** move strokes from code into JSON per glyph (path, angle,
   pressure, speed, stroke order), keyed by Unicode / MUFI code point.
3. **CJK data:** import stroke medians and order from an openly licensed dataset
   (e.g. Make Me a Hanzi; check its license) and drive the brush backend from it.
4. **Exact outlines:** boolean-union the swept hulls into clean outlines for font export.
5. **Per-script hands:** Greek uncial, Cyrillic ustav, Ge'ez, Mkhedruli, naskh, Uchen.
6. **Physical brush:** replace the parametric brush behind the same interface.
