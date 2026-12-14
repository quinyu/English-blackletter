# Observations: illuminated calendar page (January)

Source: The Rosenbach, Free Library of Philadelphia, **MS 1057/29**, Book of Hours, Use of
Paris (Paris or Tours, 1480-1500), leaf image 0002 of the Internet Archive item
`ms_1057_029` (Public Domain Mark). See `ms-1057-29.md` for the whole book.

## What the page is

A calendar leaf from that Book of Hours. The catalogue confirms what the page suggested:
French, 1480-1500, and a "triple-graded French calendar containing many saints associated
with Paris".

* **Month:** January. The top line reads roughly *Ianuier ... xxxi iour* ("January has 31
  days"), with the **KL** monogram (*Kalendae*) as the painted initial.
* **Miniature:** the January labour of the month, feasting: a seated man at a laid
  table being served.
* **Columns, left to right:** golden numbers (*iii*, *xi*, *xix*, *viii*, *xvi*, *v* ...),
  dominical letters **A b c d e f g** (each *A* a painted initial, on the 1st, 8th and
  15th), then the feast for each day.
* **Feasts (1-15 January; my reading, uncertain where marked ?):**
  1 La circuncision (gold), 2 Oct[ave] St Estienne, 3 Ste Geneviève (gold),
  4 Oct[ave] des Innocens, 5 Saint Symeon, 6 L'apyphanie (gold), 7 St Fraimbourc(?),
  8 Saint Lucien, 9 Saint Adrian, 10 St Pol hermite, 11 ?, 12 ?, 13 Saint Hylaire,
  14 Saint Felix, 15 Saint Mor (Maur).
* **Colour grading:** gold for principal feasts, red and blue alternating otherwise.
  Geneviève among the gold feasts suggests a Paris calendar (hedged).

## What it teaches the engine

1. **Minim ambiguity is real and systematic.** *Saint* reads as *Samt*: the *i* has no
   dot, so *in* is three identical minims, the same as *m*. *innocens* is an unbroken
   run of minims. So `ı`, `n`, `m` really are compositions of one minim (as the
   calibration models them), and an `i` needs its own distinguishing mark (a hairline
   stroke or dot) as a separate stroke.
2. **Biting (fused bows).** In *Oct*, *des* and *innocens* adjacent round letters share a
   stroke (o+c, d+e). Glyphs can't be rendered in isolation: the engine needs pair-level
   contextual forms (fusions and r-rotunda after a bow), applied before stroke synthesis.
3. **Letter variants:** round final *s* (*des*, *innocens*); round-backed *d*. Encode
   variants per MUFI (in this repo), with standard Unicode where it exists (ſ U+017F,
   ꝛ U+A75B, ı U+0131).
4. **Abbreviation and punctuation are part of the script:** *Oct'* (octave), *St.*, and
   **points as word separators** (*Samt.lucien.*, *Oct.des.innocens*). The typesetting
   layer has to emit these, not spaces.
5. **Proportions: corrected.** A first estimate from the low-resolution copy (stems 3-4
   px) gave a body of about 5 nib widths. That was wrong: at full resolution the main text
   hand measures **3.2-3.7 nib widths** at a nib angle of about 28.5 deg (see
   `ms-1057-29.md`), close to the n/m reference drawings (about 4 nib widths, 36 deg). A
   1 px error on a 3 px stem is a 30% error; measure only from full-resolution scans.
6. **Capital S hairline swashes** are made with the nib corner and rotation: long curling
   hairlines that a fixed-angle nib can't produce. They need angle schedules that turn
   the edge to run along the path.
7. **Ink is a per-stroke attribute:** one page uses red, blue and gold inks plus painted
   initials. The painted initials (KL, the *A*s) are a decoration layer of filled shapes
   and gold, outside pen kinematics.
8. **For calibration from manuscripts:** mask the **show-through** (mirrored text from the
   other side of the leaf is visible in the left columns) and use high-resolution
   captures where a stem is at least about 20 px wide.
