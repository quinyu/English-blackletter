# Insular Majuscule: what a modern calligraphy manual teaches, checked against Kells

**Source:** five pages of a printed calligraphy manual, sent by the user. They are the
"Insular & National Scripts" chapter, the "Insular Majuscule" section, pp. 29–33. The title
and author are still to be confirmed with the user.

**Copyright:** the page images are not kept, in the repository or anywhere else. These
notes give the knowledge in my own words, with very short phrases only where the wording
itself matters.

**How to read these notes:** the manual writes for today's calligrapher, with a steel
oblique-cut nib on paper, as the user pointed out about the uncial chart (see
`book-of-kells.md`, *Ductus*). Each claim is set against what our pages measure. Where the
two disagree, the page decides for Kells; the manual is evidence of practice, not of the
scribe.

## The hand

- **Name:** Insular Majuscule, also called Insular Half Uncial. "Majuscule" means the letters
  are larger and heavier than those of the Insular Minuscule that goes with it, not that
  they are capitals. The script has no capitals in the modern sense: chapter openings get
  a larger, often coloured letter, or a line of display capitals. On our pages, the coloured
  initials and the *Breves causae* display lines do this.
- **A slow, prestige hand:** the letters are built from several strokes with many pen lifts.
  It was used for sacred Latin books, Lindisfarne and Kells among them.
- **Kells:** written in the later 8th or early 9th century, probably by Irish and
  Northumbrian monks. At least three scribes wrote it, in insular forms of uncial and half
  uncial. This agrees with the user's account of the hands: A, B, C, and possibly D.
- **The mark of the script:** a wedge-shaped serif on the headline.

## Proportions and pen, against our measurements

| the manual | Kells Hand A, 8v–11r (our measurement) | agreement |
|---|---|---|
| letter body 3–5 pen widths | 4.5 nib widths (`BODY`; nib width from the broadnib instrument) | yes, upper middle |
| pen angle from horizontal up to 15° | pooled 13.5–16.5° by page, single lines 12.5–16.5° on 11r; best fitted angle 16° | at the top edge; Kells sometimes a little steeper |
| ascenders and descenders minimal | ascenders about 1.5–2.5 nib widths above the body (l, D, b, h about 2.0); descenders of f, g, p, x reach 6.2–6.7, so about 2 below the base | yes |
| space between lines about two minim heights | gap/body 1.7–2.3 (pitch 12.2–14.8 nib widths; 8v, 9r, 10r about 2.2; 9v, 10v, 11r about 1.7) | yes |
| clear space inside and between letters | measured advances; word groups 3.5 nib widths apart in the specimen | consistent |

## Serifs and darts: the manual's techniques

- **Wedge serif on a stem** (b, h, i, l and others): a short stroke down at about 45° into
  the top of the stem. A hairline along the top of the wedge may come before it or after it.
  - The captions to the manuscript details give two more ways: a horizontal flick of the
    pen (Lindisfarne), or outlining the wedge with the nib's corner and filling it in.
  - **Kells, measured:**
    - The fitted minim heads are short separate strokes entering the stem from the upper
      left: i at 48°, u at 37° and 53°, N at 27°, minuscule n at 16°.
    - So the minims spread around the manual's 45°, and the n's are flatter, nearer the
      "flick".
    - The ascender heads of l, b, h and upright D are not separate strokes in our model.
      The 9v correction found the head is a wedge leaning up-left, made by the stem's own
      stroke entering from the left and turning down; a separate dash floated off the ink.
    - The manual's separate 45° stroke would leave much the same outline. Our IoU cannot
      tell the two constructions apart. Ink pooling where two strokes overlap might.
      **Open.**
- **Horizontal darts** on d, g, t and z: a thick, wedge-ended horizontal at the headline.
  - The manual makes them with the pen turned over, or with the back of the nib. One
    method: a short diagonal to the right, a short stroke down, then a long pull to the right.
  - g and t have a second dart, made by twisting the nib down to about 15°. The z's long
    horizontal is made with the nib swirled upside down.
  - Its d, g, t and z darts point to something our model cannot draw. A broad nib held at a
    fixed 15–16° makes its horizontals nearly as thin as it can (W·sin 16° ≈ 0.28 W, plus
    the hairline floor). A thick horizontal therefore needs the nib turned, or its corner.
  - Our t's bar is fitted as one straight horizontal stroke (−1.4 to 4.7 nib widths at 0°),
    drawn at the fixed angle.
  - **Measured (see `book-of-kells.md`, *The headline darts, measured*):** the left
    ends of the t bar and of the uncial d's back are about twice the bar's width over the
    first nib width. The extra ink is centred on the bar line, as a turned nib leaves it,
    not above it as a separate wedge stroke would. The pen is at about 35–39° there,
    against the page's 15–16°. g agrees on few instances; z has only one.
  - The Et work found no pen turn in the Et's bowl (the weight was measured, not a turn).
    That finding does not carry over to these bars.

## Letter by letter (the manual's construction)

This records the order of the strokes and the direction where the manual gives it. "Pushed"
means against the easy pull of a broad nib. The last column is our installed fit (`kells_8v_majuscule.json`).

| letter | the manual | our skeleton |
|---|---|---|
| a, oc form | three strokes: the left c, whose first part is pushed; then the right c in two. The bowl should be roomy. The manual calls this form common | 2 strokes; 11r's a is two open c's (`book-of-kells.md`, 11r) |
| a, uncial | a diagonal, then the bowl, ending in a skated hairline | no glyph (not seen in Hand A so far) |
| b | wedge; stem curving slightly left; bowl. The top of the stem sits over the bowl. The Kells detail: the ascender slants right, its wedge balanced over the bowl | 2 strokes (stem with its head; bowl) |
| c | the curve, then the top as a separate, pushed stroke | 2 strokes |
| d, uncial | the dart first, with the nib turned over, then the back and the bowl | 2 strokes; the back runs from the point left of the bowl, over the top and down (the pull ductus) |
| d, upright | bowl; stem; then the wedge at the top and the thickening at the foot | 2 strokes (bowl; stem with its head) |
| e | the curve; the top of the eye; the tongue. The tongue may run out to the right and end in a dart | 2 strokes |
| f | wedge; then stem and foot in one movement; top arm; a low arm on the stem. The thick base: move the pen a little right of the stem and push up to about half-way | 4 strokes; descends to 6.7 |
| g | two headline darts with the back of the nib, then the descender | 2 strokes |
| h, l | wedge; stem; arch or foot. The second and third strokes may be one | h 2, l 1 |
| i, j | wedge; stem. The j's tail is skated | i 2 (wedge, stem) |
| k | wedge; stem; the arc in two strokes | no glyph |
| m | wedge, then the rest without lifting the pen | 4 strokes (wedge, stem, two arches) |
| n | either form may be used. Minuscule: wedge, stem, arch. Majuscule N: two wedge-and-stem pairs and the crossbar. The crossbar may be stretched right to fill the end of a line | n 3 strokes, N 5 strokes: the same construction |
| o | two opposing strokes | 2 strokes |
| p | wedge, then stem and bowl in one stroke | 3 strokes |
| q | the c; the top serif (a variant of the wedge); the stem | 2 strokes |
| R | wedge; stem; bowl and leg | 4 strokes |
| s (round) | the main curve, then the top, in three strokes | 1 stroke |
| t | the dart and the bar (a second dart made by twisting the nib), then the curve; the last stroke is pushed | 2 strokes (the bar first, then the curve: as the manual, unlike the uncial chart) |
| u, v | two wedge-and-stem pairs, the first stem curved; v is written as u | 4 strokes: the same |
| w | two u's joined | no glyph |
| x | a thick diagonal, then the crossing hairline, skated or drawn with the nib's corner | 2 strokes |
| y | a u whose right stem runs below the line | no glyph (11r has *hyrusalem* with the insular y: compare with the page before drawing it) |
| z | the dart; the long horizontal with the nib swirled over; the third stroke with the nib's edge | 3 strokes |

## What the manuscript details in the manual show

- **Kells, Beatitudes page:** a bar over *spu* marks the abbreviation of *spiritu*; such
  bars are used for words that recur often. On our pages the same device gives *dō*, *dī*
  and *xp̄o*.
  - On that page an n in the 13th line has its crossbar drawn out to fill the line. This is
    the majuscule-N stretch that the manual teaches for line ends.
  - Not yet seen on 8v–11r, which use rosettes and fillers. **Check at line ends from now
    on.**
- **Kells, opening of Mark:** the ascender of b leans right, and its wedge sits over the bowl.
- **Lindisfarne:** three a forms on one page, among them the oc form. The headline wedges
  are made with a horizontal flick.
  - Lindisfarne is written by one scribe, Eadfrith. The Durham Gospels hand is very close
    to his. Other members of the family are Echternach and Durrow.
- **Decoration** (dots round initials, interlace): outside the scope of the letter engine.

## What follows for the project

1. **No change to the engine on the manual's word alone.**
   - Its proportions and pen angle agree with what we measured.
   - Its pushed strokes conflict with our ductus rule: where the ink cannot show the
     direction, the stroke goes the way a broad pen pulls. The pushed strokes are the c's
     top, the t's last stroke, the start of the oc a, and the f's base pushed up.
   - The manual is evidence of a modern practice. These directions stay recorded here as
     the alternative, to be decided from stroke ends and overlaps on the page.
   - A rigid nib's mark does not show them in any case.
2. **Tests to make, in order of use:**
   - ~~the thickness profile along the headline bars of t, d and g~~: measured, a pen turn
     at the start (`book-of-kells.md`);
   - the stretched N crossbar at line ends;
   - one wedge stroke or two (ink overlap) on the ascender heads;
   - the insular y of *hyrusalem* against the manual's y.
3. **Stroke order:** the manual draws the t's bar before its curve, as our model does. The
   uncial chart had the curve first.
