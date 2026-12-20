# Paris, Bibliothèque de l'Arsenal, Ms-290

Source: gallica.bnf.fr / Bibliothèque nationale de France. Bibliothèque de l'Arsenal,
Ms-290. Gallica's terms allow non-commercial reuse of its images with this credit.

The book opens with a calendar, as Books of Hours, psalters and breviaries do. The
pages the user showed earlier (Psalms 8 and 44, a Gospel of Luke) suggest a Book of
Hours; Gallica's own record would settle it.

## How the pages are kept

- We go through the book page by page, from the first. Each page is kept whole, as
  the user took it from Gallica, and named by its folio: `f001r`, `f001v`, `f002r`.
- Gallica blocks automated downloads, so every image here is a screenshot the user
  took by hand.
- Each page gets an entry below:
  - what it is, its first words, its layout and its scale;
  - a reading;
  - the forms worth taking, by line and word;
  - what was left behind.
- Measurements (fits) are made only where a nib width spans 25 px or more. Each entry
  ends with the closer shots that would repay a zoomed screenshot.
- When a letter's form is uncertain, nothing is built on it (the user's rule): no
  expansion, no form worth taking, no finding, no argument. It is transcribed with a dot
  under it (c̣), its possible readings are named, and it goes to the closer shots.
  Words completed from context, not from strokes, stand in square brackets.
- `../flatten.py` measures and removes the bend of a curled leaf, where one curve fits
  every line of the page.
- `../rulings.py` traces the ruled lines, which the scribe drew straight on a flat leaf.
  It shows how a leaf is bent and whether one curve fits it, and can flatten the page
  by the rulings' own curve (`--out`).

## f. 1r: calendar, January 1–14

First words: "Januarius habet di-/es xxxj."

| File | What it is |
|---|---|
| `f001r.webp` | The whole page, 512 × 727 px, with Gallica's credit line at the foot. |
| `f001r_viewer.webp` | The same page larger, 877 × 1063 px, from Gallica's viewer. The foot of the page is hidden behind the viewer's controls. Measurements are taken on this one. |
| `f001r_forms.webp` | The forms worth taking, with the bend removed, enlarged three times. |

### Layout

- One text block inside a drawn gold frame: 2 heading lines, then one line for each
  day, January 1–14 (the month runs on over the page).
- Each day's line has three columns:
  - the golden number (for finding the new moons);
  - the Sunday letter, A to g;
  - the feast, if any.
- Only four days have a feast, so the page is mostly ruled lines.
- Around the block:
  - a "KL" monogram (blue on gold) at the head, a full floral border, and two
    roundels: a two-faced head (Janus) on the right, and a man seated by the fire
    below;
  - the folio number "I" and the shelfmark "(290)" at the top right, in later hands.

### Scale

- The x-height is about 20 px in `f001r_viewer.webp`. With the hand's 3.4 nib widths
  to the x-height, that is about 6 px to a nib width: a quarter of what a fit needs.
- The forms can be read here; they cannot be measured.
- The lines are 42.6 px apart, about 2.1 x-heights. This is the calendar's ruling, which
  need not be the text pages'.

### The bend

- The leaf curls towards the binding, so every written line droops to the right.
- The slope is 4.8° near the gutter and 4.0° at the outer edge.
- Vertical lines stay within 1° of upright, so the photograph is not rotated; the page
  is bent.
- `../flatten.py` fits one curve to the baselines of five written lines and shifts each
  column of pixels by it:
  - 67 of 99 slices kept, rms 1.1 px;
  - the frame's lower edge, which was not part of the fit, goes from 4.3° to −0.2°.
- Near the gutter the leaf also turns away from the camera, so widths there are slightly
  foreshortened.
- To reproduce:

```
cd manuscripts
python3 flatten.py ars290/f001r_viewer.webp flat.png \
    --line 262 560 235 282 25 --line 262 560 440 492 25 \
    --line 262 565 605 670 50 --line 262 470 720 790 50 --line 265 420 195 240 60
```

### Reading

Heading: "Januarius habet di-/es xxxj." (January has 31 days.)

| Day | Golden number | Letter | Feast |
|---|---|---|---|
| 1 | iij | A | Circumciſio dñi (pale) |
| 2 | | b | |
| 3 | xj | c | |
| 4 | | d | |
| 5 | xix | e | |
| 6 | viij | f | Epiphania dñi (pale) |
| 7 | | g | |
| 8 | xvj | A | |
| 9 | v | b | |
| 10 | | c | Pauli p̄mi heremite |
| 11 | xiij | d | |
| 12 | ij | e | |
| 13 | | f | hilarij epī. |
| 14 | x | g | |

- The golden numbers are the usual ones for January, which confirms the reading.
- The two great feasts and the A's are pale. Either they were written in another colour
  that has faded, or the ink has worn; the photograph cannot tell which.
- Expansions:
  - dñi: domini;
  - p̄mi: primi (Paul the first hermit);
  - hilarij epī.: Hilarii episcopi (Hilary, bishop).

### Forms worth taking

1. **The j.**
   - In numerals every final i is a j, even alone after x or v: iij, xj, viij, xvj,
     xiij, ij, xxxj.
   - In words a single final i stays an i (Pauli, p̄mi, dñi, epī). Only the second of
     two i's is a j (hilarij).
   - Its tail drops below the line and turns back to the left.
   - This settles the "ebrij" of "abbates ebrij".
2. **The tittles.** The i's carry slanted hairlines, not dots (Pauli, p̄mi). Over "ij"
   there are two (hilarij).
3. **The h's tail.** The second leg runs below the baseline and curls back left under
   the letter. It is clearest in "hilarij", line 13; "habet" (heading) and "heremite"
   (line 10) have it too.
4. **Long and round s.** The long ſ is used inside a word (Circumciſio), the round s at
   a word's end (Januarius, dies).
5. **The round d.** Every d on the page is round, its ascender sweeping back to the
   left: the letter column (days 4 and 11), "di-" and "dñi".
6. **The letters a to g, standing alone** (the Sunday letters):
   - f and g, which we have not drawn:
     - the f has a hooked head and a bar at the x-height, and its stem ends a
       little below the baseline;
     - the g has a closed upper bowl, with a lower bowl swept out to the left;
   - two b's: day 2's ascender ends in a hairline loop, day 9's is plain;
   - c and e: a c with a hooked head, two e's.
7. **x and v** in the numerals, which we lack:
   - the x is a heavy falling diagonal crossed by a hairline;
   - the v of "viij" starts with a hairline lead-in from the left.
8. **Abbreviation marks.**
   - dñi has a hairline over the n.
   - p̄mi has a slanted hairline over the p, for "ri".
   - epī ends with a hairline over its last letters and a point.
   - A long hairline rises to the right after "epī"; its meaning is unclear.
9. **Capitals.**
   - J (Januarius) is a tall stem with a flag at its top. It reaches from well above
     the x-height to just below the baseline and ends there in a short hairline to the
     left.
   - C and E open the two great feasts.
   - The P of "Pauli" is an enlarged p, rising above the x-height.
   - "hilarij" has no capital.
10. **The t's bar runs into the e** in "heremite", as our t already does.

### Left behind

- The border, the roundels and the painted "KL": painting, not pen work.
- Show-through from f. 1v in every empty line, and a dark smudge over days 1–7 on the
  right.
- The later folio number and shelfmark.

### Closer shots wanted

- "hilarij epī." (line 13): the h's tail, the j, the tittles.
- The Sunday letters f and g (lines 6–7, 13–14).

## f. 1v: calendar, January 15–30

First words: "mauri abbatis". There is no heading; the month runs on from f. 1r.

| File | What it is |
|---|---|
| `f001v.webp` | The whole page, 512 × 727 px, with Gallica's credit line at the foot. It is the only size we have of this page. |
| `f001v_forms.webp` | The forms worth taking, with the bend removed, enlarged four times. |

### Layout

- A verso, so the gutter is on the right.
- The same three columns as f. 1r, on 16 lines: January 15–30.
- The 31st (c, golden number iij) has no line.
  - f. 1r and f. 1v have 16 ruled lines each. Two heading lines and 31 days need 33.
  - Under the 30th's b there is only a small hairline, and nothing shows under the
    numerals. f. 2r begins with February.
  - f. 3v writes March's 31st small, below the block. This hairline may be January's
    31st written the same way, but it is too small to read.
- The page has no border. The flowers around the block are f. 1r's border showing
  through.
- The library's round stamp, "BIBLIOTHEQUE DE L'ARSENAL", is at the lower left.

### Scale

- The x-height is about 10 px, so a nib width is about 3 px.
- The letters can be told apart, but their strokes cannot. This page gives rules, not
  shapes.

### The bend

- The leaf lies nearly flat for most of the block and curls only near the gutter.
- A parabola cannot follow that: it tilted the flat part by 6 px. So `../flatten.py
  --gutter right` fits a knee instead:
  - up to x = 310 the lines fall 2.1° to the right;
  - from there they turn and rise towards the gutter, to 10.8° at the end of the
    longest lines (x = 462);
  - 59 of 65 slices kept, rms 0.92 px;
  - after correction the four lines lie level within 1–2 px, numerals included.
- Vertical lines lean 0.3°.
- To reproduce:

```
cd manuscripts
python3 flatten.py ars290/f001v.webp flat.png --gutter right \
    --line 288 460 98 132 50 --line 236 460 140 178 50 --line 236 470 322 368 50 \
    --line 288 470 426 470 50 --line 226 306 120 144 50 --line 250 306 456 486 50
```

### Reading

| Day | Golden number | Letter | Feast |
|---|---|---|---|
| 15 | | A | mauri abbatis |
| 16 | xviij | b | |
| 17 | vij | c | Anthōi abbatis |
| 18 | | d | |
| 19 | xv | e | |
| 20 | iiij | f | fabiani ⁊ ſebaſtiāi |
| 21 | | g | Agnetis uirg̃is. |
| 22 | xij | A | Vincentij mar̄ |
| 23 | i | b | |
| 24 | | c | |
| 25 | ix | d | Conuerſio pauli |
| 26 | | e | |
| 27 | xvj | f | |
| 28 | v | g | |
| 29 | | A | Agnetis ſecundo. |
| 30 | xiiij | b | |

- Expansions:
  - Anthōi: Antonii;
  - ſebaſtiāi: Sebastiani (the mark over the a is too small to see here);
  - uirg̃is: virginis;
  - mar̄: martyris;
  - Agnetis ſecundo: Agnes's second feast.
- Days 27 and 28 read xvj and v, but the cycle the other numbers follow wants xvij and
  vj. On f. 2v, at the same scale, xvij shows all four of its strokes. So these really
  are one i short: a slip by the scribe, as far as the photographs show.
- "Agnetis ſecundo" stands on the 29th's line; calendars commonly give it the 28th.
- Every line is in the same dark ink: stroke cores measure 54–72 (on a scale of 255),
  against 104 for f. 1r's pale "Epiphania". The A's are dark here too. So f. 1r's pale
  lines are not a rule for A's or for saints; whether they mark the great feasts, later
  pages may show.

### Forms worth taking

1. **The j, again.**
   - Numerals: xviij, vij, iiij, xij, xiiij. Four is written iiij, not iv.
   - Words: "Vincentij" has the second i of its ii as a j, like "hilarij".
   - The lone "i" of the 23rd is too small to tell whether it is an i or a j.
2. **⁊ (et)** in "fabiani ⁊ ſebaſtiāi", with a point before it.
3. **u for v.** "uirg̃is" and "Conuerſio" write u where we say v. V appears only as a
   capital (Vincentij).
4. **Long and round s.** ſ at the start of a word (ſecundo) and inside one (ſebaſtiāi,
   Conuerſio); round s at the end (abbatis, Agnetis, uirg̃is). This is the same rule as
   on f. 1r.
5. **Capitals.**
   - A (Anthōi, Agnetis twice): a two-storey a, enlarged, with a hairline lead-in at
     its foot.
   - V (Vincentij) and C (Conuerſio).
   - The f of "fabiani" has a flourish down to the left.
   - "mauri" and "pauli" have no capital.
6. **Joins and bites, to be confirmed by closer shots:**
   - "abbatis" in line 15: the first b seems to give its bowl up to the second b's
     stem, a bite like our pp. In line 17 both b's look whole.
   - "ſecundo": the round d and the o seem to share a stroke, like "do" in the Esdras
     segment.
   - "ſebaſtiāi": the ſt may be joined. This bears on the open ſt ligature.
   - "Anthōi": the t's bar runs into the h, as our t's does.
7. **Abbreviation marks.**
   - A bar over o (Anthōi) and over g (uirg̃is).
   - A hairline rising from the r (mar̄).

### Left behind

- f. 1r's border showing through, the library stamp, and f. 1r's shelfmark showing
  through at the top.

### Closer shots wanted

- "mauri abbatis" and "Anthōi abbatis" (lines 15, 17): the bb.
- "fabiani ⁊ ſebaſtiāi" (line 20): ⁊ and ſt.
- "Agnetis ſecundo." (line 29): the do.

## f. 2r: calendar, February 1–14

First words: "Febꝛuarius habet / dies xxviij."

| File | What it is |
|---|---|
| `f002r.webp` | The whole page, 512 × 727 px, with Gallica's credit line at the foot. The edge of f. 1v shows at the left. |
| `f002r_forms.webp` | The forms worth taking, as photographed, enlarged four times. |

### Layout

- A recto, so the gutter is on the left.
- As on f. 1r:
  - a "KL" monogram;
  - two heading lines, then February 1–14 in the same three columns;
  - a full border, with two roundels: two fish (Pisces, February's sign) on the
    right, and a man at work out of doors below.

### Scale

- The x-height is about 10 px, so a nib width is about 3 px, as on f. 1v.

### The bend

- `../rulings.py` traces 18 rulings. They fall to the right: about 5° across the middle
  third of the block, and 1–3.5° across the outer third.
- Near the gutter the traced rulings disagree, from about 0° to 10°. The numerals, the
  Sunday letters and the show-through confuse the tracer there, and the photograph
  cannot settle it.
- Neither of `../flatten.py`'s curves fits well: each drops a quarter of the points. On
  the written lines, the two disagreed by up to 7 px on the numerals.
- So the page is left as photographed; at this size it reads well enough. If a closer
  shot of this page is to be measured, its bend will be measured on that shot.
- To reproduce: `python3 rulings.py ars290/f002r.webp 66 322 140 485 300 --gutter left`
  (from `manuscripts/`).

### Reading

| Day | Golden number | Letter | Feast |
|---|---|---|---|
| 1 | | d | Bꝛigide uirginis |
| 2 | xj | e | Purificatio marie |
| 3 | xix | f | blaſij epi |
| 4 | viij | g | |
| 5 | | A | Agathe uirginis |
| 6 | xvj | b | |
| 7 | v | c | |
| 8 | | d | |
| 9 | xiij | e | Appolonie uirg̃is |
| 10 | ij | f | |
| 11 | | g | |
| 12 | x | A | |
| 13 | | b | |
| 14 | xviij | c | Valentini epī. |

- The golden numbers all agree with the cycle.
- The Purification:
  - the P of "Purificatio" and day 2's letter e are pale and warm in colour (stroke
    core 93, against 55–65 for the rest of the line);
  - the rest of the line is as dark as any on the page.
- Expansions:
  - uirg̃is: virginis, written in full for Brigid and Agatha;
  - epi, epī: episcopi.
- A small circle stands in the feast column on day 7.

### Forms worth taking

1. **The r rotunda (ꝛ).**
   - It follows a b or B: Febꝛuarius, Bꝛigide.
   - After vowels the r stays upright: uirginis, marie, Purificatio. So far every r
     after a vowel, on all three pages, is upright.
   - This is the rule the r rotunda on our open list needs.
2. **p, p, o in "Appolonie"**: the sequence of "ſuppoſe".
   - The two p's and the o seem to share strokes, but at 3 px to a nib their shapes
     cannot be read.
   - It bears directly on the bitten o still to be chosen (K2 or K2h). A closer shot
     of this word comes first.
3. **epī's long hairline.**
   - "Valentini epī." carries the long rising hairline already seen in "hilarij epī."
     on f. 1r. It may be the abbreviation mark, drawn long. But f. 4r has the same
     hairline after an f and after "egiptiace", where nothing is abbreviated, so it
     may be a flourish of this scribe's.
   - "blaſij epi" shows none.
4. **The j** again: blaſij; numerals xj, viij, xvj, xiij, ij, xviij, xxviij.
5. **Capitals.**
   - B (Bꝛigide), with a hairline lead-in.
   - A (Agathe, Appolonie), as on f. 1v.
   - V (Valentini): a bowl with its stem leaning back, like a round d with a lead-in.
   - F (Febꝛuarius): a long s with a flourish, like the f of "fabiani" on f. 1v.
   - "blaſij" has no capital.
6. **Joins.**
   - The t's bar runs into the h (Agathe).
   - The d and e touch (Bꝛigide).
7. **The s rule holds**: ſ inside a word (blaſij), round s at the end (Febꝛuarius,
   dies, uirginis).

### Left behind

- The border, the roundels and the painted "KL".
- The edge of f. 1v at the left.
- Show-through from f. 2v in the empty lines.
- The folio number "2".

### Closer shots wanted

- "Appolonie" (line 9): the ppo. This one first.
- "Febꝛuarius" (heading) and "Bꝛigide" (line 1): the r rotunda, and the de.
- "Valentini epī." (line 14): the V and the hairline.

## f. 2v: calendar, February 15–28

First words: no heading. The page opens with the numerals "vij d", and its first feast
is "Cathedra petri".

| File | What it is |
|---|---|
| `f002v.webp` | The whole page, 512 × 769 px, with Gallica's credit line at the foot. The edge of f. 3r's border shows at the right. |
| `f002v_forms.webp` | The forms worth taking, with the bend removed, enlarged four times. It ends with f. 1v's doubtful numerals beside this page's. |

### Layout

- A verso, so the gutter is on the right. There is no border: f. 2r's border, roundels
  and text show through.
- The same three columns on 16 ruled lines. February 15–28 fill 14 of them; the last
  two are empty.
  - February takes 30 of its two pages' 32 lines. January needed 33 and had 32, which
    is why its 31st was dropped.
- "Vigilia" (day 23) stands at the right end of the feast column, with a point at the
  column's left.

### Scale

- The x-height is about 10 px, so a nib width is about 3 px.

### The bend

- `../rulings.py` traces 21 rulings. They lie within about 1° of level across the first
  two thirds of the block, then rise towards the gutter by about 7–8° across the last
  third.
- One curve fits them all: a knee at x = 358, 740 of 812 points kept, rms 0.65 px.
- `../flatten.py` on the written lines agrees:
  - a knee at x = 332, the lines level (0.4°) up to it, then curling to 9.6° at
    x = 442;
  - 47 of 57 slices kept, rms 0.76 px.
- After flattening, the rulings, which were not part of that fit, lie level within
  about 1–2 px.
- To reproduce:

```
cd manuscripts
python3 rulings.py ars290/f002v.webp 196 456 105 505 250 --gutter right
python3 flatten.py ars290/f002v.webp flat.png --gutter right \
    --line 280 452 282 305 50 --line 285 445 336 358 50 --line 196 452 432 458 50 \
    --line 355 452 303 330 50 --line 196 290 113 136 50 --line 196 290 360 384 50
```

### Reading

| Day | Golden number | Letter | Feast |
|---|---|---|---|
| 15 | vij | d | |
| 16 | | e | |
| 17 | xv | f | |
| 18 | iiij | g | |
| 19 | | A | |
| 20 | xij | b | |
| 21 | i | c | |
| 22 | | d | Cathedra petri (pale) |
| 23 | ix | e | Vigilia |
| 24 | | f | mathie apli (pale) |
| 25 | xvij | g | |
| 26 | vj | A | |
| 27 | | b | |
| 28 | xiiij | c | Romani mart̃is. |

- The golden numbers all agree with the cycle. This page's xvij, beside f. 1v's,
  showed that f. 1v's 27th and 28th really are one i short.
- Expansions:
  - Cathedra petri: the Chair of Peter;
  - Vigilia: the vigil of the next day's feast;
  - mathie apli: Mathie apostoli (Matthias, apostle);
  - mart̃is: martiris.
- The pale lines.
  - "Cathedra petri" and "mathie apli" have stroke cores of 76 and 84, against about 50
    for "Vigilia" and "Romani".
  - So far every pale line is a great feast:
    - Circumcision and Epiphany (f. 1r);
    - the P of the Purification (f. 2r);
    - Peter's Chair and Matthias (here).
  - But the rest of the Purification, and the Conversion of Paul (f. 1v), are dark. A
    pattern to watch, not a rule.

### Forms worth taking

1. **The r after a round d** in "Cathedra". At this size it cannot be told whether it is
   ꝛ or upright; the rule seen on f. 2r predicts ꝛ.
2. **Two V's.**
   - "Vigilia" has an angular V: a heavy diagonal with a hairline lead-in.
   - "Valentini" (f. 2r) and "Vincentij" (f. 1v) have a round one.
3. **Capital R** (Romani): its stem runs below the line and ends in a hairline to the
   left, like the J of "Januarius".
4. **Capital C** (Cathedra), as on f. 1r and f. 1v.
5. **Abbreviation marks**:
   - a hairline over "ti" in mart̃is;
   - a hairline at the l of "apli".
6. **The t's bar runs into the h** again: "Cathedra", "mathie".
7. **The j** again: vij, iiij, xij, xvij, vj, xiiij. The lone i of the 21st, like the
   23rd's on f. 1v, is too small to call.

### Left behind

- f. 2r showing through: its text, border and roundels.
- The edge of f. 3r's border at the right.

### Closer shots wanted

- "Cathedra petri" (line 22): the r after the round d.
- "Vigilia" (line 23) and "Romani mart̃is." (line 28): the V and the R.

## f. 3r: calendar, March 1–14

First words: "Marcius habet di-/es xxxj."

| File | What it is |
|---|---|
| `f003r.webp` | The whole page, 512 × 769 px, with Gallica's credit line at the foot. The edge of f. 2v shows at the left. |
| `f003r_forms.webp` | The forms worth taking, flattened by the rulings' curve, enlarged four times (the M ten times). |

### Layout

- A recto, so the gutter is on the left.
- As on f. 1r and f. 2r:
  - a "KL" monogram;
  - two heading lines, then March 1–14 in the three columns;
  - a full border, with two roundels: a ram (Aries, March's sign) on the right, and a
    man at work below.
- Only one feast in fourteen days.

### Scale

- The x-height is about 10 px, so a nib width is about 3 px.

### The bend

- `../rulings.py` traces 18 rulings. They fall to the right: about 4° across the middle
  third of the block and about 2° across the outer third. Near the gutter the traces
  disagree, as on f. 2r.
- This time one curve fits them all:
  - a parabola, falling 7.5° at the gutter side (x = 60) and 0.7° at the outer edge
    (x = 322);
  - 579 of 659 points kept, rms 0.61 px.
  - Seeded from another column (x = 290), the curve is the same within a degree.
- The written lines alone give a shallower curve (3.4° to 1.7°): the scribe's lines ran
  about a degree shallower than the ruling.
- So the page is flattened by the rulings' curve.
  - Afterwards the rulings lie level (0.0–0.2°), seeded from either column.
  - The written lines end within 1° of level.
- To reproduce:
  `python3 rulings.py ars290/f003r.webp 60 322 140 485 220 --gutter left --out flat.png`
  (from `manuscripts/`).

### Reading

| Day | Golden number | Letter | Feast |
|---|---|---|---|
| 1 | iij | d | |
| 2 | | e | |
| 3 | xj | f | |
| 4 | | g | |
| 5 | xix | A | |
| 6 | viij | b | |
| 7 | | c | Perpetue ⁊ felicitatis (pale) |
| 8 | xvj | d | |
| 9 | v | e | |
| 10 | | f | |
| 11 | xiij | g | |
| 12 | ij | A | |
| 13 | | b | |
| 14 | x | c | |

- The golden numbers are January's, as the cycle has it, and all agree with it.
- "Perpetue ⁊ felicitatis" is pale (stroke core 70, against 45 for the heading). Perpetua
  and Felicity are not a great feast, so the pale lines do not mark a feast's rank.
  Whether they are another ink or later additions, the photographs cannot tell.

### Forms worth taking

1. **A round M** (Marcius), the only capital M so far.
   - It has a hairline left side with a lead-in, a heavy middle stem, and a heavy
     right bowl that curls in at its foot.
   - It answers "M broken or round" for this hand: round.
   - Our capital M is improvised; this is the hand's own. Its strokes cannot be read at
     3 px to a nib, so it heads the closer shots.
2. **⁊** again, set close between "Perpetue" and "felicitatis".
3. **Capital P** (Perpetue), too pale to read its strokes.
4. **The heading repeats f. 1r's forms**: the h's tail (habet), round s at a word's end
   (Marcius, dies), xxxj.
5. **The j**: every final i of a numeral is a j (iij, xj, viij, xvj, xiij, ij, xxxj).

### Left behind

- The border, the roundels and the painted "KL".
- The edge of f. 2v at the left.
- Show-through from f. 3v.
- The folio number "3".

### Closer shots wanted

- "Marcius" (heading): the M. This one first.
- "Perpetue ⁊ felicitatis" (line 7): the P and the ⁊, if the pale ink allows.

## f. 3v: calendar, March 15–31

First words: no heading. The page opens with the letter "d" alone, and its first feast
is "Juliane uirg̃is".

| File | What it is |
|---|---|
| `f003v.webp` | The whole page, 512 × 769 px, with Gallica's credit line at the foot. The edge of f. 4r's border shows at the right. |
| `f003v_forms.webp` | The forms worth taking, flattened by the rulings' curve, enlarged four times (the J ten times, the foot of the block six). |

### Layout

- A verso, so the gutter is on the right. There is no border: f. 3r's border shows
  through.
- The same three columns on 16 ruled lines: March 15–30.
- The 31st has no line. Below the block, a small "·iij" stands under the golden
  numbers and a small mark under the Sunday letters. These are the 31st's golden
  number (iij) and, it seems, its letter (f), squeezed in under the ruling.
  - March, like January, needs 33 lines (two for the heading, 31 for the days), and its
    two pages have 32.
  - For January's 31st, see f. 1v.

### Scale

- The x-height is about 10 px, so a nib width is about 3 px.

### The bend

- `../rulings.py` traces 21 rulings. They fall about 1.5° to the right across most of
  the block and curl only in its last fifth, towards the gutter.
- Both curves fit; the knee a little better:
  - knee at x = 408: 1.4° up to it, then turning to −7.2° at x = 456; 765 of 829
    points kept, rms 0.57 px;
  - parabola: 2.1° at x = 196 to 0.2° at x = 456; 769 of 829 kept, rms 0.70 px;
  - seeded from another column (x = 380), the knee comes at 412, with the same slopes
    within 0.3°.
- The page is flattened by the knee.
  - Afterwards the rulings lie level within 0.1° across the block, seeded from either
    column; at the gutter end, within 1°.
  - Flattening by the parabola instead leaves the gutter curl in the rulings.
- The writing:
  - in the photograph, the feast lines already lie level within about 1 px from
    x = 306 to 450;
  - on the same line, the numerals sat 4–7 px above the feast words before flattening,
    and 2–4 px after.
- To reproduce:
  `python3 rulings.py ars290/f003v.webp 196 456 100 500 250 --gutter right --out flat.png --shape knee`
  (from `manuscripts/`).

### Reading

| Day | Golden number | Letter | Feast |
|---|---|---|---|
| 15 | | d | |
| 16 | xviij | e | Juliane uirg̃is |
| 17 | vij | f | |
| 18 | | g | |
| 19 | xv | A | |
| 20 | iiij | b | |
| 21 | | c | |
| 22 | xij | d | |
| 23 | i | e | |
| 24 | | f | |
| 25 | ix | g | Annūtiacio marie |
| 26 | | A | |
| 27 | xvij | b | |
| 28 | vj | c | |
| 29 | | d | |
| 30 | xiiij | e | |
| 31 | iij (below the block) | f? (a small mark below the block) | |

- The golden numbers all agree with the cycle, the 31st's iij included.
- Expansions:
  - uirg̃is: virginis. The word lacks "in", so it must carry a mark; the hairline over
    the gi is it.
  - Annūtiacio marie: Annuntiatio Mariae, the Annunciation. The bar over the u stands
    for an n. The e of "marie" sits at the very edge of the gutter; f. 4r's
    photograph shows the word's end, "…arie", from the other side.
- Juliana of Nicomedia is usually kept on 16 February. Here she stands on 16 March,
  and 16 February on f. 2v is empty. That may be a slip of one month, or this
  calendar's own use.
- The ink:
  - the Annunciation is a little paler than Juliana (stroke cores 75 and 60);
  - the two Sunday-letter A's are pale (87 and 112, against 47–65 for the other
    letters), as on f. 1r and unlike f. 1v.
- The faint writing across the lines of the 28th and 29th is not a feast of March. It
  is f. 2v's "Romani mart̃is." seen through the leaf (see Left behind).

### Forms worth taking

1. **The J, again** (Juliane).
   - It has a flag at its head, coming from the left. The stem runs below the baseline
     and ends there in a hairline to the left.
   - It is f. 1r's J of "Januarius", so the hand has one J.
2. **The A of "Annūtiacio".**
   - Only its stem shows, rising above the x-height, with a hairline flag at its head.
   - A point stands at its foot. The bowl may be too pale to show. The point may be
     where the hairline lead-in of f. 1v's and f. 2r's A's begins.
3. **ū**: a bar over the u for a following n. It joins the abbreviation marks seen so
   far: ō, g̃, ñ, ī, p̄, r̄ and t̃.
4. **The 31st's numerals**, written small below the ruling, with a point before iij.
5. **The j** again: xviij, vij, iiij, xij, xvij, vj, xiiij. The lone i of the 23rd is,
   as on ff. 1v and 2v, too small to call.
6. **The Sunday letters f and g** again, as on f. 1r: the f with a hooked head and a
   bar; the g with a closed upper bowl and a lower bowl swept out to the left.

Not taken, because its form is uncertain: the t's bar may run into the i of
"Annūtiacio", but the join cannot be read at this size.

### Left behind

- f. 3r showing through, mirrored:
  - its heading on the first line;
  - "Perpetue ⁊ felicitatis" on the 23rd's line;
  - its numerals and letters at the right.
- f. 2v seen through the leaf, the right way round: "Romani mart̃is." across the lines
  of the 28th and 29th.
  - When this page lies open, f. 2v lies face up under f. 3r.
  - Matched against f. 2v, the faint ink lines up with f. 2v's "Romani" at a shift of
    6 px right and 1 px down, about five standard deviations above chance.
  - f. 2v's "Vigilia" lines up at nearly the same shift, (8, 4).
- The edge of f. 4r's border at the right.

### Closer shots wanted

- "Annūtiacio marie" (line 25): the A, the ū, the ti.
- The foot of the block: the 31st's iij and its letter.
- "Juliane uirg̃is" (line 16): the J and the mark.

## f. 4r: calendar, April 1–14

First words: "Apꝛilis habet dies / xxx."

| File | What it is |
|---|---|
| `f004r.webp` | The whole page, 512 × 769 px, with Gallica's credit line at the foot. The edge of f. 3v shows at the left, with the end of its "marie". |
| `f004r_forms.webp` | The forms worth taking, flattened by the rulings' curve, enlarged four times (closer views ten times). |

### Layout

- A recto, so the gutter is on the left.
- As on ff. 1r, 2r and 3r:
  - a "KL" monogram;
  - two heading lines, then April 1–14 in the three columns;
  - a full border, with two roundels: a bull lying down (Taurus, April's sign) on the
    right, and below a young man in a field holding a flowering branch.
- The folio number "4" at the top right, in a later hand.

### Scale

- The x-height is about 11 px, so a nib width is about 3 px.

### The bend

- `../rulings.py` traces 19 rulings, seeded at x = 250. They fall about 6° across the
  third of the block nearest the gutter (x = 70–158), 2° across the middle third and
  0.8° across the outer third. A few traces near the gutter disagree, confused by the
  numerals and letters, as on ff. 2r and 3r.
- The curves:
  - knee at x = 202: 9.4° at x = 70, 3.8° at 158, 1.0° beyond the knee; 664 of 735
    points kept, rms 0.60 px;
  - parabola: 662 of 735 kept, rms 0.73 px;
  - seeded at x = 300 instead, the curves come out shallower near the gutter (5.0° at
    x = 70) and drop a fifth of the points.
- The page is flattened by the knee of the x = 250 seed.
  - Traced again from either seed, the rulings then lie level within 0.2°, and 97% and
    94% of the points fit. So the seeds' disagreement was the tracer's, not the leaf's.
  - Flattening by the parabola instead leaves a 3° curl at the gutter.
- The writing:
  - before, on the 8th's line the numerals sat 7–9 px above the feast words; after,
    within 1 px;
  - the heading and the feast lines lie level within about 1 px.
- To reproduce:
  `python3 rulings.py ars290/f004r.webp 70 335 140 495 250 --gutter left --out flat.png --shape knee`
  (from `manuscripts/`).

### Reading

Heading: "Apꝛilis habet dies / xxx." (April has 30 days.)

| Day | Golden number | Letter | Feast |
|---|---|---|---|
| 1 | | g | |
| 2 | xj | A (pale) | |
| 3 | | b | |
| 4 | xviij (?) | c | Ambꝛoſij c̣pi. |
| 5 | xvj | d | |
| 6 | v | e | |
| 7 | | f | |
| 8 | xiij | g | Caliſti pape |
| 9 | ij | (none) | Marie egiptiace |
| 10 | | b | |
| 11 | xv (?) | c | |
| 12 | x | d | |
| 13 | | e | |
| 14 | xviij | f | |

- Expansions:
  - Ambꝛoſij c̣pi.: Ambrose, on his usual day. The word after his name is not
    expanded: its first letter shows as a c and may be an e, which the scan cannot
    decide (see f. 5r);
  - Caliſti pape: Pope Callistus. Callistus I is usually kept on 14
    October; the page does not say why a Callistus stands here;
  - Marie egiptiace: Mariae Aegyptiacae, Mary of Egypt, whose day varies between
    calendars.
- The golden numbers do not all agree with the cycle.
  - The 2nd's xj, the 12th's x and the 14th's xviij do.
  - The cycle, as March's numbers, the Easter tables and April's 29-day moon give it,
    wants xix on the 4th, viij on the 5th, xvj on the 6th, v on the 7th, xiij on the
    9th and ij on the 10th.
  - The page has xvj on the 5th, v on the 6th, xiij on the 8th and ij on the 9th:
    each one day early. Its xix is missing.
  - The 4th's numeral (xviij?) and the 11th's (xv?) cannot be read with certainty at
    this size, so nothing is built on them. A closer shot of the column would settle
    them.
  - f. 4v's numbers, all in step with this cycle, confirm the cycle itself.
- The Sunday letter of the 9th, an A, is missing: no trace of it shows. The 2nd's A is
  pale but shows (stroke core 93, against 66–78 for the other letters).

### Forms worth taking

1. **ꝛ after p** (Apꝛilis), and after b again (Ambꝛoſij).
   - So far the r rotunda follows b, B and p, letters whose bowl closes on the right.
   - It has not yet followed an o.
2. **The second capital M** (Marie).
   - Round again: a point, two thin strokes, a heavy right bowl curling in at its foot.
   - A long hairline crosses it from its lower left.
   - Both of the hand's M's so far are round.
3. **A third kind of A** (Apꝛilis).
   - Angular: a heavy stroke falling from the apex to the baseline, and a hairline left
     leg that starts in a flourish.
   - The A of "Ambꝛoſij" is the point-and-stem A of f. 3v's "Annūtiacio".
   - The A's of ff. 1v and 2r are enlarged two-storey a's.
4. **A joined ſt** (Caliſti, as the user reads it).
   - The ſ and the t are joined, and the t's bar runs on into the final i.
   - The pair rises 16 px above the baseline. That is about as high as this page's lone
     ſ (17 px, in "Ambꝛoſij") and lower than the l beside it (20 px).
   - This is the joined ſt our list has open. How the join is made cannot be read at
     3 px to a nib. Our candidates A, A′ and B′ all run the ſ's arm over to the t's stem,
     and this photograph neither confirms nor rules that out.
5. **Long rising hairlines**:
   - from the word after "Ambꝛoſij", ending in a small hook;
   - across the M of "Marie";
   - from the final e of "egiptiace" to the frame;
   - from the head of the 14th's f.
   - Two of them follow no abbreviation, so the hairline is at least sometimes a
     flourish. The f. 2r entry now says so.
6. **C** (Caliſti): round, with a flag at its head.
7. **ſ and j**: ſ inside a word (Ambꝛoſij), ij at its end; xj and xiij in the numerals.

### Left behind

- The border, the roundels and the painted "KL".
- Show-through from f. 4v.
- The edge of f. 3v at the left. It shows the end of f. 3v's "marie", "…arie",
  complete to its e.
- The folio number "4".

### Closer shots wanted

- "Caliſti pape" (line 8): how the ſ joins the t. This one first, for the ſt ligature.
- "Marie egiptiace" (line 9): the M, the second of the hand's M's.
- "Ambꝛoſij c̣pi." (line 4): the first letter of c̣pi, c or e.
- The golden numbers, days 4–12.
- "Apꝛilis" (heading): the A and the ꝛ.

## f. 4v: calendar, April 15–30

First words: no heading. The page opens with the numerals "vij g", and its first feast
is "Valerij epi.".

| File | What it is |
|---|---|
| `f004v.webp` | The whole page, 512 × 769 px, with Gallica's credit line at the foot. The library's large stamp covers the foot of the block. The edge of f. 5r's border shows at the right. |
| `f004v_forms.webp` | The forms worth taking, flattened by the rulings' curve, enlarged four times (closer views ten times). |

### Layout

- A verso, so the gutter is on the right. There is no border: f. 4r's border and "KL"
  show through.
- The same three columns on 16 ruled lines: April 15–30. April needs 32 lines (two
  for the heading, 30 for the days) and its two pages have 32, so nothing is squeezed.
- The library's large stamp, an eagle under a crown inside "BIBLIOTHEQUE DE
  L'ARSENAL", covers the foot of the block and the 30th's line.

### Scale

- The x-height is about 11 px, so a nib width is about 3 px.

### The bend

- `../rulings.py` traces 19 rulings above the stamp (to y = 430). They fall about 1.3°
  across two thirds of the block, then rise steeply into the gutter.
- A knee fits far better than a parabola:
  - knee at x = 368: 1.3° up to it, then turning to −12.8° at x = 455; 680 of 727
    points kept, rms 0.71 px;
  - parabola: 635 of 727 kept, rms 0.88 px;
  - seeded at x = 250 instead, the knee comes at 374, with the same slopes within 1°.
- The page is flattened by the knee.
  - Traced again from either seed, the rulings lie level within 0.2° up to about
    x = 434.
  - In the last 20 px before the gutter the leaf turns more sharply than one knee
    follows.
- The writing:
  - numerals and feast words share their baselines within about 2 px;
  - the end of the 25th's feast still rises 4–8 px from x = 400, while "georgij
    martiris" above it stays level to x = 424.
- To reproduce:
  `python3 rulings.py ars290/f004v.webp 190 455 100 430 400 --gutter right --out flat.png --shape knee`
  (from `manuscripts/`).

### Reading

| Day | Golden number | Letter | Feast |
|---|---|---|---|
| 15 | vij | g | |
| 16 | | A | |
| 17 | xv | b | Valerij epi. |
| 18 | iiij | c | |
| 19 | | d | |
| 20 | xij | e | |
| 21 | j | f | |
| 22 | | g | |
| 23 | ix | A | georgij martiris (pale) |
| 24 | | b | |
| 25 | xvij | c | Marci ẹụụạg[…] (pale) |
| 26 | vj | d | |
| 27 | | e | marcellini pape |
| 28 | xiiij | f | |
| 29 | iij | g | |
| 30 | | (under the stamp) | |

- The golden numbers all agree with April's 29-day moon, from vij on the 15th to iij on
  the 29th. This confirms the cycle used for f. 4r, so its numbers really do stand a
  day early from the 5th to the 9th.
- The 21st's lone numeral is a j: it runs below the line and turns left at its foot.
  The lone i's of ff. 1v, 2v and 3v were too small to call.
- Expansions:
  - Valerij epi.: Valerii episcopi, a bishop Valerius;
  - georgij martiris: Georgii martyris, George, martyr, on his usual day;
  - Marci ẹụụạg[…]: Mark, on his usual day. After "Marci" the page shows what may be
    an e, four minims, an a and a g; the minims could be uu, un, nu or nn, and no mark
    over the a can be seen. The rest of the word runs pale into the gutter's shadow.
    "Marci" and the date make it Mark; the second word is not read;
  - marcellini pape: Marcellini papae, Pope Marcellinus. He is usually kept on 26
    April; here he stands on the 27th.
- The ink: Mark is pale (stroke core 91) and George paler than the rest (78), against
  51–55 for Valerius and Marcellinus.

### Forms worth taking

1. **ꝛ after o** (geoꝛgij), the first r after an o so far.
   - The rule now reads: ꝛ after b, B, p and o; an upright r after a, e and i
     (martiris, marcellini, Marci, Conuerſio, uirginis).
2. **A lone j** for one (the 21st). It settles the numeral rule: every final i is a j,
   even standing alone.
3. **An M of another shape** (Marci).
   - An angular first part and a straight second stem, unlike the round M's of
     ff. 3r and 4r.
   - The user's verdict: not the usual execution, but a possible one. So the hand has
     a second M, used once so far against two round ones.
   - It is pale, and its strokes cannot be read exactly at this size; it heads the
     closer shots.
4. **An angular V** (Valerij): a heavy stroke from the upper left down to the baseline
   and a hairline right arm, like f. 2v's "Vigilia". The V's of ff. 1v and 2r are
   round.
5. **Two hairlines over ij** (Valerij), as over "hilarij" on f. 1r.
6. **Names without capitals**: georgij and marcellini, like mauri, pauli, hilarij and
   blaſij before them.
7. **epi. ends in a point**, with no long hairline, as "blaſij epi" on f. 2r.
8. **martiris** is written in full, where f. 2v abbreviates it (mart̃is).

### Left behind

- The library's stamp.
- f. 4r showing through, mirrored:
  - its heading and its "KL" at the top;
  - "Ambꝛoſij c̣pi." on the 20th's line;
  - "Caliſti pape" on the 24th's.
- The edge of f. 5r's border at the right.

### Closer shots wanted

- "Marci ẹụụạg…" (line 25): the M, and the rest of the word. This one first.
- "georgij martiris" (line 23): the ꝛ after o.
- The 21st's j.

## f. 5r: calendar, May 1–14

First words: "Maius habet dies / xxxj."

| File | What it is |
|---|---|
| `f005r.webp` | The whole page, 512 × 769 px, with Gallica's credit line at the foot. The library's stamp lies over the lower left of the block and the border below it. The edge of f. 4v shows at the left. |
| `f005r_forms.webp` | The forms worth taking, flattened by the rulings' curve, enlarged four times (closer views eight and ten times). It ends with a panel that sets the letter after the bishops' names beside e's of the same hand. |

### Layout

- A recto, so the gutter is on the left.
- As on ff. 1r–4r:
  - a "KL" monogram;
  - two heading lines, then May 1–14 in the three columns;
  - a full border, with two roundels: the Twins embracing (Gemini, May's sign) on the
    right, and below a man in a red tunic and blue hose with a pale horse under a blue
    sky.
- The feast of the 6th runs onto a second line: "latinam" stands flush right on the
  7th's line.
- The library's stamp, a crown inside a ring of lettering, lies over the 13th's and
  14th's numerals and letters and the start of the 13th's feast.
- The folio number "5" at the top right, in a later hand.

### Scale

- The x-height is about 11 px, so a nib width is about 3 px.

### The bend

- `../rulings.py` traces 20 rulings above the stamp (to y = 430), seeded at x = 250.
  They fall 4–8° across the third of the block nearest the gutter (x = 70–158), about
  3.5° across the middle third and 1° across the outer third. A few traces near the
  gutter disagree, confused by the numerals and letters, as on ff. 2r–4r.
- Here the two curves fit about equally:
  - knee at x = 268: 8.1° at x = 70, 4.9° at 158, 0.9° at 335; 629 of 759 points kept,
    rms 0.78 px;
  - parabola: 626 of 759 kept, rms 0.79 px. It turns to −0.9° at x = 335, where the
    rulings still fall about 1°;
  - seeded at x = 300 instead: knee at x = 284, 582 of 748 kept; parabola 581 of 748.
- The page is flattened by the knee of the x = 250 seed.
  - Traced again from either seed, the rulings then lie level within 0.7° (0.7° at
    x = 70, 0.1° at 247). Flattened by the parabola instead, they keep 1.0° at x = 70
    and turn to −0.4° at 335.
  - Re-fitted from the x = 300 seed, a knee still finds 3.6° at x = 70, in the
    numeral column: the leaf may turn there more sharply than one knee follows.
- The writing:
  - the 3rd's feast fell 6 px across the line before (216 to 222) and lies within
    1 px after (220–221); the 6th's ranged over 293–299 before and lies at 292–294
    after, its descenders aside;
  - the numerals sit 2–3 px above the feast words after.
- To reproduce:
  `python3 rulings.py ars290/f005r.webp 70 335 140 430 250 --gutter left --out flat.png --shape knee`
  (from `manuscripts/`).

### Reading

Heading: "Maius habet dies / xxxj." (May has 31 days.)

| Day | Golden number | Letter | Feast |
|---|---|---|---|
| 1 | x̣j | b (pale) | Philippi ⁊ iacobi (pale) |
| 2 | | c (pale) | Thanaſij c̣pi. |
| 3 | xix | d | inuentio ſc̄e cruc-, with the -is sign (pale) |
| 4 | viij | e | |
| 5 | | f | |
| 6 | xvj | g | Johanis ante poꝛtʒ̣ |
| 7 | v | A (pale) | latinam (the 6th's feast, continued) |
| 8 | | b | |
| 9 | xiij | c | |
| 10 | ij | d | |
| 11 | | e | |
| 12 | x | f | |
| 13 | | g (under the stamp) | [.]ẹṛụạṣij c̣pi. |
| 14 | xviij | A (pale, under the stamp's edge) | |

A dot under a letter marks its form as uncertain; nothing is built on it (see "How the
pages are kept").

- Expansions:
  - Philippi ⁊ iacobi: Philip and James, apostles, on their usual day;
  - Thanaſij: Athanasius, bishop of Alexandria, on his usual day. The round T opens the
    word; the A of Athanasius is not written. The word after it is not expanded (see
    below);
  - inuentio ſc̄e crucis: Inventio sanctae crucis, the Finding of the Holy Cross, on
    its usual day. The c of ſc̄e carries a mark; the last c of cruc carries a long hooked
    hairline, read as the -is sign;
  - Johanis ante poꝛtʒ̣ latinam: John before the Latin Gate, on his usual day. The
    words are clear but for two things, both uncertain:
    - a hairline stands over the n and the i. It may be a mark for nn, or the i's
      tittle;
    - portam ends in one glyph, shaped like ʒ, after the t. Whether it is an a with a
      mark, or a sign for -am, cannot be read at this size;
  - the 13th: the stamp's ring crosses every letter of the name but ij, and the first
    letter lies under it. The date alone suggests Servatius (Servais); the strokes do
    not confirm it. Nothing is read from it.
- "c̣pi." (the 2nd, and the 13th under the ring):
  - The user's note: the shorthand "cpi" is a bastardisation of χρι. The user is
    uncertain of the reading, and so am I.
  - What the scan shows: its first letter has a c's head and no closing stroke. The
    same word after Ambrose (f. 4r) looks the same. After Blaise (f. 2r) and Valerius
    (f. 4v) it shows an e's closed eye.
  - At 3 px to a nib, an e's closing stroke is a hairline under a pixel wide. The e's of
    "inuentio" (here), "egiptiace" (f. 4r) and "Valerij" (f. 4v) also show as c's. So
    this scan cannot tell the letter from an e.
  - So the letter stays uncertain, on f. 4r as here. No expansion, form or finding rests
    on it until a closer shot decides it.
- The golden numbers:
  - Each one read stands 29 or 30 days after its April place, so each is a whole moon
    from it:
    - the moons begun on April 4 and 5 run 29 days (xix on the 3rd, viij on the 4th);
    - those begun from April 6 run 30 (xvj on the 6th, v on the 7th, xiij on the 9th,
      ij on the 10th, x on the 12th, xviij on the 14th).
  - The 6th's xvj stands 31 days after f. 4r's xvj on the 5th, too long for a moon. So
    May sides again with the cycle against f. 4r's placings from the 5th to the 9th.
  - The 1st's numeral is pale. Its first stroke looks more like the page's x than its
    v, but at this size it could be either, so it is dotted and left out of the count.
- The ink:
  - Philip and James and the Finding of the Cross are pale (stroke core 83 and 87)
    against 53–62 for the heading, Athanasius and John. (The 13th is not measured: the
    stamp's ink lies across it.)
  - Their hue is the same brown as the rest, so this scan does not show them as faded
    red.
  - The letters: the 7th's A is pale again (113); the 1st's b and 2nd's c are paler
    (79 and 76) than the rest (46–68).

### Forms worth taking

1. **The round M a third time** (Maius), built as f. 4r's "Marie": two thin strokes,
   a point, and a right bowl that curls in at its foot, here ending in a lozenge. Round
   three times so far against one angular (f. 4v).
2. **The -is sign** (cruc-): a long hairline hooked down from the last c, past the
   baseline.
3. **ꝛ after o** again (poꝛt-), as in f. 4v's geoꝛgij.
4. **The t joined to e** (ante), as in "heremite".
5. **⁊** again, and **capitals**: an angular P (Philippi), a round T (Thanaſij), a J
   with points (Johanis). "iacobi" and "inuentio" begin without capitals.
6. **A feast carried to a second line, set flush right** (latinam).

Not taken, because their forms are uncertain: the first letter of c̣pi, the hairline
over Johanis, the end of portam, the 1st's numeral and the 13th's name.

### Left behind

- The border, the roundels and the painted "KL".
- The library's stamp.
- f. 5v showing through, mirrored:
  - numerals and letters at the right of the block;
  - a word on the 4th's line, too faint to read;
  - a word on the 11th's line that looks like "Johannis". f. 5v will show what it is.
- The edge of f. 4v at the left.
- The folio number "5".

### Closer shots wanted

- "Thanaſij c̣pi." (line 2): the first letter of c̣pi, c or e. This one first.
- "Johanis ante poꝛtʒ̣" (line 6): the hairline over n and i, and the end of portam.
- The 1st's numeral: x̣j or vj.
- "Maius" (heading): the M, for the round M's strokes.
- The 13th's feast, under the stamp.
- "inuentio ſc̄e cruc-" (line 3): the mark over the c and the -is sign.
