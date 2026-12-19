# English Blackletter

![“tabula raſa”, written by the engine in Textura Quadrata](docs/specimen.svg)

**A digital scribe.** Model the nib, its angle and every movement of the hand, and get
the exact ink they leave. Not a font, a pen.

## Why a pen, not a font

A font stores finished shapes. A scribe never drew shapes: they moved a pen. The heavy
stems, the hairlines, the sharp diamond feet, the way one letter runs into the next:
all of it follows from a broad nib held at an angle and moved by a hand. This project
models the cause, so the shapes follow from it, as they did on the page.

## What it does today

- **An exact engine** (`pen.py`).
  - The nib is a thin rectangle with a width, an angle and a thickness of its own.
  - It moves along straight lines and circular arcs, lifts between strokes, and can turn
    in the hand as it goes.
  - The ink is computed exactly: the true lines and arcs of the swept shape, not a
    sampled approximation, written out as one SVG path.
- **Textura Quadrata** (`letters.py`): the Gothic book hand, built the way the scribe
  built it.
  - Letters are made from strokes (stems, arches, feet, flags, bowls, bars) placed on the
    hand's proportions.
  - The proportions, in nib widths, are measured on a medieval manuscript to the pixel.
  - The engine writes i n m t u h l b d p q. Letters copied from the same manuscript (a,
    c, e, o, r, ſ, a capital M and a comma) are being tried out in `preview/`.
- **Letters that know their neighbours.** A stroke can look at the letter that follows.
  The t's bar runs on into the next letter of its word and ends in a small hook at the
  word's end, as the scribe wrote it. In `preview/`, a p bites into a p or an o after
  it: the two share an upright, and the line's even rhythm runs on through them.
- **Checked by brute force.** Outlines are compared, pixel by pixel, with the ink
  computed directly from the nib's path.

## Try it

You need Python 3, with no extra packages:

```
python3 letters.py plumb quid nihil
```

This writes `specimen.svg`: the words, with faint guides for the baseline, x-height,
ascender and descender, and each letter's edges.

The specimen above comes from `preview/readme_specimen.py`, which also needs Pillow:

```
cd preview && python3 readme_specimen.py "tabula raſa"
```

## How it is built

Three layers, kept apart:

- **The hand:** the nib and the proportions, all in nib widths.
- **The strokes:** each defined once and placed by anchors, such as a stem's column
  and a named height (the baseline, the x-height).
- **The engine:** it unites all the strokes of a line into one exact outline.

## Where it is going

1. **Textura, completed.** The d as the manuscript draws it, letters that share a stem
   ("da"), and the rest of the alphabet. See `notes/textura.md`.
2. **Insular majuscule, from the Book of Kells.** A pen held almost flat, round letters,
   and wedge-shaped heads. A first look is in `notes/kells.md`.
3. **The world's scripts.** Any hand written with an edged pen, reed or quill.

## The repository

| File | What it is |
|---|---|
| `pen.py` | The exact engine. |
| `letters.py` | Textura Quadrata, built from strokes. |
| `sweep.py`, `arch.py`, `m.py` | The first steps: a nib along a line, along an n's shoulder, and the m built from strokes. |
| `preview/` | Letters and fits not yet in `letters.py`, with the manuscript photographs they are measured on; see its README. |
| `notes/` | Where the work stands: `textura.md` and `kells.md`. |
| `manuscripts/` | Manuscript pages, each kept whole, one folder per manuscript, with an index of what each page offers. `flatten.py` straightens a curled page. |
| `docs/` | The specimen at the top of this page. |
| `MUFI v4.0.pdf` | The Medieval Unicode Font Initiative's character recommendation, version 4.0: a reference for medieval characters. |
| `inodot.png`, `n.png`, `m.png`, `dotcirc.png` | Reference drawings: dotless i, n, m, and the dotted circle that carries combining accents. |
