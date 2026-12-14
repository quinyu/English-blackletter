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

## What they teach: directions, layout, ideas

Corrected after the user's remark: a typeface carries no scribe's *variation*, but every
stroke in it is a decision about direction, and its layout is an idea about the script.
Some of those decisions may be misguided in execution. They are still measurable as the
designer's model.

### Layout (measured, all three pages)

| | Page 1 | Page 2 | Page 3 |
|---|---|---|---|
| lines | 7 | 7 | 2 |
| line pitch | 162 px | 166 px | 166 px |
| letter band (dense core) | 24 px | 24 px | 24 px |
| pitch / letter band | 6.7 | 6.9 | 6.9 |
| ink above the band (vowel arcs) | 15% | 13% | 10% |
| ink below the band (tails) | 19% | 21% | 20% |
| deepest tail reach, in band heights (median / max) | 5.7 / 6.3 | 5.9 / 5.9 | 4.3 / 5.9 |

* **The space between lines belongs to the tails.** Lines sit about 7 letter-bands apart,
  and tails reach down about 6 of them, stopping just short of the next line. About a
  fifth of all ink lives below the letter band, and another 10-15% above it in vowel arcs.
* **Left edge: a hard alignment with hanging tails.** The letter band starts at the same
  x on every line (page 2: 55-57 px), while tails hang out into the left margin, down to
  x = 1-35 px.
* **Line end:** a doubled shad with a long tail closes each line.

### Directions (edge-direction histogram)

Stem direction is the validated instrument; the others are unvalidated for this script.

* **Upright strokes lean slightly left** (peak at 93-95 deg). That is the validated
  measure; it was +-0.5 deg on synthetic minims.
* **Horizontals near flat** (2-6 deg and 175-177 deg).
* **A 34-36 deg family**, consistent with a cut nib held at about 35 deg, or with diagonal
  strokes. The nib-angle instrument is biased toward dominant edges, so this is an upper
  bound.
* **A strong direction at 165-167 deg** (falling about 14 deg to the right), probably the
  long flat runs of tails and sweeps. Not verified stroke by stroke.
* **Diagonals near 110 deg.**

### What still cannot be learned here

Rhythm, drift, pressure or speed: anything that lives in a hand's variation. For that, a
dbu med manuscript scan is needed, measured with the same instruments, so the typeface's
model and a scribe's practice can be compared.
