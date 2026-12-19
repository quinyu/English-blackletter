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
- Measurements (fits) are made only where a nib width spans 25 px or more.
- `../flatten.py` measures and removes the bend of a curled leaf.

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
