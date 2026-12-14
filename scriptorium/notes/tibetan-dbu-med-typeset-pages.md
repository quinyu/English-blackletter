# Three Tibetan dbu med pages (shown 2026-12-14): typeset, not handwritten

Provenance not given; the images are not committed. Shown as "particularly rare pages".

## The finding

`calibration/typeset_check.py` counts ink shapes that have a near-identical twin (same
size, IoU >= 0.97). A hand does not repeat itself; a typeface does.

| Source | Shapes | With a twin |
|---|---|---|
| MS 1057/29 p0027 text block (handwritten control) | 257 | **0%** |
| Page 1 (lossy WebP) | 375 | 59% |
| Page 2 (PNG) | 352 | 84% (exact pixel twins; one shape 26 times) |
| Page 3 (PNG) | 84 | 76% (exact pixel twins) |

Consistent with that, the folio markers *[2a]*, *[L.2a]* are set in a LaTeX-style italic.
These are **pages of a digital edition set in a dbu med (cursive) Tibetan typeface**.

## What they can and cannot teach

* **Can:** what one type designer took dbu med to look like:
  * long tails sweeping left under the line;
  * gi gu (vowel i) drawn as wide arcs over the letters;
  * tsheg marks between syllables;
  * shad, and a doubled, tailed shad at the end of each line;
  * stacked letters;
  * a strong thick/thin contrast consistent with a cut (rigid) nib.

  Useful as a clean, consistent test target for instruments.
* **Cannot:** anything about a scribe's motion. Repetition is exact, so there is no
  variation, rhythm or drift to measure. Any measurement describes the font's design.
* For the engine, Tibetan dbu med confirms the hand-level choice already made: a
  rigid-nib family (`tibetan_uchen_pen` exists; dbu med will need its own hand),
  with tails ending in hairlines by nib rotation.

**Next, if wanted:** a real dbu med manuscript scan, to measure the motion this
typeface models.
