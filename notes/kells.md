# The Book of Kells: first notes

Taken from one image the user supplied: part of the first page (fol. 1r), the text
column on the left, a framed evangelist symbol on the right. The image is 1691 × 1150 px.
It is kept beside these notes as `kells_fol1r.webp`. Closer, sharper crops would help
(see "Resolution" below).

## What it says

The end of the glossary of Hebrew names that opens the book: each name in a large
coloured capital, its meaning in brown ink on the line below. The names are in
alphabetical order (S, S, T, Z), so this is the tail of the list.

| Name | Meaning |
|---|---|
| **S**adoc | *iustificatus* (the justified) |
| **S**idon | *uenatio* (hunting) |
| **T**homas | *abyssus* (the deep) |
| **Z**orobabel | *ipse magister babilonis* (himself the master of Babylon) |

The capitals (S, S, T, Z) are painted, ringed with red dots. Red flourishes fill out
the short lines (after Sadoc, Sidon, babilonis), and groups of red dots stand in the
margins.

## The pen, at first look

- **Held almost flat, near 0°** (Textura: 30°). The o is thickest at its sides and
  thinnest at top and bottom; the stems are the heaviest strokes; horizontal strokes
  are hairlines (the t's roof, the f's bar lying on the baseline). A stroke's weight is
  set by how steep it is: vertical is the full nib, horizontal a hairline.
- **Round letters.** o, c, e, b, d are curves; only the minims are straight.
- **Heads.** Every stem begins with a wedge. On the b's and the l of "babilonis" the
  wedge looks split, like two small horns. How the hand makes the wedge is the first
  pen question.
- **Feet.** Stems end blunt on the baseline, without Textura's diamond foot.

## Measurements (from that image)

The x-height, found as the dense band of ink on each line:

| Line | Band (px, y) | x-height (px) |
|---|---|---|
| iustificatus | 293–325 | 32 |
| abyssus | 749–781 | 32 |
| ipse magister | 976–1009 | 33 |
| Zorobabel | 865–896 | 31 |

- **Stems:** 7–10 px wide at mid-height, mostly 8–9 px (rows across "iustificatus",
  "abyssus", "Zorobabel"); the o's sides 9–10 px.
- **x-height in nib widths:** with the pen flat a stem is about one nib wide, so about
  32 / 8.5 ≈ 3.8, somewhere between 3.5 and 4. To be measured properly.
- **The u's two stems:** about 23 px apart, centre to centre (about 2.7 nib widths).
- **Ascenders and descenders, rough, read by eye from enlarged crops:** the b of
  "babilonis" rises about 17 px above the x-height, its l about 13 px; the tall s of
  "iustificatus" about 21 px; the f descends about 15 px below the baseline. So about
  0.4 to 0.65 of the x-height: short.
- **Resolution:** the stems are only about 8 px wide here; in the Textura exemplar
  ("ſacrum") the nib was 30 px. Enough to read and to take proportions, not to fit the
  pen to the pixel. A closer, sharper crop of a few lines would settle the angle and
  the wedge.

## Letterforms not in the Textura alphabet

- n shaped like a capital N that looks like an H (Sidon, uenatio, babilonis)
- two d's: in "Sadoc" its ascender bends back to the left, in "Sidon" it stands straight
- a tall s inside words; a round S at word ends (iustificatus, abyssus, Thomas, babilonis)
- an f that drops below the line, its bar on the line
- a t like a c with a flat roof
- an open a
- a flat-topped g (magister)
- a y whose tail sweeps left (abyssus)
- an R-shaped r (Zorobabel)

## Proposed steps

1. Measure the hand on this page: pen angle, x-height, ascender, descender, in nib
   widths. Set up a second hand (Insular) beside Textura, on the same engine; `pen.py`
   already takes any nib angle and can twist the pen in the hand.
2. The minim with its wedge head and blunt foot: two or three pen movements that could
   make the wedge, drawn beside the manuscript's i's, for the user to choose by eye.
3. The round letters (o, c, e) with the flat pen. Then the first words from this page:
   "iustificatus", "abyssus".
