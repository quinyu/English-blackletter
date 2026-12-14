# Observations: illuminated calendar page (January)

Source: image shared in a Claude session on 2026-12-14, provenance not yet recorded and
the image is not committed here. Add the shelfmark/library and licence before
committing the image or using it as calibration data.

## What the page is

A calendar leaf from a Book of Hours, almost certainly French and of the later 15th
century (vernacular French saints' names; the style of the border and miniature). This is
an inference from the image, not a catalogued fact.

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
5. **Proportions differ from the reference drawings.** Rough measurement (image is low
   resolution: stems 3-4 px): body ~23 px, line pitch ~52 px, stems ~3.5 px, which gives
   a body of roughly **5 nib widths** against about 4 for the n/m drawings. This is a
   lighter small-module *textualis formata* with smaller feet, so model it as a separate
   hand variant, not a retune of `latin_textura`.
6. **Capital S hairline swashes** are made with the nib corner and rotation: long curling
   hairlines that a fixed-angle nib can't produce. They need angle schedules that turn
   the edge to run along the path.
7. **Ink is a per-stroke attribute:** one page uses red, blue and gold inks plus painted
   initials. The painted initials (KL, the *A*s) are a decoration layer of filled shapes
   and gold, outside pen kinematics.
8. **For calibration from manuscripts:** mask the **show-through** (mirrored text from the
   other side of the leaf is visible in the left columns) and use high-resolution
   captures where a stem is at least about 20 px wide.
