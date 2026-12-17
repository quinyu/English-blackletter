# Book of Kells (TCD MS 58), page by page

## Source

- archive.org item `book-of-kells`, marked Public Domain Mark by its uploader.
- The images are Trinity College Dublin's 2024 digitisation of the photographs
  Faksimile Verlag (Lucerne) took in 1990: 682 JPEG2000 pages, 2550 × 3301 px.
- Every image carries the strip "© The Board of Trinity College Dublin".
  **No images are committed**; only measurements and the map.
- To fetch pages:

      calibration/tools/fetch_ia.sh ia800800.us.archive.org /26/items/book-of-kells/the-book-of-kells_jp2.zip the-book-of-kells book-of-kells OUTDIR SCALE LEAF...

## Leaf → folio map (`calibration/kells_map.py`, `data/kells/leaf_map.json`)

- Leaf 0000 is a modern title card set over a page image. It is not part of
  the manuscript.
- Leaves 0003 and 0004 are **byte-identical** files (1,077,440 bytes each):
  fol. 2r twice. This is a fault in the upload.
- The foliation includes a **starred leaf, 36\***, between 36v and 37r. The
  label strips of leaves 0074 and 0075 read "36*R" and "36V*".
- The 680 manuscript images therefore cover 1r–339v plus 36*r/v, which is 340 leaves.
- Without 36\*, every folio from 37r on would be off by two images.
- Checked against:
  - label strips of leaves 0001–0005 and 0068–0084;
  - 16 landmarks from 27v to 292r: the symbols page, the Matthew portrait,
    *Liber generationis*, Christ enthroned, the carpet page, Chi-Rho,
    Beatitudes, Arrest, *Tunc crucifixerant*, *Vespere*, the Mark openings,
    *Quoniam*, the Temptation, the John openings.

## Instruments

The page metrics in `calibration/manuscript_metrics.py` were validated on Textura. Two of
them **do not carry over** to insular majuscule: the nib-angle search only looks between
15° and 65°, and the stem filter assumes narrow upright minims. They are not used here.

### Broad-nib instrument (`calibration/broadnib.py`), validated 2026-12-15

**Method.** Stroke width against stroke direction along the ink skeleton, fitted to
w(h) = sqrt((W·sin(h − a))² + f²). This gives the pen angle a, the nib width W and the
hairline floor f, without assuming anything about the script.

**Bench** (`calibration/majuscule_bench.py`): synthetic round-hand pages written with
known W and a, then degraded like a scan.

| test set | angle error, mean / sd / worst | W error, mean / sd |
|---|---|---|
| 168 pages: a 0–40°, W 9/12/16 px, body 3.5/5 W, ±5° per-stroke jitter, blur 0.8/2 | +0.4° / 1.2° / 4.0° | within ±3% / ≤ 5% |
| 32 pages at W 7.5 px | −0.1° / 1.5° / 3.0° | +3% / 9% |
| 32 pages at W 6 px | +0.2° / 2.2° / 6.5° | +13% / 12% |

At W 6 px, blur inflates the width: +16% at blur 2.

**Domain.** The instrument **fails on Textura**:

| page | measured angle | true angle |
|---|---|---|
| real `n.png` / `m.png` | 25° | 36–45° |
| synthetic Textura | 22–28° | 20–40° |

Textura strokes are short broken segments, and a blob about one nib wide skeletonises
along its longest side instead of its direction of travel.

**Validity gate.** A fit counts only with at least 30 of 36 direction bins filled and an
rms residual of at most 0.09 W.

- All 8 Textura scope pages are rejected (`--scope`), with at most 29 bins.
- 167 of 168 + 63 of 64 round pages pass. They have at least 32 bins, and rms up to
  0.080 W (0.101 W at W 6 px).
- The margins are narrow.

**Limit.** There is no real round-hand page with a known nib, so the round-hand
validation is synthetic only. On a real page the gate and the residual are the only checks.

## Hands (information from the user, given at 9v)

The user's account of the scribes, as given; not yet checked here:

- **Hand A:** 1r–19v, again 276r–279r, and 307r to the end. The 8v–9v model
  (`data/hands/kells_8v_majuscule.json`) is Hand A.
- **Hand B:** 19r–26v and 124r–128r. More abbreviations, more colourful lettering,
  minuscule forms.
- **Hand C:** the rest of the book.
- **Hand D:** proposed by some researchers for 104r alone.
- A and B, as given, overlap at 19r–19v. The pages there should show which hand
  writes which part.
- **Folio 36 is numbered twice:** 36r, 36v, then another 36r, 36v, then 37r. The user
  calls the second pair **36'r and 36'v**; these notes use those names. The leaf map
  already has this leaf (leaves 0074–0075, labelled "36*R" and "36V*" on the scan's
  label strips) and keeps its key `36*` for now.

Plan: test the Hand A model on Hand B's pages, word for word as was done from 8v to
9r and 9v. That will show how far the two hands differ in pen, letter shapes and
variant use.

## Pages

### 1r (leaf 0001)

- **Content:** the end of a list of Hebrew names with their meanings, laid out
  name line / meaning line:
  - Sadoc — iustificatus
  - Sidon — uenatio
  - Thomas — abyssus
  - Zorobabel — ipse magister babilonis
  - Zabulon — habitaculum
  - Zacchaeus — iustificatus siue iustificandus

  These are my readings; "Sidon" and "Zabulon" are the least certain.
- Only S, T and Z survive, so the list ran in alphabetical order by initial
  letter, and the leaves holding the earlier letters are lost.
- Within Z the order is Zor-, Zab-, Zac-: alphabetical by first letter only.
- **Layout:** a single column of 14 lines in a frame of interlace.
  - Line pitch: median 131.5 px, range 123.5–137 (`data/kells/f001r_lines.json`).
  - Plain lines have a body 37–47 px tall, so the pitch is about 3 × body.
- Each name has an enlarged initial with red dotting. The initial of Thomas
  hangs out into the frame on the left.
- Red penwork fills the line ends after Sadoc, Sidon and babilonis.
- The last meaning, "iustificatus siue / iustificandus", is the only one that
  takes two lines.
- **Right half:** two framed panels with winged evangelist symbols; much of the
  paint is lost.
- **Physical state:** a damaged fragment inlaid in a later mount, with a
  stitched edge, a tab at the top and a hole in the central band.
- **Pen:** measured with the broad-nib instrument (`data/kells/f001r_nib.json`).

  | ink measured | angle | nib W | floor | rms | gate |
  |---|---|---|---|---|---|
  | meaning lines | **18°** | **8.5 px** | 2.7 px | 0.068 W | valid, 36 bins |
  | whole column | 19° | 8.2 px | | 0.070 W | valid |
  | name lines only | 21° | | | 0.095 W | **rejected** |

  The name lines are probably thrown off by their painted initials.
- At this nib size the bench gives about ±2° and ±10%. So: pen angle **18° ± 2°**,
  body 37–47 px = 4.4–5.5 W, line pitch about 15.5 W.
- This is the Hebrew-names page. Whether the gospel text uses the same pen angle is
  for the main-text pages to show.


### 1v (leaf 0002)

- **Content:** a canon table with four columns of Roman numerals under one arch, so
  **Canon I** (the passages shared by all four gospels).
  - The lunette holds the four symbols: man, lion, calf, eagle.
  - The top tab holds a haloed half-figure.
  - Small figures stand inside the pillars.
- **First entries:** the second column begins *ii* and the third *uii* (= vii). As far
  as I recall, the Eusebian Canon I begins Mt viii, Mk ii, Lk vii, Jn x. This is unchecked
  until there is a reference table.
- **Numerals:**
  - V is written **u**.
  - Insular *x* has a long tail running down to the left and ending in a curl. On
    consecutive x-numerals these stack into a ladder of diagonals and curls along the
    column's left edge. I nearly reported that ladder as marks; it is letterform.
- **Ink:** red and dark brown.
- **Row count: instrument failed.** The projection count, with red and black ink
  separated, missed rows and classed the faded brown ink as red; the overlay showed it.
  No count is reported. This needs a validated row counter, or the Eusebian table to
  check against.
- **Column 1:** a seated figure in green sits inside the numeral column. The numerals
  level with it are confined to the narrower space to its left, and none overlap the
  paint. Whether the space was reserved or the figure was fitted in afterwards cannot be
  decided at this resolution.
- **Column 2:** a round hole in the parchment. The row beside it shows only *u*, so
  either a numeral was lost or it was written around the hole. Not decidable here.
- **Check of the map:** the hole on 1v sits at the mirror position of the hole on 1r
  (about 0.58 of the leaf width from the outer edge, 0.58 of the height on both sides).
  Same hole, same leaf.
- **Physical state:** the same inlaid, stitched mount as 1r.

#### 1v, Canon I read against a reference list (added after the user pasted the canon structure)

**Reference.** `yekesys/eusebian_canons` (GitHub; CC BY-SA 4.0). It follows the
Nestle-Aland 26 order and was cross-checked with K. P. Edgecomb's public-domain list.
It was used for comparison only and is not copied here. Readings are in
`data/kells/f001v_canon1_readings.json`.

**First rows.** The reference's Canon I row 1 is 8 / 2 / 7 / 10, as recalled.
- The Mark and Luke columns match rows 1–10 entry for entry.
- Matthew matches as far as it can be read.
- John's rows 6–10 match; its rows 1–5 are faded.
- So Kells's Canon I begins in the same order as the reference.

**Finding: rows 11–12 are absent.** After row 10, Matthew, Mark and Luke all go straight
to row 13: Matthew to six *xcuiii*, Mark to six *xcui*, Luke to six *cxui*. The rows they
skip are Mt 87 / Mk 139 / Lk 250 / Jn 141 and 146, that is:
- Mt 10:17–18, Mk 13:9, Lk 21:12–13, Jn 15:21 and 16:2–4;
- the prophecy of being delivered up to councils and brought before governors and
  kings.

The gap is the same in three columns, so it belongs to the list Kells copied, or to a
deliberate omission. It is **not** one column slipping out of step. John is unreadable
at that point. Whether other Latin canon tables also lack this row I do not know; the
reference's sources disagree in a few places themselves.

### 2r (leaf 0003; leaf 0004 is the same file)

- **Content:** Canon I continued, four columns under one arch.
  - The four symbols are again in the lunette, and the pillars have inhabited panels.
  - Pencil foliation "2" sits at the lower left.
  - The gutter edge is stitched into a repair.
- **Start:** the page picks up at reference row 43, so 1v held rows 1–42, less rows
  11–12. Readings: `data/kells/f002r_canon1_readings.json`.
- **Colour checkerboard:** rows run in blocks of five, alternating black and red, and
  adjacent columns are out of phase. Mt rows 48–52 are red where Mk rows 48–52 are black,
  and vice versa. The rows stay level across the columns. The red has faded far more than
  the black, which is why the columns look gappy from a distance.
- **1v question resolved:** rows 30–31 (Mt 24:9 with Mk 13:9, Lk 21:12–13,
  Jn 15:21/16:2–4) are on 1v.
  - Mt reads *ccxliiii* ×2, Mk *cxxxuiiii* ×2, Jn *cxli* / *cxl(ui)*; Lk is faded there.
  - So Kells lists the persecution parallel **once**, against Mt 24:9. What it lacks is
    the reference's second pairing of the same sections with Mt 10:17–18.
- **Finding: the last row is absent.** The reference ends with two rows that share
  Mt 352, Mk 231 and Lk 336 (the women at the tomb) and differ only in John: 209
  (Jn 20:1), then 211 (Jn 20:11–12, Mary sees two angels).
  - Kells writes *ccclii*, *ccxxxi* and *cccxxxui* once each, and John ends at
    *ccuiiii* (209).
  - Every column ends in a painted beast with nothing after it.
  - So the pairing with Jn 20:11–12 is absent, in all four columns at once.
- **Pattern so far:** twice, the reference lists the same three-gospel sections paired
  with two different sections of the fourth gospel, and Kells has only one of the two
  rows. Elsewhere Kells keeps duplicated rows (rows 2–5: Mk *iiii* ×4, Lk *x* ×4), so it
  is not a blanket rule.
- **Possible slip:** around reference rows 58–63, Mark reads *cc* once, then *cciiii,
  ccu, ccu, ccui*. The reference has *cc* twice. Faint neighbouring red rows make this
  uncertain.
- **Reading reliability:** the black numerals read well. The faded red rows mostly do
  not, at this resolution, so the checks rest on the black blocks.

### 2v (leaf 0005)

- **Content:** Canon II (Mt Mk Lk), first part. Readings:
  `data/kells/f002v_canon2_readings.json`.
  - One arch on four pillars; the four symbols in the lunette; above the arch a haloed,
    bearded head holding two beasts.
  - The gutter is on the right, with the stitched repair visible along it.
  - The two beasts above the arch are meant to be lions, and Christ is pulling their
    tongues (iconography per the user).
- **Layout, new on this page:** three gospels, but six numeral columns. Each gospel is
  split into two sub-columns of 25 row positions (1–25, then 26–50), side by side between
  the same pair of pillars.
  - Rows are level across all six sub-columns.
  - The red/black checkerboard of five-row blocks continues. Mt and Mk run in phase with
    each other here, and each gospel's second sub-column is out of phase with its first.
- **Extent:** the page holds reference rows 1–52, less two, so **3r should open at
  reference row 53** (Mt *clxxiiii*, Mk *xci*, Lk *xcuiiii*). This is a prediction to test
  on 3r.
- **Finding: two rows absent, between reference rows 33 and 38.**
  - Mt positions 31–33 read *ciii cxiiii cxui*, which are reference rows 31–33.
  - The Mk black block at positions 36–40 reads *xxxiiii xxxu xxxui xxxuiii xliiii*.
    Those are reference rows 38–42, not 36–40.
  - The bottom blocks agree. Mt reads *clxiiii clxuiii clxuiii clxx clxxii* and Mk reads
    *lxxuiiii lxxxiii lxxxiii lxxxu lxxxuii*, which are rows 48–52 in both.
  - The most economical candidates are rows 34–35. They repeat Mt 116 / Mk 25 (Mt 12:9–13,
    Mk 2:27–3:5, the man with the withered hand) against Lk 165 (13:14–16, the crippled
    woman) and Lk 177 (14:5–6, the ox in the pit). Row 33 has already given the direct
    parallel, Lk 42 (6:6–11).
  - **Not proven:** positions 34–35 are unread in every column.
  - **Resolved on 4v:** the two rows are not dropped. They stand in Kells's Canon V as
    Mt–Lk pairs, Mt 116 with Lk 165 and Mt 116 with Lk 177. See 4v.
  - If confirmed, this is the third case of the same kind: one gospel's section is paired
    with a second, thematic section of another gospel, and Kells has only the direct
    pairing. The others are 1v rows 11–12 and 2r row 74. Duplicated rows that give a
    direct parallel are kept throughout (rows 4–5, 7–8, 13–14, 26–27, 49–50 here).
- **Finding: Luke is nearly empty.** Of fifty positions, only 26–30 are legible
  (*cxluiii ccli lxxx xcuii cxlui*), plus traces of the decorated initial at position 1.
  - On the same rows, the black blocks are crisp in Mt and Mk and show nothing in Lk,
    even under channel and contrast enhancement. Uniform fading would not do that.
  - A few short dark diagonals in Lk's second sub-column could be the tails of x.
  - Whether the column was left unfinished or later lost cannot be told from this image.
  - Matthew's second sub-column is also empty at positions 34–45, including the black
    block that is crisp in Mark beside it. One numeral there looks yellow, near position
    38; it reads *cxx(x)i*.
- **Scribal detail:** Mark's last entry, *lxxxuii*, ran out of width. The scribe wrote
  *lxxxu* and put the last two minims on the line below, rather than compressing the
  numeral.
- **Pen: not measured.** The broad-nib instrument (`calibration/kells/f002v_nib.py`) was
  run on the ten black blocks, singly and pooled. Every case fails the validity gate, so
  there is no measurement; the record is `data/kells/f002v_nib_rejected.json`.
  - Pooled: 36 bins, rms 0.17 W against a gate of 0.09. The fitted floor (3.8 px) is close
    to the fitted W (5.0 px), so the strokes show almost no thick-thin contrast at this
    scale.
  - Single blocks: at most 23 bins.
  - The numerals are about 5 px nib at this resolution, below the 6–7.5 px where the bench
    still holds. Tuning the crops until the gate passes would be fitting to the answer, so
    I stopped.

### 3r (leaf 0006)

- **Content:** Canon II continued. Same layout as 2v: three gospels, each in two
  sub-columns of 25 positions. The first sub-column holds reference rows 53–77, the second
  rows 78–102. Readings: `data/kells/f003r_canon2_readings.json`.
  - Above the arch is again a bust flanked by two beasts, the same motif as 2v.
- **Prediction confirmed:** the page opens at reference row 53 in all three gospels (Mt
  *clxxiiii*, Mk *xci*, Lk *xcuiiii*). So 2v did hold rows 1–52 less two.
- **Finding: the frame was too short for the table.**
  - The small arches at the foot of the arcade took the space of position 25 in Mt and
    Mk. Those rows are written on one line beneath the arcade, outside the frame:
    - Mt row 77 *ccxxuiiii* and Mk row 77 *cxxx(u)* in red;
    - Mt row 102 *cccxuii* and Mk row 102 *cxcuiii*, faint.
  - Red for row 77 and faint black for row 102 are exactly the colours each sub-column's
    last block should have. That is what ties the stray line to its columns.
  - In Luke's first sub-column the last numeral, *cxxxuii*, was squeezed in against the
    base arch instead. A group of minims with a long linking stroke sits in the gap above
    it, most likely the numeral's end carried upward.
  - Together with 2v's *lxxxu* / *ii* wrap, the scribe twice adapted numerals to a space
    that was already fixed. The arcade was drawn before the numerals were written, and its
    height allowed 24 rows, not 25.
- **Ink survival reversed:** on 3r the red is strong and the black blocks are ghosts. On
  2v the black was crisp and the red had faded. The two pages face each other at one
  opening.
- **The yellow dots explained:** in faded rows a small yellow dot often survives at the
  left edge. It is the yellow fill of the numeral's initial *c*, which outlasts the ink
  outline; the gold blobs on 2v are the same.
- **Open, resolved on 3v:** rows 103–111 are not on 3r. A low-resolution look suggested
  3v starts at row 106; the full-resolution reading shows it starts at row 103.

### 3v (leaf 0007)

- **Content:** the end of Canon II, a rubric, then Canon III (Mt Lk Jn), in three columns
  under a triple arch. Readings: `data/kells/f003v_canon2end_canon3_readings.json`.
  - The symbols stand in the arches: man, eagle, lion.
  - "Mattheus" is written in red at the top left beside the cross. Small headings sit at
    the head of each column; the third reads *lucas*.
- **Canon II ends at reference row 107.**
  - The top block is five red rows in each column, exactly rows 103–107: Mt *CCCxxii …
    cccxlii*, Mk *CCii … ccxxii*, Lk *CCCuiiii … cccxxiii*.
  - Then come red points and a yellow line-filler flourish in each column.
- **Finding: rows 108–111 are absent.** These are the veil torn, the centurion, the angel
  at the tomb, and the women leaving (Mt 27:51, 27:54, 28:5–7, 28:8, with Mk and Lk).
  - Channel enhancement shows no trace of them. The space they would take is filled by
    the end points and flourishes, so the table looks deliberately ended here, not lost.
  - These are direct parallels, so this is not the pattern of 1v/2r/2v, where only a
    thematic second pairing went missing. It is a truncation.
  - Whether it is Kells's own or its exemplar's, I can't tell without another early
    Latin table. The reference is a modern reconstruction (NA26 order).
- **Rubric, read across the page:** the text runs line by line across all three columns,
  over the pillars, not down each column:
  - *Explicit | canon | ii*
  - *in quo iii | incipit | cano(n)*
  - *iii in | quo | tres*
  - *matth(eus)* (faint) *| lucas | Iohannes*

  That is: *Explicit canon II in quo III; incipit canon III in quo tres: Mattheus, Lucas,
  Iohannes.* It is the first prose since 1r. The red is the same red as the numerals;
  the names are black, and Matthew's has faded to a ghost like the black blocks on 3r.
- **Canon III:** 22 rows, as in the reference. The first ten rows and the last row agree
  in every legible column.
  - Mt: *i i i uii uii*, … *cxi cxi cxi cxii cxii* …
  - Lk: *xiiii* ×3 *ui ui*, … *cxuiiii* ×11, *xcii*.
  - Jn: … *cxui xxxuii cxuiii cxxxuiiii cu* … *xluii*.
- **Finding: the frame is too short again, worse this time.** From about row 16, the Lk
  and Jn numerals run down beside and past the column bases into the lower margin, under
  the base roundels.
  - This is the third case, after 2v's wrapped numeral and 3r's overflow line under the
    arcade.
  - The arcade was evidently drawn to a fixed design, and the scribe made the numbers fit
    afterwards.
- **Scribal detail:** in Luke's red block the five *cxuiiii* are written *cxu iiii*, with
  the *iiii* set off as an aligned sub-column. It is tabular layout inside the numeral.
- **Uncertain:** in John's rows 11–21, where Mt and Lk only repeat (*cxi* ×3, *cxii* ×8 /
  *cxuiiii* ×11), the John numbers appear to be the reference's set in a different order.
  Readings there are weak, so this is not established.

### 4r (leaf 0008)

- **Content:** Canon IV (Mt Mk Jn), 25 rows in three columns, under a triple arch. Readings:
  `data/kells/f004r_canon4_readings.json`.
  - The gospel names *MATTHEUS MARCUS IOHANNES* are written in red display capitals in
    the arch, not over the columns.
  - The symbols (man with book, lion, eagle) stand in the small arches.
  - A bearded, haloed bust sits above the frame.
- **No row shown absent.** Every reference row has a place in the table.
  - Matthew's rows 11–12 are empty, but they fall in a black block. The black ink on this
    page is ghostly elsewhere (Mk rows 6–10, Jn rows 2–5 and 16–20), so I take them as
    faded, not omitted.
  - Mark's last numeral, *cc xi*, stands one line low, beside the column base.
- **Finding: the colour rhythm breaks.** The blocks are rows 1–5, 6–10, 11–12, 13–15,
  16–20 and 21–25. The 11–15 block is split 2 + 3, in all three columns at once, and the
  colours still alternate and stay out of phase between neighbouring columns. Up to now
  every block has been five rows. I see no reason in the content for the split.
- **Tabular numerals are now the rule in Matthew.** The hundreds (*cc*, *ccc*) form a left
  sub-column, and the rest of the numeral is aligned to the right: *cc iiii*, *cc xui*,
  *ccc xxuiiii*. Luke's *cxu iiii* on 3v was the first case.
- **Second sign of reordering.** In rows 9–12, Mt (*ccxui* ×4) and Mk (*cxxu* ×4) only
  repeat. There John's row 9 reads *cl* (150), which is the reference's row 12. As on 3v,
  inside a block where two gospels only repeat, the third gospel's sections seem to stand
  in a different order from the reference. Both readings are partial; together they make
  this worth checking on every page that follows.
- **Later annotation:** two lines in a later cursive hand, in brown ink, beside Matthew's
  rows 2–3. Not read. It begins with something like *gauri* / *f…*, with a long
  descender.
- **Line fillers:** yellow flourishes trail after numerals in mid-column: Mt and Mk rows
  4–5, Mk row 14, Jn rows 3 and 14–15. On 3v the same kind closed Canon II; here they mark
  no ending.
- **Rubric below the arcade:** two or three red lines under the column bases, partly
  hidden behind the base roundels. I can make out *Expl(icit)*, *canon*, *in quo iii*,
  *quo*. That is consistent with an explicit for Canon IV and an incipit for Canon V, but
  it is not fully read.

### 4v (leaf 0009)

- **Content:** Canon V (Mt Lk) in four columns, Mt | Lk | Mt | Lk. The headings *MATTHE(US)
  LUCAS MATTHE(US) LUCAS* are in red above the frame.
  - The arcade has two arches with a bird head at each pillar top.
  - Readings: `data/kells/f004v_canon5_readings.json`.
- **Finding: Canon V has 84 rows, two more than the reference's 82.** The two extra rows
  come right after reference row 42 (Mt *cx* / Lk *cxuiii*):
  - Mt *cx(u)i* with Lk *clxu*: Mt 116 with Lk 165 (Mt 12:9–13 against Lk 13:14–16);
  - Mt *cx(u)i* with Lk *clxxuii*: Mt 116 with Lk 177 (against Lk 14:5–6).

  These are exactly the two rows missing from Canon II on 2v. The reference has them as
  three-gospel rows with Mk 25 (reference rows 34–35).
  - So they were not lost; they were classified differently. Kells, or its exemplar,
    pairs Mark 2:27–3:5 only with its direct parallel Lk 6:6–11 (Canon II row 33). It
    counts the two later Lucan sabbath healings as Matthew–Luke parallels only, so they
    go to Canon V.
  - The shift is exact in both columns. Every row from reference 43 onward stands two
    positions lower, and Mt and Lk stay level. The black block at the foot of the first
    pair confirms it: Mt reads *cxxu cxxuii cxx uiii cxx uiiii cxxxii*, Lk reads *lx ii,
    cxx uiii, cxxx ii, cxxx, lxxx i*. Those are reference rows 44–48 in both.
  - The second pair holds reference rows 49–82 complete, ending with Mt *cclxx(ii)* / Lk
    *ccxxxi*.
  - The *u* in Mt *cx(u)i* is not certain at this resolution, but Lk *clxu* and
    *clxxuii* read clearly.
- **Method lesson:** rows "absent" from one canon need checking against the other canons
  before they count as omissions.
  - The 1v gap (Mt 10:17–18 paired with Mk 13:9 / Lk 21:12–13 / Jn 15:21, 16:2–4) is
    still open.
  - So are the 2r and 3v gaps: Jn 20:11–12 with the women at the tomb, and Canon II rows
    108–111.
  - Each should be looked for in the canons that follow.
- **Colour by position, not by content.** The five-row blocks run on through the insert
  unbroken, so the two extra rows took the colour of their positions.
- **The frame is too short again:** the first pair's rows 46–50 run down past the column
  bases into the margin.
- **Rubric:** *Explicit / canon u in / quo duo / incipit* in column 3 and *Canon / ui / in
  quo / ii* in column 4, followed by rows of red points as filler. That is: "Here ends
  Canon V, in which two; here begins Canon VI, in which two."
- **Later inscription:** inside the lunette are several lines in an early-modern English
  secretary hand, in brown ink. The first line reads *This work doth passe all men[s]
  co[n]ning*; the rest is not read.

### 5r (leaf 0010)

- **Content:** Canon VI (Mt Mk) fills columns 1–2. Canon VII (Mt Jn) and Canon VIII
  (Mk Lk) share columns 3–4, with three rubrics between them. Readings:
  `data/kells/f005r_canons6-8_readings.json`.
  - The arch holds beasts and two bird heads. The man and the eagle stand at the upper
    corners.
- **Finding: the 1v gap is partly accounted for.** Canon VI has 48 rows against the
  reference's 47. Kells row 7 is Mt *lxxxuii* / Mk *cxxxuiiii*: Mt 87 with Mk 139
  (Mt 10:17–18 with Mk 13:9). The reference has no such row in Canon VI.
  - This is the Mt–Mk part of the Canon I rows missing on 1v (reference rows 11–12:
    Mt 87 / Mk 139 / Lk 250 / Jn 141, 146).
  - The reference links Mt 10:17–18 with all three other gospels. Kells links it with
    Mark only. Lk 21:12–13 and the John sections stay in Canon I, against Mt 24:9.
  - Mt 87 is in neither Kells's Canon V (Mt–Lk, 4v) nor Canon VII (Mt–Jn, here). So the
    Mt–Lk and Mt–Jn links are absent, not moved.
  - This is the same kind of thing as on 2v/4v: Kells classes a pairing differently from
    the modern reconstruction. Two of the four "gaps" are now explained this way.
- **Canon VII** (7 rows) and **Canon VIII** (13 rows) match the reference row for row.
  This includes VIII's odd order, Mk 28 before Mk 17.
- **New overflow device:** at the foot of Canon VI the scribe ran out of room and wrote
  two rows on one line, with points between them: Mt *cccxli :. cccxluii :.* and Mk
  *ccxxi :. ccxxui :.*. The last row went on the line below. Columns 3–4, which had room
  to spare, end in dotted rules and flourishes instead. That makes four ways so far of
  fitting numerals into a fixed frame:
  - wrapping minims to the next line (2v);
  - a line under the arcade (3r);
  - running into the margin (3v, 4v);
  - doubling up on one line (here).
- **Rubrics** run across the columns, line by line. Here one word is split across a
  pillar: *Expli- | -cit canon / ui in quo | ii · Incipit / canon | uii in / quo | duo ·*.
- **Still open:** 2r's row 74 (the women at the tomb with Jn 20:11–12) and 3v's Canon II
  rows 108–111. Canon IX (Lk–Jn) on 5v is the next place to look for the first.

### 5v (leaf 0011)

- **Content:** Canon IX (Lk Jn) and the start of Canon X: Matthew's and Mark's own
  sections. The headings *LUCAS IOHANNIS MATTHE(US)* are above the frame. Readings:
  `data/kells/f005v_canons9-10_readings.json`.
- **New frame: a grid, not an arcade.** Five columns by seven rows of boxes, each box
  holding exactly five numerals. The five-row colour block of 1v–4v has become the unit
  of the frame itself. All the numerals are red.
- **Finding: a block reordered, clearly read.** Canon IX rows 8–16 hold the same nine
  Lk–Jn pairs as the reference, in another order.
  - Reference: Lk 303 ×3, 307 ×3, 312 ×3, against Jn 182, 186, 190 repeating.
  - Kells: Jn *cxc* ×3, *clxxxui* ×3, *clxxx ii* ×3 (190, 186, 182), against Lk *ccciii,
    cccuii, cccxii* repeating.
  - So the block is transposed, and John's order is reversed. This confirms the weak
    signs on 3v and 4r: inside a block of repeated pairings, Kells orders by the other
    gospel.
  - Canon IX otherwise has 21 rows, matching the reference.
- **2r gap settled:** the pairing of Lk 336 with Jn 211 is not in Kells's Canon IX
  either, so it is absent, not moved.
- **Canon X out of reading order:**
  - Matthew's 62 sections start in the boxes left over under Canon IX (grid rows 6–7,
    columns 1–2), with *xiii xxiiii* doubled on one line. They then continue from the
    top of column 3 (16–50) into column 4 (51–62).
  - A black *Explicit canon x in quo matthe(i) proprie* is written beside Mt 11–15, in
    the middle of the sequence.
  - Mark's 19 sections follow in column 4 after a red incipit. Matthew and Mark are
    complete.
  - Luke's and John's own sections (72 and 96) are not on this page.
- **Column 5 holds only rubrics,** in black and a less formal hand, one per box:
  - repeated incipits for Mark and Luke;
  - *PROPRI(E)* in tall capitals;
  - a flourish.

  They look like headings set out for numerals that never went in, or later imitations.
  Not decided.
- **Later text:** two lines in Irish, in a later insular minuscule, stand below the frame,
  with the left edge trimmed by the binder. Not read. I recall that Kells has Irish land
  charters copied onto blank leaves near here. That is from memory and needs checking
  against a catalogue; I have not established it from the page.

### 6r (leaf 0012)

- **Content:** Canon X continued: Luke's and John's own sections.
  - The grid has four columns: three rows of five-numeral boxes, then one box of 25.
  - The headings *LUCAS* and *IOHANNIS* are above the frame, and *LUCAS* is repeated in
    the band over column 2's third box.
  - Readings: `data/kells/f006r_canon10_lk_jn_readings.json`.
- **Reading order is column by column** (1, 2, then 3, 4, then the margin), since each
  column is one gospel's list.
  - So John's incipit stands at the foot of column 2, after Luke, although John's
    numbers start at the top of column 3.
- **Luke:** all 72 sections, in the reference's order.
- **Finding: John has 97 entries for the reference's 96.** The extra is *xxx* (Jn 30),
  which also stands in Canon III (reference row 11, and in Kells on 3v).
  - The extra made the third box hold six numbers. The sixth, *xxxuiiii*, is written on
    the frame band below the box. The boxes were drawn to hold five before the numerals
    were entered, which is the same order of work the arcades showed.
- **Finding: John overruns the grid into the margin.** The last 16 numbers stand outside
  the frame on the right, in groups of five level with the grid rows and still
  alternating black and red: *cxcu … ccuii*, *ccx … ccxuiii*, *ccxx … ccxxx*, *ccxxxii*.
  A red *Expl(icit) … canon* with a long stroke follows them.
  - With the arcade pages, that makes the margin the scribe's standing reserve, used in
    the same five-row rhythm as the table itself.
- **Other hands:**
  - At least six lines of Irish below the frame, opening with a cross. This fits the
    charter material noted on 5v, but it is not read.
  - A short later Latin note in black at the right margin, not read.
- **Physical:** a sewn tear runs across the lower part, through John's third column and
  the Irish text.
- **Canon tables done.** With 6r, all ten canons have been read against the reference.
  - Two rows are explained by different classification: 2v→4v, and 1v→5r in part.
  - Two pairings are truly absent: 2r row 74, and 3v's Canon II rows 108–111.
  - Several repeated blocks are reordered (3v, 4r, 5v), and John 30 is doubled.

### 6v (leaf 0013)

- **Content:** the originally blank back of the last canon leaf, filled with Irish-language
  records: the "Kells charters", or notitiae. No frame and no decoration. Record:
  `data/kells/f006v_charters.json`.
- **Layout:**
  - An upper block of about 22 long lines in one hand (A).
  - A lower block of about 11 lines, smaller and denser (B, possibly a second hand).
  - Both run to the right edge and into the gutter repair, and a sewn tear crosses the
    lower block.
- **What I can read, all uncertain:**
  - *comarba Coluim Cille*: the coarb (abbot) of Colum Cille.
  - *Domnall m(a)c Rob(artaig)?*
  - *Mael Sechnaill m(a)c C…*
  - *disert Choluim Chille*: the dísert (hermitage) of Colum Cille.
  - *Ri Mide .i. Mael Sechnaill*: king of Mide.
  - *Mide archena*, *Donnchad m(a)c*, *hui Chellachain*, *Gaileng…*
  - *Mallacht* and *Bennacht*, with enlarged initials. These are the curse and blessing
    clauses that close a grant: a curse on whoever breaks it, a blessing on whoever keeps
    it.
  - Hand B: single words only.
- **Not transcribed or translated.** My reading of Middle Irish in this script is not good
  enough to go further honestly.
  - Editions exist but were not consulted: G. Mac Niocaill, *Notitiae as Leabhar
    Cheanannais, 1033–1161* (1961); his chapter in the 1990 Fox facsimile commentary
    (pp. 153–165); and J. O'Donovan's English translation (1846).
  - CELT holds a text (G102003), but celt.ucc.ie is not reachable from this environment.
- **Finding: the first valid pen measurement since 1r.** The broad-nib instrument passes
  its gate on all three regions tried:

  | Region | Angle | W | rms |
  |---|---|---|---|
  | A, lines 1–8 | 44.0° | 6.6 px | 0.060 W |
  | A, lines 15–20 | 49.5° | 6.3 px | 0.067 W |
  | B | 46.0° | 7.0 px | 0.076 W |

  - W sits at the low edge of the bench, where the angle error reaches ±2–6°, so read
    this as **about 46° ± 4°**.
  - The main text hand of 1r measured **18°**. The charter scribes hold the nib far
    steeper, as a minuscule beside a majuscule usually is.
  - Their nib is roughly 0.75–0.8 of the 1r nib, before correcting for the small-W bias.
  - The angle does not separate hands A and B. They differ in size and density, which
    this instrument does not measure.

#### 6v identified (after the user pasted O'Donovan 1846, charters I–III)

- **Edition:** J. O'Donovan, "The Irish charters in the Book of Kells", *Miscellany of
  the Irish Archaeological Society* I (1846), item X. The user pasted charters I–III; the
  rest are kept for later.
- **6r foot (Charter I):** *Muinter Cenannsa …*. The family of Kells grant Baile Ui
  Uidhrin and Baile Ui Chomhgain, with their mills, for the support of pilgrims.
  - The sentence *Disiurt Cenannsa do deoradaib craibdechaib do gres …* follows in the
    same hand.
  - The black Latin note in 6r's right margin is O'Donovan's title *Carta de balli Uidrin
    cum molendino …*. He puts it in a hand probably of the 16th century. I had it down as
    "unread"; it reads as his title.
- **6v upper block, hand A (Charter II):** the grant of Disert Choluim Chille in Kells,
  with its kitchen garden, to God and pious pilgrims.
  - The grantors are the king of Tara, Maelsechnaill mac Conchobair ua Maelsechnaill; the
    comarba Domnall mac Robartaig with the clergy of Kells; and the vice-erenagh Cormac
    mac Rechtogain.
  - Sureties: the king of Mide; Donnchad mac Airt ua Ruairc, king of Connacht and Galeng;
    and the Garbanach ua Corran. It was made in the presence of the king of Cashel,
    Donnchad mac Carthaig ua Cellachain.
  - Then come the blessing and curse clauses, and finally ***Oraid do mac Maras Trógh ro
    scrib …***, "a prayer for Mac Maras Trógh, who wrote the freedom and confirmation".
    **The scribe of block A names himself.**
- **6v lower block, hand B:** the start of Charter III, *Ferann do ruacell sacart
  Cenannsa cona braithrib .i. Ua Breslen …*.
  - It records land bought by the priest of Kells and his kinsmen, the Ua Breslen, for
    eighteen ounces, with a long list of sureties. It runs on past this page.
- **Check of my earlier reading against the edition:**
  - Every fragment I read before the paste falls in Charter II, at the matching place
    and line.
  - One misreading: *Conchobair*, which I had as *C(obthaig)*.
  - The words I took for *Ocus Domnall mc magi…* are *Oraid do mac Maras Trógh*.
  - The mark I wrote as *.r.* is the insular abbreviation for *id est*.
  - The line breaks I saw are the manuscript's. The edition runs the text on, so the
    manuscript's lines are a usable reference grid for the later charters.
- **Pen by hand:**
  - Charter II (Mac Maras Trógh): 44° and 49.5°, both valid.
  - Charter III: 46°, valid.
  - Charter I (6r foot), lines 1–3: 30.5°. This passes the gate, but only just (rms
    0.084 W, 2338 samples). Lines 4–6 fail; the sewn tear runs through them.
  - So the hand that O'Donovan separates from Charter II's reads about 15° flatter.
    That is one region close to the gate: suggestive, not established.

### 7r (leaf 0014)

- **Content:** Irish charters continued, in three blocks and three hands, with no frame.
  Record: `data/kells/f007r_charters.json`.
  - **Top block** (about 13 lines, small and dense): the continuation of O'Donovan's
    Charter III, the Ua Breslen purchase.
    - Line 1 opens *Dubthaig do claind Chongalaig inna ndilsi forru fen*.
    - Line 3 has *erchinnech Grellege … bachall Reodaide … erchinnech Cille Scire*.
    - Line 5 has *comarba Coluim Cille … Oengus ua Domnallan tanaise*.
    - It runs past the part of the edition pasted so far.
  - **Middle block** (about 16 lines, a larger hand with an enlarged *F*): a new text
    headed *Do saire Cille Delga inso*, "of the freedom of Cell Delga". It opens
    *Fechtas tanic Conchobor ua Mael Sechlainn …*, with an addition written between lines
    1 and 2.
  - **Bottom block** (about 8 faint lines): another text with an enlarged initial and
    *ro cennaig*, "bought". Not read.
- **Pen:**
  - **Middle block:** 37.0° and 35.5°, both valid. W is 6.0 and 5.7 px, at or below the
    bench's lower edge, so ±3–6°.
  - **Top block:** 55–56.5° in all three regions tried. It passes the gate only on the
    region that leaves out the green-stained right side. I picked that region after the
    first try failed. The stain is a visible reason independent of the result, and the
    angle did not move with the box, but this is a second-try result and is recorded as
    such.
  - **Bottom block:** fails the gate (faint ink).
- **Finding: the pen changes at the page turn inside Charter III.** Its opening on 6v read
  46° with W 7.0 px; its continuation here reads 55° with W 7.8 px.
  - Either a second writer carried on the same charter, or one writer's setup changed.
    The instrument can't tell which.
  - The Cell Delga hand, at about 36°, is a third setup again.
- **Waiting on:** the next part of O'Donovan. Resolved below.

#### 7r identified (after the user pasted O'Donovan 1846, charters III end–VI)

- **Top block:** the end of Charter III. The edition's last words, *ria luag ⁊ ni dlegar
  iar na luag*, are not in the last line; a hooked mark at the right edge below it may
  lead to a run-over. Not read.
- **Middle block:** the whole of Charter IV, Cell Delga: heading plus 18 lines (my
  earlier count of about 16 was low).
- **Bottom block:** the whole of Charter V, the house bought by Congal ua Breslen, 7 lines.
- **Charter VI** (Ard Breccain) is not on 7r.
- **Novel against the edition:**
  - In Charter IV, names that O'Donovan prints in the running text are interlinear in the
    manuscript, in a smaller hand: Mael Muire ua Uchtain over line 3 (the one he puts in
    parentheses), the names of the four kings over line 12, and Queen Mor's clause over
    line 13. The line names the offices; the office-holders were added above it. Same
    scribe or later: not determined.
  - The repetition O'Donovan brackets as unnecessary (*gid guaracht do cach rig is
    guaractucha do rig*) is written twice in the manuscript, line 17. The dittography is
    the scribe's.
  - Charter V: the edition's runs of dots fall where the ink is faintest. The editor's gaps
    and the gate failure look like the same damage (view resolution only).
- **Pen by charter:** III end 55–56.5° (second-try region), IV about 36°, V not
  measurable.

### 7v (leaf 0015)

- **Content:** full-page miniature of the Virgin and Child enthroned, with four angels. No
  script, so the pen instrument has nothing to measure. The only writing is the modern
  folio number at the foot. Record: `data/kells/f007v_miniature.json`.
- **Observed:**
  - Stepped corner pieces stand outside the frame at all four corners.
  - A small panel of six male heads in profile, two rows of three, is set into the right
    side of the frame. The heads face right, out of the page, toward 8r.
  - Three of the angels hold staffs with flowered heads. The throne's top left ends in a
    beast head.
  - At view resolution the Child's two feet look the same way round. Not checked at full
    resolution.
- **7r foot checked:** below Charter V there is only one mark like a tironian *et*. Nothing
  else is written.
- **Edition:** the user pasted the end of O'Donovan's Charter VI (Ard Breccain), Charter VII
  (Gillachrist Mac Manchain's purchase) and his Observations. Neither charter is on 6r–7v;
  they are held for when their pages come. His Observations say the charters are printed
  without stops or capitals and with contractions extended. The edition does not show
  interlinear placement either, so the interlinear names in Charter IV on 7r could only be
  seen on the page itself.

### 8r (leaf 0016)

- **Content:** the display opening of Matthew's *Breves causae*, the chapter summaries. Six
  lines of painted capitals in a frame, with a large insular *N*. Record:
  `data/kells/f008r_breves_causae_display.json`.
  - Text: *Nativitas Christi in Bethlem Iudeae, magi munera offerunt et infantes
    interficiuntur, regressio*.
  - I took the text from the later hand at the foot and checked it against the display
    words I can see. I didn't read the display letter by letter. Line 3 has a small added
    letter at the top right, not read.
- **Foot hand:** a later cursive in brown ink writes the same text out in two lines. It
  stops at *interficiuntur* and leaves out *regressio*.
- **Pen:** the foot hand fails the gate on both regions tried. The floor is as wide as W,
  so there is no thick-thin contrast to fit. That fits a fine or pointed pen, but the
  instrument doesn't show it. The display capitals are painted, not written with a nib, so
  I didn't measure them.
- **Observed:**
  - A seated man holding a small two-panelled book sits in the crook of the initial.
  - A head with knotwork comes out of the top of the frame, and a small standing figure
    sits at the end of line 5.
  - The six heads on 7v face this page.
  - A stack of painted marks stands in the left margin: a hooked shape, a cross of four
    squares, and a thin staff ending in a black block. Not explained.

### 8v (leaf 0017): the main text hand, measured, sampled and modelled

The user asked from this page on to sample the letters, work out how they were written,
note variant forms and reproduce them in code. This lifts the measure-only rule for the
Kells text hand. Records: `data/kells/f008v_nib.json`, `data/kells/f008v_variants.json`,
`data/hands/kells_8v_majuscule.json`.

- **Content:** Matthew's *Breves causae* continued, 19 lines, from *Ihu ex egipto in
  nazareth* to *Intrate per angustam portam et cauete*. Coloured initials open each
  chapter, and line ends are filled with ornament.
- **Pen (instrument):** 17 of the 19 lines are valid. Angles run 11.5–20.5° (mean 15.2°,
  sd 2.2°); pooled 16.0°, W 9.12 px, rms 0.065.
  - W is inside the bench's ±1.2° domain, so part of the 2.2° spread between lines is
    probably real. Lines 11–15 run lowest (11.5–13.5°).
  - The main hand of 1r measured 18°, W 8.5 px: consistent with one hand.
- **Proportions:** body (half-max ink band) 41 px = **4.5 nib widths**; line pitch 134.5 px
  = 3.3 bodies. Ascenders: see the correction after 9v. The figure
  of 3.6 nib widths first given here came from my starting skeletons, not from the page.
  Measured, they rise about 2. Descenders drop about 2.6–3 below the baseline (from the
  fitted skeletons).
- **Variant forms** (counts in `f008v_variants.json`):
  - **d has two forms.** Before *a*, *e*, *o* the round-backed uncial *d* is used 5 of 5
    times. Elsewhere the upright *d* is used 9 of 14 times; four of the five exceptions
    sit at a line start or end. (My interim message to the user overstated this as a
    rule for i, u, r and word end; the counts above are the finding.)
  - **Long s before t,** 4 of 5 (*est*, *potest*, *angustam*, *sinistra*; *fistuca* has
    round S). Every other s is round S. (An earlier version said the long s of
    *sinistra* runs below the baseline. It does not: the descender is a subfixed i; see
    the 10r section.)
  - **n and r are always majuscule** N and R in the 30 words read; no minuscule form seen.
  - Word-final *a* and *e* can be drawn out into a long baseline hairline to fill the line.
    *Et* is a G-shaped ligature. Nomina sacra carry a stroke above.
  - Line 8 begins *cipulos* (from *dis-* on line 7): the joined *ci* reads like an *a*.
- **How it was modelled** (`calibration/kells/fit_8v.py`):
  - Cutting the page into letters with vertical cuts **failed**: letters overlap and join
    at the feet. The cut tool was dropped. Instead each word (boxes from ink gaps of at
    least 10 px in the body band) is modelled as a row of letter skeletons, one per letter
    form, written with the measured nib (16°, 9.12 px), and scored by IoU with the
    word's ink.
  - Starting skeletons are drawn by eye (`insular_init.py`). The fit moves points only:
    the number and order of strokes is my claim about the ductus.
  - **Train:** 17 words from lines 1–9. **Test:** 12 words from lines 10–19, shapes frozen.
- **Results:**

  | IoU, mean | starting skeletons | fitted skeletons |
  |---|---|---|
  | train, placements fitted | 0.502 | 0.640 |
  | test, placements fitted | 0.558 | 0.644 |
  | test, composed (measured spacing only, nothing per letter) | 0.394 | 0.511 |

  - The gain carries over to the held-out lines, and the composed check (the one that
    matters for writing new words) gains 0.12.
  - **Nib-angle check, weak:** composed test IoU at 6/11/16/21/26° is
    0.506/0.508/0.511/0.508/0.502. The measured 16° is best, but the curve is nearly flat,
    so this check barely constrains the angle. The angle rests on the instrument.
  - Remaining error is mostly a one-pixel fringe along thin strokes, decoration inside
    some boxes, and the *st* ligature, where the long s's top runs into the t.
- **Weakly determined letters:** few training instances for b, g, h, x (2 each), q, z,
  long s (1 each). **f has none in lines 1–9 and is the unfitted starting guess.** The
  rendered g and h look wrong. *Et*, the nomina-sacra strokes and the line-end
  extensions are not modelled.
- **In the engine:** `scriptorium.glyphs.insular` (variant rules in `keys_for`), hand
  `latin_insular_majuscule`, specimen `examples/kells_8v.py` → `kells_8v.svg/png` (engine
  output only, no manuscript pixels), tests `tests/test_kells_8v.py`.

### 9r (leaf 0018): the same hand, the variant rules revised, the glyph fit extended

Records: `data/kells/f009r_nib.json`, `data/kells/f009r_variants.json`; the hand file
`data/hands/kells_8v_majuscule.json` is now fitted on 8v and 9r together
(`calibration/kells/fit_kells.py`); word boxes from `calibration/kells/word_boxes.py`,
which reproduces the 8v boxes exactly.

- **Content:** *Breves causae* continued, 19 lines, from *a falsis profetis … in regnum
  caelorum* to *Ubi caecis oculos aperuit et surdum*. Two holes in the parchment are
  written around. The strip in the left margin of the scan is the edge of 8v: it reads
  *pi*, *ihs*, *&*, the line ends of 8v lines 2–4.
- **Pen:** 19 of 19 lines valid, 12.0–20.0° (mean 16.0°, sd 2.1°); pooled 16.5°, W 9.24
  px. 8v pooled 16.0°, W 9.12 px. Same pen setting.
- **The 8v variant pattern does not hold here:**
  - d before a, e, o: uncial 4 of 7 (8v: 5 of 5). *escendens* and *de (teloneo)* have the
    upright d before e, *(qui)dam* before a.
  - d elsewhere: upright 4 of 11 (8v: 9 of 14). *dixit* has the uncial d all three times.
    *ad dis-* is written with two uncial d on both pages.
  - Long s before t: 0 of 2 (*magister*, *est*); 8v: 4 of 5.
  - Pooled over both pages: uncial d before a/e/o 9 of 12, upright elsewhere 13 of 25,
    long s before t 4 of 7. These are tendencies with free variation, not rules. The
    engine (`insular.keys_for`) now picks by these frequencies: `majority` (default) or
    `sample` (seeded draws), replacing the 8v-only rules.
  - n and r: always N and R, as on 8v. *iussit* is spelled *iusit*.
- **Transfer check:** the 8v-only glyphs, unchanged, on 9r's lines 11–19: placed IoU
  0.650, composed 0.493 (on 8v's own held-out lines: 0.644 / 0.511). The model is not
  tied to one page.
- **Combined fit** (train: 8v lines 1–9 + 9r lines 1–10; test: 8v lines 10–19 + 9r lines
  11–19, 38 words):

  | test IoU, mean | 8v | 9r |
  |---|---|---|
  | unfitted, placed | 0.565 | 0.551 |
  | unfitted, composed | 0.470 | 0.446 |
  | fitted, placed | 0.661 | 0.668 |
  | fitted, composed | 0.530 | 0.528 |

  - 8v's composed score rose from 0.511 (8v-only fit) to 0.530 with 9r's words added.
  - Training instances now: f, g, h, b 4 each; x 6; q 3; z and long s 1 each.
  - Angle check still flat: composed IoU varies by at most 0.009 from 6° to 26°.
- **A defect found and fixed: strokes collapsing.** The first combined fit scored well
  but drew N as two minims and the uncial d without its ascender: IoU alone lets a stroke
  hide inside its neighbours, which deletes it. Two changes:
  - A stroke may not shrink below 70% of its starting length (`MIN_LEN`).
  - **The N crossbar is a hairline,** from about two-thirds down the first stem to the
    foot of the second, faint enough in some N to vanish in the scan. A 16° nib cannot
    make a hairline on that slope, so it is drawn edge-on: the nib turned into the stroke,
    or its corner. My starting skeleton had a thick diagonal higher up, which is wrong.
    The engine now has edge-on strokes (`edge_strokes` in the hand file).
  - The constrained fit costs 0.01 placed and nothing composed, and the letters are
    letters again.
- **Still weak:** g and h look doubtful in the specimen; *Et*, the nomina-sacra strokes
  and the line-end extensions are not modelled.

### 9v (leaf 0019): the same hand with a broader pen; the fit on three pages

Records: `data/kells/f009v_lines.json`, `f009v_nib.json`, `f009v_variants.json`; the hand
file `data/hands/kells_8v_majuscule.json` is now fitted on 8v, 9r and 9v together.
By the user's division this is still Hand A (1r–19v).

- **Content:** *Breves causae* of Matthew continued, 19 lines. Starts mid-entry
  (*demonium eicit*). Then: the apostles given *potestatem curandi*; John sending
  *de carcere*; Jesus reproaching the cities (*inproperat … ciuitatibus*); *reuelasti
  paruulis*; the disciples; the withered hand (*aridam*); a man freed *a demonio*.
- **Pen:**
  - 16 of 19 lines valid; lines 8, 10 and 13 fail the gate.
  - Angles 12.0–21.5° (mean 15.3°, sd 2.6°). Pooled: 13.5°, W 10.60 px.
  - The angle is the same as on 8v and 9r within the line-to-line spread. **The width is
    not:** 10.6 px against 9.12 and 9.24.
  - Independent check: the letters are the same size (body 42 px; 8v and 9r 41 px),
    but the strokes are heavier. Median stroke width is 9 px against 7 and 7.25, and the
    ink area is 7% larger. The hairline floor is unchanged at about 1.8 px. Ink spread
    or a wetter pen would thicken the hairlines too; a broader nib does not. Reading: a
    broader nib, or a re-cut one, with the letter size kept.
  - **The glyph fit cannot confirm the nib width.** Composed IoU rises with a wider
    rendering nib on every page, so IoU prefers more ink whatever the truth:

    | page | 9.12 px | 10.6 px | 12.0 px |
    |---|---|---|---|
    | 8v | 0.530 | 0.552 | 0.552 |
    | 9r | 0.528 | 0.547 | 0.553 |
    | 9v | 0.496 | 0.525 | 0.544 |

    9v gains about twice as much from 9.12 to 12 (+0.048 against +0.022 and +0.025).
    That agrees with the broader nib, but only weakly. Nib width therefore comes from the
    broad-nib instrument alone, and the fit uses each page's measured width
    (`nib_px_by_page`).
- **Variants (counts, not rules):**
  - d before a, e, o: uncial 4 of 6.
  - The word *ad*: uncial d 3 of 3. Over three pages, 5 of 5. This is the one context
    with no exception so far, so the engine treats *ad* on its own.
  - d elsewhere: upright 4 of 9, counting the three *ad*.
  - Long s before t: 5 of 5 (*apostolis*, *potestatem*, *apostolorum*, *est*,
    *reuelasti*). On 9r it was 0 of 2.
  - Pooled over 8v, 9r and 9v: uncial d before a/e/o 13 of 18; upright d elsewhere, *ad*
    left out, 17 of 29; long s before t 9 of 12. `insular.py` now carries these counts.
  - n and r: N and R throughout.
- **Transfer check:** the 8v+9r glyphs, unchanged, on 9v's lines 11–19 scored placed
  0.647 and composed 0.525. That is the same as on the pages they were fitted on.
- **Combined fit** (train: lines 1–9 of 8v, 1–10 of 9r, 1–10 of 9v, 3 rounds; test: the
  lower lines of each page, 60 words):

  | test IoU, mean | 8v | 9r | 9v |
  |---|---|---|---|
  | unfitted, placed | 0.565 | 0.553 | 0.553 |
  | unfitted, composed | 0.470 | 0.438 | 0.449 |
  | fitted, placed | 0.680 | 0.685 | 0.655 |
  | fitted, composed | 0.535 | 0.525 | 0.524 |

  - With 9v added, placed IoU rose by about 0.02 on 8v and 9r (8v+9r fit: 0.661 and
    0.668).
  - **Composed IoU did not move** (8v +0.005, 9r −0.003, 9v −0.002 against the
    transfer). The letter shapes have stopped limiting composed words. The limit now is
    the spacing model, which is one fixed advance per letter with no kerning, no joins
    and no context.
  - Angle check: composed IoU is highest at 16° on all three pages. It falls by at most
    0.008 at 6° or 26°. This is weak evidence for the measured angle, not proof.
- **Uncial d, corrected by the data:** my starting skeleton gave the uncial d a tall
  ascender leaning back. The fit pulled it down to a short hook curling left, barely
  above the body line. I took that for another collapsed stroke and checked the 8v
  crops (*dominis*, *demarg*, *iordane*): the fit is right. In this hand the uncial d
  is a round bowl with a short leftward hook at the top-left, not a tall stroke.
- **Still weak:** g (5 training instances) and h (7); z (1). *Et*, the nomina-sacra
  strokes and the line-end extensions are not modelled.

### Correction after 9v: ascenders and the round d (the user's report)

The user found two faults in the specimen: the tops of b, l and upright d were
disconnected strokes that floated, and the round d had no ascender at all and read as
an o. Both were mine, and the user chose the fix: redraw the starting shapes from
measurements, then refit.

- **What the page shows** (fitted letters overlaid on crops of every training
  instance; topmost ink above the body line in nib widths, `W` = 9.12 px):
  - l: median 2.0 (13 instances). Upright d: 2.0 (9). b: 1.5–2.1 (5). h: placements too
    uncertain to measure, so taken as 2. My starting skeletons had 3.6.
  - The ascender head is a wedge leaning up-left, made by the stem's own stroke: the pen
    enters from the left and turns down. I had drawn it as a separate dash. The fit
    shortened b's and l's stems to about the right height and left the dash in the air.
  - Upright d kept a stem far too tall because of my own guard against vanishing strokes
    (`MIN_LEN`: no stroke below 70% of its starting length). The true stem is about 58%
    of the starting one.
  - **Round d:** the ink above the body line is small (median 0.4 nib widths, 18
    instances), but the ascender is real. The back rises on the right, runs flat over the
    top of the bowl along the body line, and ends in a point beyond the bowl's left edge.
    It often reaches over the letter before it. My fitted stroke had folded back inside
    the bowl. In my 9v report I wrongly called that shape correct.
- **Fix** (`insular_init.py`): `ASC` = 2.0 and `HEAD(x)`, so the wedge is the start of
  the stem stroke for l, b, h and D. The round d's back runs out to a point at x = −0.7.
  Refit on 8v+9r+9v, 3 rounds, same split as before.
- **Results** (test IoU, means):

  | | 8v | 9r | 9v |
  |---|---|---|---|
  | old start, unfitted, placed / composed | 0.565 / 0.470 | 0.553 / 0.438 | 0.553 / 0.449 |
  | new start, unfitted, placed / composed | 0.576 / 0.484 | 0.564 / 0.451 | 0.566 / 0.461 |
  | old fit, placed / composed | 0.680 / 0.535 | 0.685 / 0.525 | 0.655 / 0.524 |
  | new fit, placed / composed | 0.672 / 0.534 | 0.686 / 0.533 | 0.665 / 0.529 |

  - The measured shapes match the ink better before any fitting.
  - After fitting, they are as good or better on every page but one score (8v placed,
    −0.008). The overlap score had barely noticed the floating dashes; the eye notices at
    once. IoU alone does not guard letter structure, which is now the second case after
    the N crossbar.
  - Fitted shapes: l and upright d heads at −1.7 and −2.0. The round d's ascender runs
    out to x = −1.2. h's wedge has shrunk to almost nothing; it has only 7 instances.
  - Angle check: composed IoU still varies by under 0.01 from 6° to 26°. The best is at
    16° on 8v and 9v and at 21° on 9r (0.534 against 0.5335 at 16°).
- **Specimen:** five lines of 8v (1, 2, 4, 5, 8) are added, set as the scribe wrote them:
  his word groups, his line pitch (14.75 nib widths), the variant choices from the
  counts, and the measured pen. Gaps between word groups are set at 3.5 nib widths:
  gaps on 8v–9v run 25–40 px, a range that includes some splits inside words, so this
  is an estimate. Initials are drawn as plain letters. *Et*, the nomina-sacra bars and
  the line-end fillers are left out.
- **Readings corrected while setting the lines:**
  - Line 2 is *De babptismo* (the user caught my *babtismo*).
  - Line 5 is *incafarnaum*, with an f.
  - Line 8 after the green initial reads, as written, **Q·o·n n·o·u·e·n·i·t** (*Qon
    nouenit*, the user's reading).
  - The text expected here is Matthew 5:17, *non ueni soluere legem*. In the *Breves
    causae* that would read *Non uenit ihs soluere*. So the Q may be a misdrawn N
    initial, and *no* a doubling like the dittography on 7r. This is a hypothesis, not
    checked against an edition.

### 10r (leaf 0020): Hand A with the 8v pen; the Et ligature modelled; the d habit shifts

Records: `data/kells/f010r_lines.json`, `f010r_nib.json`, `f010r_variants.json`. The hand
file is now fitted on 8v, 9r, 9v and 10r.

- **Content:** *Breves causae* of Matthew continued, 19 lines, from *(mater et fratres) ad
  ihm stant foris* to *et episcopatu petri super petram*. Chapter openings: the parable
  of the sower, the tares and the mustard seed, the treasure and the pearl, John's head
  in a dish, the five loaves, walking on the sea, washing of hands, the hem of the
  garment, the many healed (line 14, place name not read with confidence), the
  daughter healed *a demonio*, the seven loaves, the sign and the
  leaven, Peter's office. Seven coloured initials, two red-dotted ornament sprays, a
  short line 5 filled with ornament, and a modern pencil "10" at the foot.
- **Pen:**
  - 16 of 19 lines valid; lines 16, 17 and 19 fail the gate (19 carries the ornament
    tail).
  - Angles 10.0–16.5° (mean 14.4°, sd 1.6°); pooled 15.5°, W 9.33 px.
  - Lines 17–18 read 10°, the lowest single lines so far. They also read wider
    (W 10.2–10.4 px), so the pen may have been turned or re-dipped near the foot of the
    page. Two lines are not enough to call that a pattern.
  - Stroke weight, the same measure on all four pages (median width on the skeleton of
    the body-band ink): 8v 8.0 px, 9r 8.25, 9v 8.94, 10r 8.25; body 41, 41, 42, 42 px.
    **10r is back to the 8v/9r pen**; 9v's broader pen was a page-level episode. (This
    method gives smaller contrasts than the one quoted at 9v; both put 9v heaviest.)
- **The d habit shifts:**
  - Before a, e, o the uncial d appears **3 of 10** times (8v–9v: 13 of 18).
  - After the *Et* ligature the word *de* takes the upright d 5 of 6 (*et de semine,
    rete, bona, his, fermento*); the exception is *Et depiscopatu*.
  - Elsewhere: upright 3 of 4 (*in disco*, *duobus*, *lauandis*; uncial in *saducaei*).
  - *ad* is uncial again: **6 of 6** over four pages.
  - Pooled over four pages: uncial before a/e/o 16 of 28, which is still just a
    majority; upright elsewhere 20 of 33. Whether the shift on 10r reflects the context
    after *et*, or a change of habit as the scribe goes on, needs more pages.
- **Long s before t:** round S in *stant* (0 of 1). Pooled: 9 of 13.
- **The Et ligature, now a glyph (`&`):**
  - The word *et* is always the ligature on 10r, 13 of 13. Its shape: a tall, round E,
    rising about 1 nib width above the body, its bowl closed; the t's crossbar starts
    from the E's top, and the t's stem runs down to the right.
  - ~~The same ligature writes the letter pair e+t inside words~~ **Wrong; see
    "Correction after 10r: the Et sign is the word et only" below.** Inside words the e
    is an ordinary e joined to the t's crossbar, a different shape from the Et sign.
- **Readings:**
  - Line 19: *Et depiscopatu*, *de episcopatu* written with one e.
  - Lines 5–7: line 5 ends *misa* + the 3-shaped m sign (below), so *misa(m)*. Line 6
    ends *margare-* and line 7 begins *mare*. The expected sense is the net cast into
    the sea and the pearl (*margarita*); the letters are recorded as written.
- **8v line 3** (set in the specimen): *ubi zabuslus temptat ihm* (= *Iesum*; the user's
  reading agrees). *Zabulus* is a Late Latin form of *diabolus*. The *s* is either a slip
  (the same scribe wrote *babptismo*, an intruded consonant in a harmless word) or a
  deliberate deforming of the devil's name (the user's suggestion; compare English
  "deuce"). **Test:** if Hand A writes *zabulus*/*diabolus* cleanly elsewhere, it is a
  slip; if every occurrence is bent, it is avoidance. Check every later occurrence.
- **Transfer check:** the 8v–9v glyphs, unchanged, on 10r's lines 11–19 (23 words, the 4
  with *Et* left out because the old model has no `&`): placed 0.679, composed 0.535.
  That is as good as on the pages they were fitted on.
- **A subfixed i, 8v line 11 (pointed out by the user):** *nesciat sinistra quid faciat
  dextera*. In *sinistra* the letters run S · i · N, then a stroke hangs from the foot of
  the N below the baseline and curls left: the second i, written under the line. Then
  the long s, t, R, a. I had read the descender as the long s dropping below the line,
  and the 8v notes and variant record said so; both are corrected. That gives Hand A a
  third i form besides the wedged minim. The descending i is the ancestor of j, so `j`
  is reserved as its key. A read through every line strip of 8v, 9r, 9v and 10r found
  no second clear instance, though the strips are at reduced scale and a short one
  could be missed. One instance is too few to fit: the form is recorded and will be
  modelled when more appear. The 8v test word is keyed as plain *SiNistRa*, so its
  score carries this error.
- **The st ligature (pointed out by the user: *perangustam portam*, 8v line 19):** the
  long s of *angustam* rises above everything in the line, and its head curls right and
  comes down into the t's crossbar. Checked on every long s before t on 8v and 9v
  (*potest*, *est*, *angustam*, *apostolis*, *potestatem*, *reuelasti*): all join the t
  this way. Where s and t stand apart (*magister* 9r, *stant* 10r) the s is round.
  - So the "long s before t" variant, 9 of 13, is really an **st ligature**, built like
    the *Et*: the letter before t hooks into its crossbar.
  - Hand A writes no long s anywhere else on these four pages, so the separate long-s
    glyph is replaced by a joined `$` glyph (long s + t). The engine writes it for s+t
    by the 9/13 count; otherwise round S, standing apart.
  - *sinistra* is keyed as *SiNi$Ra*, with its subfixed i drawn as a plain i for now.
  - **The long-s family (the user's information):** long s forms ligatures with a
    following s (long + long, or long + round, the origin of German ß), h, i, j, l, k,
    and f (the last in rather wild, improvised forms). sp and st are the rarer pairs in
    this script, though not unheard of in later Textualis. Against that background,
    Hand A's only long s on 8v–10r is in st (9 of 13 st pairs), which is notable. Watch
    on later pages for ss, sh, si, sl, sf and sp. When a second partner appears, `$`
    should become one member of a family that shares the long-s head, fitted across
    all partners.
- **The 3-shaped sign at line ends (pointed out by the user at 9r line 1, *in regnum
  caelorum*):** a 3-shaped stroke hooked onto the last letter and dropping below the
  baseline. In Latin palaeography the sign can stand for several things (s, -rum, and
  others; the user's information). In Hand A it appears four times, always as the last
  mark of a line, and stands for **m** each time:
  - 9r line 1: *caeloru* + sign = *caelorum*;
  - 9r line 11: *demoniu* + sign = *demonium*;
  - 9v line 4: *cu* + sign = *cum*;
  - 10r line 5: *misa* + sign = *misa(m)*.
  It is used only at the right margin, so it reads as a device to fit a word into the
  line. Not modelled yet (none of the four is in a training word); it belongs with
  line-end fitting, together with the drawn-out final a and e and the line fillers.
  - Later practice (the user's information): especially in less formal Gothic hands,
    *cum* (and *con-*) got its own sign, shaped like a 9, with its bowl at x-height and
    its tail hanging below the baseline. In Hand A, *cum* is still *cu* + the m sign.
    Keep for the Gothic and Textualis hands.
  - The user's example of standard later shorthand: **9niuͥũ**, read *connivium*: the 9
    sign for *con-*, a superscript vowel, and a tilde over the last u for *-um*. Three
    abbreviation devices in one word.
- **Fit on four pages** (train: upper lines of 8v, 9r, 9v, 10r; test: their lower lines;
  3 rounds; with the `&` and `$` ligatures, and all e+t and s+t words re-keyed):

  | test IoU, mean | 8v | 9r | 9v | 10r |
  |---|---|---|---|---|
  | unfitted, placed | 0.566 | 0.564 | 0.567 | 0.548 |
  | unfitted, composed | 0.479 | 0.464 | 0.464 | 0.453 |
  | fitted, placed | 0.681 | 0.695 | 0.672 | 0.676 |
  | fitted, composed | 0.549 | 0.548 | 0.531 | 0.534 |

  - Composed rose on every page against the three-page fit (0.534 / 0.533 / 0.529):
    the first real gain on that score since 9v.
  - The first `&` had an inner tongue that the page does not have. The fit left it in
    empty parchment, and the overlap score did not object (0.547 with it against 0.547
    without, on 8v). This is the third structural error that IoU passed and the eye
    caught; overlays against the page are now a required step after each fit.
  - A wrong key was found while re-keying: 9v *siuos* had been keyed with a long s
    since 9v. The page has a round S; corrected.
  - Angle check: composed IoU varies by under 0.01 from 6° to 26° on every page. 16°
    is the best or within 0.001 of it.
- **Specimen:** 8v lines 1–8 in order, no line skipped; *Et* and the e+t and st
  ligatures now drawn.

#### Specimen after 10r: lines from four pages

`examples/kells_8v.py` now sets four blocks of text in the fitted hand: 8v
lines 1–8, 9r lines 6–9, 9v lines 13–16 and 10r lines 15–19. The words are
grouped as the scribe grouped them, the line-end breaks are the page's
("et a / lio", "dormi", "haecasa / pientibus", "in"), and the initials are
drawn plain. The letter forms are the engine's choices from the pooled counts,
not copies of the page, so in some places they differ from the manuscript:

- magister (9r L8): the page has round s standing apart from the t, but the
  engine joins every s+t into the st ligature. The rule ("a long s always
  joins the t; s and t apart means round s") is a fact about the page; which
  one a given word takes is not yet modelled.
- et defermento (10r L18): the page has the upright d, as in 5 of 6 cases
  of "de" after Et; the engine draws the uncial, since it knows only "d before
  a, e, o" (16/28 uncial) and not the Et context. (et depiscopatu, L19, is the
  one uncial case of the six, so there the engine agrees with the page.)
- The line-end m sign (caeloru(m), demoniu(m), cu(m), misa(m)) and the
  subfixed i are not drawn; the words are spelled out in full.

### Correction after 10r: the Et sign is the word et only (the user's note)

The user: the Et ligature "is only used in the meaning of the word 'and', not as a
general 'et' ligature. So writing p&& (as to mean 'petet') is entirely incorrect."

Looked at again, the page agrees, and it shows what I had merged. *Et petrum*
(10r line 10) has both side by side:

- **The Et sign** (`&`): a broad, flat-bottomed E like a 6, its head curling back to
  the left, its bowl closed; a hairline at the headline runs from inside the bowl into
  the t's crossbar, and the t's stem is a straight diagonal stroke down to the right.
  13 of 13 for the word *et* on 10r; used for nothing else.
- **e joined to t inside a word** (`%`): an ordinary e made tall. Its back rises about
  2 nib widths above the headline (1.6–2.7 on the overlays), its top arches over to
  the right and comes down into the t's crossbar, and its eye is a hairline at the
  headline that runs on as the bar. A letter join, like the st ligature, not a word
  sign: it even crosses a word boundary in *de te(loneo)* (9r line 13).

**Survey of every line of 8v–10r** for e+t inside a word (or run together): joined 13 of
16. Joined: *nazareth*, *petrum*, *caetera* (8v); *superpetram*, *petri*,
*de te(loneo)* (9r); *bethsaida*, *petunt* (9v); *petram*, *petrum*, *petunt*,
*petri*, *superpetram* (10r). Plain e t: *cauete* (8v), *profetae* (9v), *rete*
(10r). My earlier "6 of 7, a letter-pair ligature" counted only already-boxed words
and took the joined e for the Et sign.

**Changes:**
- `keys_for`: `&` only for *et* at the start of a written group (`ET_WORD` 13/13);
  inside a word e+t → `%` by `ET_JOINED_IN_WORD` 13/16. *petet* → p % %. A word that
  only begins with et (*etiam*, *etenim*) would be taken for the conjunction; none is
  seen in this hand yet.
- New word boxes from the survey, chosen because they hold the form, not by score:
  8v line 5 *petrum* (train), 9r line 3 *superpetram* and line 7 *petri* (train), 10r
  line 19 *superpetram* (test). The three *-am*/*-um* boxes run into the line filler
  and are trimmed by hand at the m's last minim (8v 2030, 9r 1918, 10r 1738). Left
  out: *caetera* (8v line 7: the decorated, coloured Et initial is fused into its
  box) and *de te(loneo)* (9r line 13: the box tool splits it oddly).
- The `&` glyph was partly trained on the in-word joins; refit without them.

**The first `%` skeleton was wrong, and only the overlay showed it** (fit9: test
scores within ±0.01 of fit8). It rose 0.8 nib widths, had a diagonal tongue and no
top arch; the overlay put the tongue in empty parchment and left the arch's ink
uncovered. Redrawn from the overlays (tall back, top arch into the bar, headline eye
running on as the bar) and refit (fit10, installed):

| fit | placed (8v/9r/9v/10r) | composed (8v/9r/9v/10r) |
|---|---|---|
| fit8 (& for all e+t) | 0.681/0.695/0.672/0.676 | 0.549/0.548/0.531/0.534 |
| fit9 (% first draft) | 0.685/0.694/0.671/0.671 | 0.545/0.544/0.541/0.538 |
| fit10 (% redrawn), installed | 0.683/0.693/0.676/0.673 | 0.550/0.548/0.545/0.536 |

The test sets differ slightly between fit8 and fit9/10 (10r gains *superpetram*; e+t
words scored as `%`), so the comparison is rough. Angle check: 16° best or within
0.001 on every page except 8v (11°: 0.5498 vs 0.5496). Unfitted: placed
0.566/0.564/0.570/0.547.

**Open:** on the fit10 overlay the Et sign's t has become a near-straight diagonal
with a small kink. The page's Et has a straight diagonal t-stroke, not the c-curved t
the skeleton was drawn from; this is the next thing to clarify in the Et's shape.

### The Et sign redrawn: clear strokes (the user's request)

The user: "We want clear strokes in place of fuzzy, untraceable guesses." Traced at 5x on
10r lines 3, 6 and 8 (ink mask and a nib-width grid), the Et is three strokes:

1. **Bowl:** from the head, just right of the headline (x ≈ 4.7), up and left over the
   top (≈1.2 nib widths above the body), down the left side, round the bottom and into the
   lower part of the diagonal.
2. **t-stem:** a straight, thick diagonal from inside the top arc down to the right,
   reaching the baseline at x ≈ 5.5, ending in a short downward tick (line 6). It is the
   right wall of the bowl's counter: the "6 + α" look.
3. **Crossbar:** a hairline just under the headline, from the end of the head to the right;
   its length varies with the space before the next word (to x ≈ 10.5 on line 6).

The long base strokes running right on lines 3 and 8 are joins into the next letter (S, D),
not part of the sign. Three refits on the way, each checked by overlay *and* by rendering:

| fit | change | test composed (8v/9r/9v/10r) | what the rendering showed |
|---|---|---|---|
| fit10 | old Et (c-curved t) | 0.550/0.548/0.545/0.536 | t straightened into a kinked diagonal |
| fit11 | traced three strokes | 0.547/0.545/0.544/0.535 | diagonal floated below the arc: read as a Q |
| fit12 | diagonal starts inside the arc | 0.544/0.543/0.542/0.534 | counter open at the bottom |
| fit13 | bowl runs into the diagonal, installed | 0.548/0.545/0.547/0.539 | closed counter, three clear strokes |

IoU scores the four alike (within run-to-run noise). Twice the defect was where the ink was
already covered by another stroke, so the fit had nothing to gain by closing it: the
starting skeleton must state such joins.

**The scribe's variation, measured** (`calibration/kells/et_instances.py` →
`data/kells/et_instances.json`): the Et refitted on each of its 12 instances on 10r
(8 train, 4 test), the rest of each word held fixed. Each instance's own shape covers its
ink better than the shared one by 0.005–0.032 IoU; the median spread of a skeleton point
is 0.12 nib widths (about 1 px on the page). The scribe repeats this sign very closely.
`examples/kells_et.py` draws sixteen Ets sampled from that spread (principal components of
the 12 shapes, normal scores at the measured variances) and the 12 measured shapes.

**Still wrong in the rendering:** (1) the bowl's bottom and top are hairlines, while on the
page they are 0.6–0.8 nib widths thick: a fixed 16° pen cannot make them, so either the pen
turns through the bowl or the bowl is more tilted than drawn; (2) the sampled diagonals
wave, where the page's is straight: the per-point spread includes fitting noise, and a
straight stroke should be stated as straight (two or three points), not left to the fit.

### The Et's weight: measured, not a pen turn (follow-up to the two faults above)

**Is the thick bowl a turned pen?** `calibration/kells/weight_map.py` takes the page
instrument's own samples (`broadnib.skeleton_samples`: skeleton pixels away from junctions
and stroke ends, locally straight, direction and width at each), keeps those inside one
letter's fitted strokes, and subtracts the width the page's pooled pen (angle, W, floor)
would make in that direction. The ownership mask is drawn with the page pen and its floor,
never with the glyph's own weight. Then the instrument's one-angle model (a fixed pen, no
turn) is fitted to each glyph's samples alone. In page nib widths, on the training words
of the four pages:

| glyph | samples | angle | W | floor | rms / W | residual median | share ≥ 0.15 heavier |
|---|---|---|---|---|---|---|---|
| & | 1060 | 13.0° | 1.21 | 0.25 | 0.071 | +0.118 | 40% |
| o | 3147 | 13.0° | 0.98 | 0.15 | 0.067 | −0.012 | 10% |
| e | 3508 | 15.0° | 1.03 | 0.16 | 0.067 | +0.014 | 13% |
| a | 4143 | 14.5° | 1.00 | 0.20 | 0.048 | +0.006 | 11% |
| c | 1080 | 17.0° | 1.03 | 0.15 | 0.064 | +0.020 | 15% |

All five pass the instrument's gate (36 direction bins). The round letters match the page
pen. The Et has the same angle as o, and its mark is about a fifth wider with a heavier
floor. A fixed pen with more weight explains the thick top and bottom of the bowl, and it
fits as well as o does, so a turned pen is not needed. Pressure or a fuller pen-load
would both do it; the ink cannot tell which. The weight is stored per glyph (`WEIGHT` in
`calibration/kells/insular_init.py`) and used by the fitter and the renderers. It is
measured, not fitted.

*Means corrected on the way.* The first version of weight_map used its own sampler, which
kept pixels at junctions and stroke ends. That gave the Et 1.19 / 0.34 at 11.5–12°, and
every glyph read 2.5–4° flatter than the page's 16°. Running the four sampler variants
side by side (none, curvature filter, end/junction filter, both) showed that the
end/junction filter alone accounts for the difference. That is the filter the instrument
was benched with, so weight_map now calls the instrument's own sampler rather than a copy
of it. (`broadnib.samples` is unchanged: identical output on a 10r band, 9171 samples.)
fit14 was started with the old 1.19 / 0.34; fit15 uses 1.21 / 0.25.

**The hairline floor.** The instrument's model is w(h) = √((W sin(h−a))² + f²). The
renderer's rigid pen had no floor, so every hand-wide hairline came out too thin. The pen
is now a segment of W−f, swelled by a disc of diameter f (`RigidNib(..., flex=f)`). Its
width (W−f)|sin| + f stays within 0.1 W of the instrument's curve
(`tests/test_pen_floor.py`). Floors per page: 8v 1.777 px, 9r 1.806, 9v 1.422,
10r 1.976 (0.15–0.21 W). On the fit13 shapes, the floor alone lifts test composed IoU from
0.548/0.545/0.547/0.539 to 0.553/0.549/0.558/0.541 (8v/9r/9v/10r).

**The waving diagonal.** The t-stem is now three points (entry bend, then straight). The
per-instance refits give a middle-point deviation from the chord of ≤ 0.15 nib widths, and
an entry bend of 0.34 (sd 0.11).

**Measuring the scribe's variation: the instrument first.** The first per-instance refits
(one Nelder–Mead run each, at the hand fit's half resolution) gave a median point spread of
0.12–0.16 nib widths between instances. A convergence test on three instances showed that
number is not a measurement. Restarted from the installed shape perturbed by 0.15 nib
widths, the refit ends 0.17–0.33 nib widths from the unperturbed one, sometimes at better
IoU, sometimes worse, and 900 iterations end exactly where 300 do. So the optimiser
converges, but to different local optima about a fit pixel apart (0.22 nib widths at
SCALE 0.5). The spread between instances was no larger than the fit's own. Subtracting a
noise estimate from perturbed restarts did not rescue it: the "noise" (0.196) came out
larger than the total spread (0.155).

`et_instances.py` now measures at page resolution (one pixel = 0.11 nib widths) and takes
the best of three starts. It measures each instance twice from independent starts
(test-retest): with A and B the two results, the instance shape is (A + B)/2, its error
covariance is mean((A − B)(A − B)ᵀ)/4, and the scribe's covariance is the measured one
minus that. On the fit13 shapes, as a trial of the instrument, the two measurements agree
in IoU to within 0.007. Their points lie a median 0.16–0.39 nib widths apart. The spread
between instances (0.275) now clearly exceeds the error of the averaged shape (0.157), so
the variation is measurable. Both measurements start near the installed shape, so the
spread in directions the ink does not pin down is under-, not over-stated.

**Refits with floor and weight** (test IoU, 8v/9r/9v/10r):

| fit | change | placed | composed |
|---|---|---|---|
| fit13 | (installed before) | 0.680/0.697/0.675/0.677 | 0.548/0.545/0.547/0.539 |
| fit14 | hairline floor in the fit; 3-point t-stem (Et weight meant, not applied: see below) | 0.684/0.699/0.686/0.683 | 0.551/0.556/0.554/0.542 |
| fit15 | as fit14, Et weight 1.21/0.25 meant, not applied | 0.684/0.694/0.682/0.676 | 0.545/0.551/0.552/0.540 |
| fit16 | Et weight 1.21/0.25 in the loss (installed) | 0.685/0.695/0.676/0.677 | 0.549/0.552/0.554/0.544 |

fit14 is best on every page, train IoU 0.6917 (fit13 0.6868). Its angle check (composed,
6°/11°/16°/21°: 0.552/0.553/0.551/0.543, 0.551/0.556/0.553/0.543, 0.551/0.556/0.554/0.542,
0.548/0.556/0.555/0.540) is as flat as fit13's: the test words do not fix the angle; the
instrument does. fit14 was stopped by the session's 2-hour limit during the 26° check,
before it wrote its shapes. fit_kells now writes the fit before the angle check.

**A bug found by the near-equal scores of fit14 and fit15.** The two differ by up to 0.007,
as much on 8v, 9r and 9v (no Et at all) as on 10r. So the difference was run-to-run noise,
and the Et weight had made no difference. The reason: `fit_glyph` rebuilt each candidate
glyph from advance, strokes and edge only. The Et's weight never reached the loss, and it
was gone from the glyph after its first fit. eval_8v and the old 8v fitter had the same
habit. All now use one reader and one writer (`glyphs_from_fit`, `glyph_record`), with
regression tests. Neither fit14 nor fit15 is installed. fit16 is the first fit with the
weight in the loss. The variation trial above was also run without the weight.

**fit16 installed; the Et redone on it.** Train IoU 0.6872; on 8v, 9r and 9v (no Et) its
test scores are within the run-to-run spread of fit14/15, and 10r, the only page with Ets,
has its best composed score so far (0.544). Angle check (composed, 6° to 26°): flat within
0.007 from 6° to 21° on every page, lower at 26°. The overlay with the weighted pen covers
the Et's ink: heavy bowl top and bottom, straight stem, hairline bar on the headline.
The variation, measured on fit16 (`data/kells/et_instances.json`): spread between instances
0.268 nib widths (median point sd), error of the averaged shape 0.160, scribe 0.257.
`kells_et.png` shows sixteen Ets sampled from it and the twelve measured ones.

Still visible in the rendering: (1) a small hump where the bowl's bottom runs into the
stem's foot (the last two bowl points); (2) sampled Ets are more angular than measured ones
(bottom-left of the bowl, the head's hook), since twelve instances give a covariance of rank
eleven over 34 coordinates and the sampler adds variation along it at full strength.

Tools made on the way: `calibration/kells/page_lines.py` (line centres and pen per line,
the 9v method; it reproduces the 8v, 9r and 9v line records to 1 px and the 9v and 10r
per-line pens exactly; 10r's line record differs by up to 9 px, made another way). Fits are
2.5× faster (the rigid nib's swelled hull by edge-merge; not bit-identical on edge-on steps,
which moved 5 of 192 baseline word scores by ≤ 0.003).

### 10v (leaf 0021): turn-ins, a subscript t, and the minuscule n

Records: `data/kells/f010v_lines.json` (`page_lines.py`), `f010v_nib.json`,
`f010v_variants.json`.

- **Content:** *Breves causae* of Matthew continued, 19 lines, from *Ubi dicit ihs siquis
  uult post me uenire tolla(t)* to *et cum ihs sedere(t) super pullum assinae*. Chapter openings: the cross to be taken up; the
  transfiguration with Moses and Elijah; the lunatic boy; faith as a mustard seed; the
  didrachma and the stater in the fish's mouth; humility as a child; hand, foot and eye;
  the lost sheep; correction of a brother; the unmerciful servant; divorce and eunuchs;
  the rich man and the needle; first and last; the sons of Zebedee; the two blind men;
  the entry on the ass. Four coloured Et initials, coloured initials U, D, Q; rosette rows,
  sprays and one green filler on the short lines.
- **Pen:**
  - 12 of 19 lines valid; lines 7, 9, 10, 12, 13, 14 and 16 fail the gate (each carries
    rosettes, sprays or a turn-in).
  - Angles 11.0–17.5° (mean 14.6°, sd 1.8°); pooled 14.5°, W 10.69 px, floor 1.79 px.
  - Stroke weight (the 8v–10r measure): 8.25 px, body 40 px. The instrument's W is 9v's
    broad pen; the median stroke is 8v's and 10r's. **The two measures disagree here**, and
    I do not call which pen this is. (On 8v–10r they agreed in direction.)
- **Turn-ins (the overflow carried up):** five short lines end with a coloured spray and
  :· followed by the end of the line *below*: line 5's *qui fuit in ore* follows line
  6's *de statere* (line 7 then begins *piscis*); line 7's *de et ciculo eruendo* (the user's reading)
  completes line 8's *pe-*; line 9's *ter alteri* completes line 10's *al-*; line 12's
  *bus* completes line 13's *spadoni-*; line 16's *e* completes line 17's *caen-*. This
  looks like the device Irish scribes call "turn in the path" (text carried up into the
  line above, marked off). The reading has to follow it, or the text comes out in the
  wrong order.
- **Subscript t (pointed out by the user):** line 1 ends *tolla* with the t written under
  the line. It is the second subfixed letter after 9r's i in *sinistra*. Both are at the
  edge of the space: the scribe saves a letter's width at the margin.
- **The minuscule n, new on this page.** On 8v–10r every n was the majuscule N (two stems,
  a hairline diagonal). On 10v the arched minuscule n stands beside it: **10 minuscule**
  (*uenire, in, monte, sinapis, granum, indulgere, non* ×2, *spadoni, assinae*) to **14
  majuscule** (*lunaticum, eruendo, manu, correptione, conseruum, denarios, cen-,
  intrabit, in, regnum, erunt, nouissimi, caen-, sedentibus*). Line 10 has both. Both
  stand after e, o and i, so I see no rule from the neighbouring letter. The *in* of
  line 3 is minuscule, the *in* of line 14 majuscule. R stays majuscule.
- **The d:**
  - Uncial before a, e, o: **7 of 17** (10r 3 of 10; 8v–9v 13 of 18; pooled over five
    pages 23 of 45, now under half).
  - *de* after the Et sign: upright 4 of 5 (10r 5 of 6).
  - Elsewhere: upright 7 of 9.
  - Word-final *quod*: uncial, like *ad*.
  - *reddere* has both forms side by side, upright then uncial.
  - The 10r shift holds: the upright d is now the main form.
- **st:** the ligature in *post* and *statere* (pooled 11 of 15). Every other s is round,
  including both s of *nouissimi* and *assinae*.
- **The word et is the Et sign 15 of 15** (10r and 10v together 28 of 28). In-word e+t: *petro*,
  joined (`%`). **Word-final -et is the Et sign too:** *appar&* (line 3) and *seder&* (line
  19), the user's reading. See "10v readings corrected" below.
- **The long e-tongue at word end** is a habit throughout: *uenire, me, ore, reddere,
  statere, humilitate, correptione, debere, assinae*. (~~*appare-, sedere-*~~ end in the
  Et sign.)
- **Readings** (letters as written):
  - line 3 *moyse* with the insular y;
  - line 9 *Et de oue erratica*;
  - line 14 *De dite quod deficele intrabit in regnum*: *dite* from *dis, ditis*, the contracted
    *diues*, so nothing is missing; *deficele* for *difficile*;
  - line 17 *De filis zebedei et primis ac cubitas caen|e* (*filis*: the user's reading; I
    had *filus*),
    *accubitas* for *accubitis*, *caene* for *cenae*;
  - line 19 *assinae*, double s.
  - ~~Open~~ settled by the user (below): line 3 *appar&*, line 19 *seder&*, line 13
    *dimita*, line 7 *ciculo*.

#### fit17: 10v in the fit, the minuscule n modelled

- **Word boxes:** `data/kells/f010v_words.json` holds 28 train words (lines 1–10) and 22
  test words (lines 11–19). n is keyed by its form, `n` minuscule or `N` majuscule.
  - Long word-end tongues and tails are trimmed by hand. Each trimmed box says so; the
    automatic rule tried first was too weak, since 10v's tongues are 13–17 px tall.
  - Left out:
    - coloured initials;
    - *ihs* with its bar;
    - *tolla(t)*;
    - *moyse* (no y glyph);
    - boxes merged with ornament;
    - words not read with confidence.
- **The `n` glyph** starts as the first two minims of m.
- **First start was wrong:** `fit_kells.py`'s `--pages` defaulted to the four old pages,
  so the first fit17 start left 10v out. I stopped it after the unfitted scores. The
  default is now every page in PAGES.
- **Letter size:** px per advance unit is the same on every page within 3% (8v 10.27,
  9r 10.35, 9v 10.42, 10r 10.63, 10v 10.42), whatever the measured pen. The hand keeps its
  letter size while the pen changes, so letter width cannot settle 10v's pen question.
- **Transfer before refitting:** fit16 unchanged on 10v's test words (the 3 with n left
  out) scores placed 0.688, composed 0.545.

| fit | placed 8v/9r/9v/10r/10v | composed |
|---|---|---|
| fit16 | 0.685/0.695/0.676/0.677/– | 0.549/0.552/0.554/0.544/– |
| fit17 (installed) | 0.687/0.696/0.683/0.683/0.695 | 0.551/0.563/0.551/0.549/0.556 |

- **Training:** train IoU 0.6909 (fit16 0.6872). fit17 is better or equal on every page
  except 9v composed (−0.003, within the run-to-run spread).
- **Angle check** (composed): flat over 11–21°, lower at 6° and 26° on every page, as
  before.
- **Overlays:**
  - n (6 training instances, all 10v): stem, arch and second leg on the ink. The head is
    fitted as a short stroke entering from the left (the wedge serif).
  - Et (14 instances): covered by the weighted pen.
  - d, D, N (97 instances): on the ink.
- **Render:** `kells_8v.png` adds n to the alphabet row and 10v lines 13–15 in the
  scribe's own forms (`insular.word_shapes(..., keys=...)`).
- **Engine counts** (`scriptorium/glyphs/insular.py`):
  - uncial d before a/e/o: 23 of 45;
  - uncial d elsewhere: 16 of 43;
  - st: 11 of 15;
  - Et for the word *et*: 28 of 28;
  - joined e+t: 14 of 17;
  - minuscule n: 10 of 109 n in the word boxes, so "majority" keeps N and "sample"
    draws n at that rate.

#### Ductus: the direction of a stroke (the user's uncial chart and remarks)

See also `insular-majuscule-manual.md`: a modern manual's Insular Majuscule pages, checked
against our measurements (proportions, wedges and darts, letter-by-letter construction).

The user sent a modern uncial teaching chart. Its proportions (30° pen, 5 nib widths) are
today's taste, not Kells. Its stroke directions carry over, because the mechanics have not
changed: a broad nib pulls cleanly and catches when pushed up or to the left, a quill on
parchment more than a steel nib on paper.

**Rule:** where the ink cannot show the direction, a stroke is written the way the pen
pulls well.

A rigid nib's mark is the same in either direction. Reversing the round d's back on the
installed fit changes 0 of 41,057 rendered pixels, so the direction is a claim about the
scribe, not something read from the page.

- **Corrected:**
  - The round d's back now runs from its point left of the bowl, right over the top and
    down the back, in `insular_init.py` and in the installed fit (`ductus_note`).
  - A test holds it.
- **Still pushed in the model** (to check against stroke ends and overlaps on the page):
  - the e's eye stroke (rightward, then up and back left);
  - the joined e+t (`%`): its back rises from the headline;
  - the Et: the start of its bowl head rises.
- **Order, not direction:** the t draws its bar before its curve, where the chart has the
  curve first.

**For the brush (the user's remark):** a brush spends its ink in one direction. Load,
dryness (flying white, 飛白), entry press and exit lift all record which way the stroke went,
and so do overlaps. There, stroke order and direction become measurable from the page. The
shared skeleton already keeps points in writing order. The brush renderer will need a
reservoir that depletes along the path.

#### 10v readings corrected (the user's readings)

The user read the four open passages; each checked on 3× crops of the leaf.

- **Line 3 *appar&*, line 19 *seder&*.** The last letter is the Et sign: the 6-shaped bowl,
  the diagonal stem, and the crossbar running out to the right. I had read the crossbar as
  a long e-tongue, and the sign as an e.
  - So on 10v the Et sign also writes **word-final -et**, not only the word *et*.
  - Inside a word, e+t stays the joined e (*petro*), as before.
  - This narrows the rule from 10r ("the word et only"): the sign does not stand for e+t
    inside a word, but it does at the end of these two.
- **Line 13 *dimita*** (I had *dimitta*), and **line 7 *ciculo*** (I had *aculo*, then
  guessed *oculo*). The user derives *ciculo* from *cieo, ciere* or *cio, cire*, "to move,
  set in motion". Both are the same confusion, in opposite directions: the insular a, two
  c-like lobes, against t+a in one place and c+i in the other. **Rule for later pages:** at
  every a, check for a separate i or t stem before reading it.
- **Line 17 *filis*** (I had *filus*): the l and i run together.
- **Records changed:**
  - `f010v_variants.json`: the readings, a `word_final_et` list, the e-tongue list, d
    instance *dimita*.
  - `f010v_words.json`: *appar&* (train) and *seder&* (test), both with x1 back at the
    ink gap, because the run-out is the Et's crossbar and not a tongue to trim. *Dimita*
    (test).
- **Refit:** *appar&* is a training word, so fit17 learned from one wrong key. It is
  refitted as fit18.

#### fit18–fit20: the corrected keys, writing order, and drifting lines

- **fit18** refits with the user's readings: *appar&* in train, and *seder&*, *Dimita* in
  test. The Et overlay then showed *appar&* badly placed.
- **Writing order (fit19).** The placer moved each letter alone, with nothing keeping the
  letters in order. **9 of 132 training words** had letters swapped: 9r *dixit*, 10r *iN*,
  10v *appar&*, 8v *SeceSSit*, 9v *autem* and others. Each fed a misplaced instance into
  the shape fit, and a negative gap into the measured spacing. Every fit up to fit18 had
  this fault. Now a letter's origin may not pass its neighbours': letters may overlap but
  not change places (`fit_8v.fit_placement`). A test checks the installed placements.
- **Drifting lines (fit20).**
  - The cause: the body band was one horizontal pair of rules per line, measured over
    the whole written width. Lines drift: 10v line 3 runs about a nib width (14 px)
    lower at its right end, and put *appar&* at the edge of the placer's ±1.2 vertical
    range.
  - The evidence: on every page the fitted vertical offsets followed the band measured
    around each word, r = 0.86–0.98. So the offset was spending its range on line slope.
  - The fix: `body_rows(page, lines, line, x0, x1)` keeps the line's measured band
    height and shifts the band to the ink within ±300 px of the word, by at most 15 px.
    The fitter, the overlay and `weight_map` all use it.
  - The spread of word offsets fell from 0.19/0.33/0.55/0.43/0.54 to
    0.13/0.11/0.14/0.18/0.18 nib widths (8v/9r/9v/10r/10v), and no word is at the clamp.
  - The scores below are measured in the new bands, so they compare instruments as well
    as shapes.

| fit | change | placed 8v/9r/9v/10r/10v | composed |
|---|---|---|---|
| fit18 | user's 10v readings | 0.685/0.696/0.686/0.680/0.691 | 0.555/0.567/0.555/0.550/0.553 |
| fit19 | + writing order | 0.680/0.696/0.683/0.683/0.694 | 0.552/0.573/0.548/0.556/0.561 |
| fit20 | + local body band (installed) | 0.689/0.694/0.690/0.680/0.692 | 0.555/0.572/0.574/0.559/0.560 |

- **fit20:**
  - train IoU 0.6921, the highest yet;
  - composed is best or level on every page, 9v +0.019;
  - angle check flat over 11–21°, lower at 6° and 26°.
- **Overlays:**
  - n: on the ink.
  - Et, 15 instances: on the ink except the two on 10v line 3. Those are now placed
    right. Their shapes differ from the mean: the Et of *&helia* has a taller, narrower
    bowl rising above the headline, and the final Et of *appar&* is squeezed at the line
    end with a longer bar. That is the scribe's variation, and it stays in the data.
- **The start shape:** fit20 started from the pull-direction d, so the d needs no reversal
  after the fit.

#### Word-final -et in the engine: an option, not the default (the user's decision)

`insular.keys_for(..., final_et=True)` (also on `word_shapes` and `word`) ends a word in
-et with the Et sign, as in 10v *appar&* and *seder&*: *petet* gives p % &. It is off by
default, so the engine writes the joined e (*petet* gives p % %, and the word *et* stays
the only default use of the sign). With the measured advances, the sign makes a word about
1.85 nib widths wider (*petet* 20.1 → 22.0, *apparet* 37.5 → 39.3). That is its use: a
little more length at a line end, for spacing. Tests: `test_variant_choice`.

### 11r (leaf 0022): the minuscule n overtakes N; the upright d leads

Records: `data/kells/f011r_lines.json`, `f011r_nib.json`, `f011r_variants.json`.

- **Content:** *Breves causae* of Matthew continued, 19 lines, from *nummularios iecit de
  templo* to *De segregatione ouium*. Chapter openings:
  - the cleansing of the temple; the withered fig tree; the two sons sent to the
    vineyard;
  - publicans and harlots; the vineyard let to husbandmen; the wedding guests who refuse;
  - tribute to Caesar; the woman with seven brothers; the Pharisees asked about Christ's
    sonship;
  - *ut fiant … non fiant*; proselyte, oath, camel and gnat, cup and dish, whited sepulchres;
  - the tombs of the prophets; Jerusalem; *De seo Domino Christo* and the last day; the
    shortness of the time, *et seodo profetis*;
  - the ten virgins (*decim*) and the talents; the separation of the sheep.

  Coloured initials D (7), P, R, Q, H; one green spray, rosettes, two line fillers.
  The gutter of 10v shows at the left of the image (*tollat*, *uenire*…), outside the
  measured area.
- **Pen:**
  - 16 of 19 lines valid; 6, 16 and 19 fail the gate.
  - Angles 12.5–16.5° (mean 14.6°, sd 1.4°); pooled 15.0°, W 10.74 px, floor 1.70 px.
  - W rises down the page: median 10.40 px on lines 1–9, 10.85 on lines 10–18.
  - Stroke weight 8.25 px, body 40 px. As on 10v, the instrument says broad pen (9v-like)
    and the median stroke says 8v-like. The stroke measure moves in pixel-grid steps
    (8.0, 8.25, 8.49, 8.94), so it resolves less than the instrument. The body band's
    ink fraction is higher than on any page so far (0.39 against 0.34–0.37).
- **Turn-ins:** four, each the end of the line below carried up into the short line above
  (as on 10v):
  - line 1's *mo filios* completes line 2's *Et ho-*;
  - line 6's *cesaris* completes line 7;
  - line 11's *et culice et* follows line 12's *de camillo* and leads into line 13's
    *calice*;
  - line 14's *profetas* completes line 15.
- **The minuscule n is now the commoner form:**
  - 18 minuscule to 15 majuscule (10v 10 to 14; 8v–10r none).
  - Both forms appear in one word: *contempnunt* N n n; *monumentis* n N on line 14, but
    N N on line 13.
  - No rule of context shows yet. The trend over the pages does.
- **The d:**
  - Uncial before a, e, o: **5 of 15**. Pooled 8v–11r: 28 of 60, now under half, so the
    engine's majority choice there is now the upright d (`D_UNCIAL_BEFORE_ROUND`; *dominus*
    in the specimen's majority line is now written with it).
  - *de* after the Et sign: upright 3 of 3.
  - Elsewhere: upright 4 of 6.
  - *ad*: uncial (8 of 8 over 8v–11r; line 5 *ad se*, first read *a se*).
  - **Double d is upright then uncial:** *Reddite*, as in 10v *reddere* (2 of 2).
  - Line 16's d belongs to *dō* (Domino, in *De seo Domino Christo*: the user's reading) and is
    uncial. Line 17's *seodo|profetis* has an upright d.
- **e+t:** joined in *profetarum*, *profetas* (line 14), *profetis* (line 18) and across the space in *de templo*;
  plain in *meretricibus*. The word *et*: the Et sign 13 of 13, none coloured. No
  word-final -et on this page.
- **st:** *est*, ligature.
- **Abbreviations, new in the records:** *dō* and *dī* (deo, dei: a bar over the d), *dō* for *Domino* on line 16,
  *q:* for *quae*, *xp̄o* (Christo) twice.
- **Also:** *hyrusalem* with the insular y.
- **Readings** (letters as written):
  - *iecit* (from *iacio, iacere, ieci, iactus*: throw, cast; the user's reading, not a slip for
    *eiecit*), *Parabulam*;
  - *Herusalem hyrusalem*;
  - line 5 *misos ad se*: *misos* (for *missos*) has 4 stems before its one s; *ad se* I first
    read *a se*. The uncial d's short back crosses the top of the a, as in *ad* on line 6.
  - *inuita|ti*: the start of line 6 is t + i, not an insular a. I checked it under the
    a/ci rule from 10v: the t's bar runs out to the left.
  - **Line 15 *interficis***, first read *interficias*. On this page a bowl notched at the top
    and closed by a stem is **c + i** (*dicit*, *interficiunt*). The insular a is two open c's.
    *interfic|is* has f, i, c + i, s, and no a. I found it in a check of every a on the page
    after the *profetis* correction.
  - **Lines 10–11 *ut fiant … non fiant*** (the user's reading). I had *faciant* twice, the
    word the Gospel text led me to expect. The f in both has a head that bends down into a
    bowl notched at the top. That looks like the c+i bowl, but it belongs to the f, and the
    stem after it is the i. In *faciunt* on line 11 the f's bar is flat, with a separate a
    after it. So a notched bowl right under an f's bar is part of the f, not a c. Line 10's
    *fiant* was a training word. I stopped fit21, which had *faciant*, took that box out of
    the shape fit (the bowl-headed f is a variant the engine does not draw, and one ink run
    joins it to *dicunt ut*), and refitted. Line 11's *fiant* stays as a test word.
  - **Line 18 *De decim*** (the user's correction; I had *decem*): *decim* for *decem*. The
    letter after the c is an i, not an e: I read the word I expected, not the strokes.
  - **Line 19 *ouium*** (the user's correction; I had *omnium*). After the o there are 8
    stems (u 2, i 1, u 2, m 3), where *omnium* needs 11. **Rule for later pages:** count
    the stems in every run of minims before reading the letters, and after every t, so that a
    t + i is not read as an a.
  - **Line 17–18 *et seodo|profetis*** (the user's reading): *profetis*, not *profetas*, and not
    *pseudoprofetas*. I read the t's curve and the i after it as an insular a: the a/ti
    confusion of 10v (*dimita*, *ciculo*) again. Counting the strokes settles it: in the
    same stretch after the joined e+t, line 18's word has one stroke fewer than line 14's
    *profetas*.
  - **Line 16 *De seo Domino Christo*** (the user's reading): *seo*, then *dō* for *Domino*
    and *xp̄o* for *Christo*. I had run *seo* and *do* together as *seodo*.
  - Line 17 *De braeuitate uitae temporum*: *uitae* is right (the user); *braeuitate* for *breuitate*.

#### fit21: 11r in the fit; two d keys corrected from the overlay

- **Words:** 11r adds 40 train boxes (lines 1–9, and line 10's *esse*, *uae farisaei*)
  and 23 test boxes (lines 11–19). The left-out words are listed in the words file's
  `about`. The first fit21 run still had line 10's *faciant*; I stopped it and restarted
  once that box was out (see *ut fiant* above).
- **fit20 on 11r before 11r was trained (out of sample):** placed 0.718, composed 0.531,
  scored on the corrected test words. (0.714/0.537 on the earlier keys, which had
  *faciant*, *interficias*, *profetas* and *decem*.) The shapes carry over to a page they
  never saw; the spacing less so.
- **Scores** (test words, never fitted):

  | fit | placed 8v/9r/9v/10r/10v/11r | composed |
  |---|---|---|
  | fit20 | 0.689/0.694/0.690/0.680/0.692/0.718 | 0.555/0.572/0.574/0.559/0.560/0.531 |
  | fit21 (installed) | 0.688/0.697/0.691/0.679/0.693/0.720 | 0.559/0.571/0.576/0.564/0.561/0.533 |

  Composed improves on five of six pages, by 0.001–0.005, and falls by 0.001 on 9r. Train
  IoU 0.701 (fit20 0.692 on a smaller train set, so not comparable). Scored at pen angles 6–26°
  in 5° steps: the best composed score is at 16° (the fitted angle) on 8v, 10v and 11r, at 11°
  on 9r and 10r, at 21° on 9v. Each is within 0.002 of the 16° score, a flat optimum.
- **Checks:** no word's letters out of writing order; no word at the vertical clamp. The sd of
  the word offsets is 0.10–0.17 nib widths per page (11r 0.12). Weakest 11r train words:
  *& inuita* 0.61 (the Et-sign group squeezed at the line end; its box is 0.83 of the
  summed advances), *& ho* 0.64, *de publica* 0.64.
- **Overlays** (Et, n, uncial d, upright d, fit21 on the ink) are good on 11r. They showed
  two wrong keys on earlier pages:
  - **8v line 9 *adimplere*:** an uncial d, keyed and counted upright. Its back curls left
    at the headline and does not rise like the upright stem. Placed IoU with fit21: 0.563
    uncial, 0.520 upright. The 8v count becomes upright 8 of 14 elsewhere (it was 9).
  - **10v line 7 *eruendo*:** an upright d, keyed uncial. The variants file already had it
    upright. Placed IoU 0.627 upright, 0.607 uncial.

  Both are corrected in the word files. fit21 was trained with the wrong keys, on 2 of
  about 55 d's.
- **fit22: the corrected keys** (installed, replacing fit21). The test words are the
  same as fit21's.

  | fit | placed 8v/9r/9v/10r/10v/11r (mean) | composed (mean) |
  |---|---|---|
  | fit21 | 0.688/0.697/0.691/0.679/0.693/0.720 (0.6946) | 0.559/0.571/0.576/0.564/0.561/0.533 (0.5604) |
  | fit22 | 0.687/0.698/0.695/0.681/0.694/0.721 (0.6960) | 0.555/0.569/0.577/0.565/0.557/0.532 (0.5592) |

  - **Scores:** placed is better on five pages, composed worse on four. Every difference
    is at most 0.004, inside the spread between runs. So the scores do not decide; I had
    said fit22 would replace fit21 only if it scored better.
  - **Why fit22 is installed anyway:** it is trained on the true letter forms. The two
    corrected words fit better: *adimplere* 0.543 → 0.576, *eruendo* 0.602 → 0.611
    (train IoU).
  - **Overlays:** all 28 uncial and 26 upright d instances sit on the ink.
  - **Checks:** no word's letters out of writing order; none at the vertical clamp.
  - **Shape change:** the round d's back now runs out to x = −0.9 (fit21 −1.3).
  - **Angle check:** best composed at 16° on 8v, 10r and 10v; 11° on 9r; 21° on 9v and 11r.
    All are within 0.002 of 16°.
- **Engine counts with 11r** (`scriptorium/glyphs/insular.py`):

  | constant | uncial or variant / all | note |
  |---|---|---|
  | `D_UNCIAL_BEFORE_ROUND` | 28/60 | majority now upright |
  | `D_UNCIAL_IN_AD` | 8/8 | |
  | `D_UNCIAL_ELSEWHERE` | 19/49 | with the 8v recount |
  | `LONG_S_BEFORE_T` | 12/16 | |
  | `ET_WORD` | 41/41 | |
  | `ET_JOINED_IN_WORD` | 18/22 | |
  | `N_MINUSCULE` | 26/137 | in the word boxes; 11r alone 16/28 |

  With these counts, majority mode writes every d upright except in *ad*. It still keeps
  N: the minuscule n leads on 11r alone, not pooled.
- **Specimen:** `kells_8v.png`/`.svg` now ends with 11r lines 5–6 in the scribe's own forms:
  *colonis ubi interficiunt misos ad se et inuita | ti contempnunt uenire ad nuptias
  cesaris* (minuscule n beside N in *contempnunt*; the turn-in *cesaris*).

#### An outside review of the 11r specimen, checked against the leaf and the code

The user passed on a review of the 11r specimen image (lines 5–6) by another model and asked
that its remarks be considered. Each was checked against the leaf (lines 5–6 at full size)
or against the code.

- **Engine claims that do not apply:**
  - *Bow-ties from offset curves, fill-rule holes, a seam in closed bowls:* the renderer
    (`backends/nib.py`) does not offset along normals. Each pair of consecutive nib
    footprints is joined by its convex hull (a Minkowski sum), and all hulls are filled
    together under a nonzero rule (`svg.py`). That is a union by construction. Bowls are
    two open strokes (o, c, d), never one closed loop. At 3× scale the lines show no knots
    or holes.
  - *Polygonal skeletons:* strokes are already Catmull–Rom splines before sampling
    (`skeleton.sample`, `smooth=True`).
  - *Ends sliced at an angle:* a rigid nib lifted off leaves its own edge, at the pen
    angle. That is the flat cap the review asks for.
  - *Angle modulation:* `Stroke.angle` already takes keyframes. The Kells hand is drawn at
    one angle because nothing measured so far shows a turn. The headline darts are the open
    test (`insular-majuscule-manual.md`), and so the review's point 4.1 and the manual meet
    at the same test.
- **Paleographic claims the leaf contradicts:**
  - *Pen angle 30–35°:* measured 13.5–16.5° by page; the fits score worse at 26°.
  - *Marks over i:* none on 11r lines 5–6, and none noted on 8v–11r.
  - *Long s in misos:* the s is round. Hand A uses the long s only in the st ligature.
  - *ct and fi ligatures, a z in cesaris:* none in the text.
  - *Tight word spacing, no vertical bounce:* the gaps between word groups are measured
    (25–40 px on 8v–10r). Lines do drift by a little (fit20's local body band; word-offset
    sd 0.10–0.17 nib widths).
  - *The reading "colonia … atose [M] murta / a contempnuntque adunatas":* the text is
    *colonis ubi interficiunt misos ad se et inuita | ti contempnunt uenire ad nuptias
    cesaris*. The "M with a giant bowl" is the scribe's Et sign (the word *et*, 41 of 41),
    run into *inuita* as on the page.
- **Points worth keeping:**
  - The review reads the line-6 *ti* as *a*. That is the same t+i / insular-a
    resemblance the page itself has (see the 11r readings). The specimen reproduces it
    faithfully.
  - **Minim feet** (the review's "chopped terminals"): on the leaf the stems end bluntly,
    some with a slight turn right. Whether our straight stems leave ink uncovered at the
    foot is measurable from the overlays (red pixels below the last skeleton point).
    **Open, small.**
  - The PNGs are drawn with `ImageDraw.polygon` at 2× with no antialiasing, and the edges
    are stepped. Supersampling would fix this. Not urgent: the SVG is exact.

#### The headline darts, measured: a turned pen at the start of t and d

**Question** (from the manual, `insular-majuscule-manual.md`): are the headline strokes of d,
g, t and z thick at their left end (a "dart")? If so, is the dart made with a turned nib or
with a separate short stroke? A rigid nib at the page's fixed angle cannot make a thick
horizontal.

**The instruments, and what each can see:**

- **`weight_map.py`** (validated with the Et).
  - It now knows all six pages: its page table is derived from the fitter's own.
  - It measures the width of the bar's middle. It is blind at stroke ends: its sampler
    drops skeleton pixels within about a stroke width of an end.
- **The scan's blur**, from stem edges: the 10–90% rise is 3.1 px at the 25th percentile
  and 4–6 px at the median, on every page. So a bar about 3 px thick cannot be read by its
  half-darkness width.
- **`calibration/kells/bar_profile.py`** (new) measures ink mass column by column along the
  headline stroke, ends included. Mass is the sum of darkness across the bar, scaled by the
  page's own paper and ink levels. Blur moves ink and does not remove it, so mass reads
  width under any blur. Columns where the bar merges with other ink, or where another
  letter's ink reaches in, are left out.
- **Bench** (`--bench`): synthetic bars drawn by the engine's own rigid nib at 11r scale,
  blurred at σ 1.2 and 2.0 px, with noise and quantisation.
  - **Fixed pen:** read width 4.15–4.19 px against 4.04 true. The start *rises* from 0 over
    about a nib width, the slanted nib's own end, and is never thicker than the middle.
  - **Pen turned 45° → 15° over the first 1.5 nib widths:** peak 1.7× the bar at 0.65 nib
    widths from the ink start; it falls to a quarter of the excess within 0.95. The
    thick ink is centred on the bar (−0.02 to −0.03 nib widths).
  - **Separate short wedge stroke down from the upper left:** peak 2.5×, falls within 0.6,
    and the thick ink is centred 0.13 nib widths *above* the bar.

**`weight_map`** (fit22 placements, training words, 8v–11r): the middle of the t bar is
0.28 nib widths wide, the fixed pen exactly (residual −0.02). The left ends are heavier:
t +0.13 to +0.21, d +0.24 to +0.36, g +0.10 to +0.24. The pen angles that would explain
those widths are 25–41°.

**The profiles**, each instance aligned to its own ink start, in page nib widths:

| | instances with a thick start (≥3 columns >1.3× bar) | peak / bar | peak at | falls in | centre of the thick ink vs the bar line |
|---|---|---|---|---|---|
| t | 44 of 70 | 1.95 | 0.66 | 0.87 | −0.02 (IQR −0.10…0.07) |
| d (uncial, the back's left point) | 15 of 15 | 2.10 | 0.87 | 0.74 | −0.00 (−0.05…0.01) |
| g | 5 of 11 | 1.77 | 0.32 | 1.31 | −0.05 |
| z | 1 of 1 | 2.84 | 1.43 | 0.77 | −0.05 |

**Reading:**

1. **The darts are real.** A fixed pen moving straight starts a bar thinner than its middle.
   The leaves start most t bars, and every uncial d back, at about twice the bar's width.
2. **The extra ink is centred on the bar line.** A separate down-stroke into the start from
   the upper left (the manual's 45° wedge) would lift it 0.13 nib widths above; the leaves
   show 0.00 to −0.05.
   - The profile matches the turned-nib bench: the peak about 0.7 nib widths in, gone
     within about one.
   - The d fades a little faster, 0.74, than the bench turn: a quicker turn.
3. **The pen angle at the peak**, from w = √((W sin a′)² + f²): about **35–36°** for t and
   **38–39°** for d, against 15–16° along the bar. `weight_map`'s 25–41° at the same place
   agrees.
4. **Not settled:**
   - Pressure swelling the hairline floor would also be centred. It would need about 3 px
     of extra floor; a turn needs nothing new. The ink alone cannot exclude it.
   - A wedge from another direction is tested only for the one the manual teaches.
   - g has too few clean instances to stand alone; z has one.
   - 26 of the 70 t's have no thick start. Whether they are dartless, or merely joined to
     a neighbour, was not checked.

**Correction, after checking the instrument on the ink (the same day): the reading above is
not established.** Before building the turn, the measured dark run of every column was drawn
on crops of the first 12 t and 12 d instances (scratch only). The sheet showed two faults:

- **d:**
  - The thick part is a hump whose top edge rises above the stroke while its bottom stays
    on the line. So the extra ink lies above the stroke line, not centred on it.
  - The centre test read 0.00 only because d's reference window (1.0–1.6 nib widths from
    the fitted start) lies inside the hump itself. The back's headline part is too short
    to have a clean bar to compare with.
  - So the d's left part looks more like the bench wedge (ink above) or a path that arches
    upward than a turn. It is not settled.
- **t:**
  - The thickening sits mostly where the bar passes over the head of the letter before it:
    the top of an a (*maNdata*, *coNuocat*, *piScatoReS*, *aeDificata*), the wedge of an i
    (*dixit*), the top of a p (*baptiSma*).
  - The neighbour test uses the fitted masks, widened by 0.3 nib widths. They do not cover
    those heads' ink, so the neighbour's ink was counted as the t's.
  - The t result therefore mixes the bar with the letter before.
- **The turn fit** (`bar_profile.py --turn`) was run on these profiles before the check: t
  +15–20° over 2–2.5 nib widths, d +35–42° over 1.75–2, g +15–20° over 1. It inherits the
  same faults and is not used.

**Not changed:** no pen turn was added to the engine or the fitter.

**What a sound measurement needs:**

1. **t:** only bars whose left end is free. That means a word-initial t, or a t after a
   letter with no headline ink, checked on the sheet.
2. **The ink's two edges separately,** top and bottom, against the bar line taken from the
   bar's own clean part.
3. **A fixed-pen prediction for the local direction** of the ink's own midline in each
   column, not a horizontal bar. This matters for the d's back, which is not straight.
4. **The run sheet as a required check,** as the overlay is for the fit.

**What would follow if a turn is confirmed, not yet made:**

- **Renderer:** the headline strokes of t, d, g and z take an angle keyframe: about 36–39°
  at the start, back to the page angle within about one nib width. `Stroke.angle` already
  takes keyframes.
- **Fitter:** it draws each stroke at one angle. It would need the same keyframes, and then
  a refit.

#### The pen's footprint: an elliptical nib (after an outside review)

The second outside review (see the review notes above) said the arch tops looked too
heavy. Its explanations (skeleton bugs, a steep pen) did not hold. The observation did, and
it points at the pen model, not the skeletons.

- **The fault:** the engine's pen was a segment W − f swelled by a disc of f, so its
  width is (W − f)|sin d| + f, with d the angle between stroke and nib edge. The instrument
  models the ink as √((W sin d)² + f²). The floor adds linearly in one and in quadrature in
  the other. For strokes 5–20° off the nib edge (horizontals, arch tops, shoulders) the
  engine is 18–30% heavier: 0.376 W against 0.30 W for a horizontal on 11r. The ink
  follows the instrument: `weight_map` residuals about 0 for e, o, a, c; bar middles 0.28–0.30 W.
- **The ellipse:** `RigidNib(width, thickness=f)` draws an elliptical nib, W along the
  edge and f across it. Its width √((W sin d)² + (f cos d)²) is within 3% of the instrument
  in every direction at 16 polygon points, and within 1.7% at 32. The long axis runs along
  the edge, so no direction is traded for another (`tests/test_pen_floor.py`, every 5°).
  The renderer's fast path is segment ⊕ ellipse, tested equal to the full hull.
- **The record:** `fit_kells.py --pen` chooses the pen; `nib.pen_model` records it in the
  fit. The eval, the renderer and the overlay use the fit's own pen. Old fits have no
  record and are drawn with the segment, which is what they were fitted with.
- **fit22's shapes, no refit, scored with each pen:** placed mean 0.6956 under both;
  composed 0.5591 (segment) against 0.5596 (ellipse); 68 test words better, 61 worse. The
  pens differ by about 0.7 px on hairlines (0.35 px at the fit's half resolution), so
  overlap cannot judge them.
- **Width judges them** (`calibration/kells/pen_widths.py`). The ink of the training word
  boxes and the fitted letters drawn at full resolution with each pen are read by the
  instrument's sampler. Directions are rotated so the page pen sits at 16°:

  | source | pages | angle read | W (nibs) | floor (nibs) |
  |---|---|---|---|---|
  | ink | 8v, 11r | 15.5° | 0.99 | 0.172 |
  | segment pen | 8v, 11r | 18.0° | 0.99 | 0.304 |
  | elliptical pen | 8v, 11r | 16.0° | 1.00 | 0.222 |
  | ink | 9r, 9v, 10r, 10v | 15.5° | 0.99 | 0.167 |
  | segment pen | 9r, 9v, 10r, 10v | 18.0° | 0.98 | 0.326 |
  | elliptical pen | 9r, 9v, 10r, 10v | 16.0° | 0.98 | 0.258 |

  - **The segment pen** nearly doubles the ink's hairline floor and moves the angle the
    instrument reads by 2.5°.
  - **The ellipse** reads the page angle and halves the floor's excess. Mean widths in
    bands 10–60° off the nib edge are nearer the ink in every band.
  - **The rest of the floor gap** (0.05–0.09 nib widths) is not explained. A sharp binary
    drawing is read against blurred, thresholded ink; how much of the gap that accounts
    for is not separated.
- **fit23:** refitted with `--pen ellipse` (same words and settings), because fit22's
  skeletons were placed under the heavier pen.

  | fit, pen | placed 8v/9r/9v/10r/10v/11r | composed |
  |---|---|---|
  | fit22, segment | 0.687/0.698/0.695/0.681/0.694/0.721 | 0.555/0.569/0.577/0.565/0.557/0.532 |
  | fit23, ellipse | 0.690/0.705/0.693/0.681/0.697/0.722 | 0.549/0.571/0.570/0.562/0.555/0.529 |

  - **Placed** (shape) improves: test +0.0020 per word (se 0.0011; 72 words better, 61
    worse), train +0.0051 (se 0.0011; 125 better, 47 worse).
  - **Composed** (shape and spacing) falls on the test words, −0.0030 per word (se 0.0012;
    55 better, 77 worse), and rises on the train words, +0.0025 (se 0.0012; 87 better, 83
    worse).
  - **The composed loss is in the spacing, not the shapes or the pen.**
    - fit23's shapes drawn with the segment pen compose the same (mean 0.5558 against 0.5559),
      so a heavier pen does not hide spacing error.
    - The per-word changes in placed and composed correlate at only 0.14.
    - The unfitted starting shapes already compose 0.002 worse under the ellipse (0.4763
      against 0.4785). They differ only in the advances measured from their training
      placements.
    - The spread of training gaps is the same under both pens (weighted MAD 0.287 against
      0.283 nib widths).
    - What changes is the medians of a few advances: R −0.09, e +0.08, d −0.07, m −0.06; the
      rare $, g and x by 0.2. The advance model (one median gap per letter, no pairs) is the
      weak part under either pen.
  - **Pen angle:** composed is best at 16° on 8v, 9r and 11r, at 11° on 10r, at 21° on 9v and
    10v; all within 0.002 of 16° except 9v (0.0009 above). The optimum is flat, as in fit21.
  - **Checks:**
    - No word has its letters out of writing order, and none is at the vertical clamp.
    - The sd of the word offsets is 0.12–0.17 nib widths per page (fit22 0.10–0.18).
    - n, Et, uncial d and upright d overlays with the elliptical ink are on the leaf.
  - **Widths of fit23's own shapes:** the elliptical pen reads 16.0°, floor 0.222 (8v, 11r)
    and 0.243 (9r–10v). The same shapes with the segment pen read 18.5°/0.298 and
    18.0°/0.322, against the ink's 15.5°/0.17.
  - **Installed** (`data/hands/kells_8v_majuscule.json`, replacing fit22; the `ductus_note`
    kept). The choice was the user's, on the evidence above:
    - The widths are direct evidence about the pen.
    - The one score that fell comes from the spacing model, which is the same under both pens.
  - **After installing:**
    - The installed file rescores as fit23 (placed and composed within 0.0002 per page).
    - The n overlay from it is identical to fit23's.
    - The specimens (`kells_8v`, `kells_et`) are redrawn.
  - **One pen per fit, everywhere:** `fit_8v.glyphs_from_fit` sets the drawing pen from the
    fit's `nib.pen_model`, the segment when there is none. So `weight_map`, `bar_profile` and
    `et_instances` now draw a fit with its own pen; they had drawn with the module default.
    New fits default to the ellipse. Tests check both.
  - **Open:** the spacing model (one median gap per letter) is the weak part of composed. A
    better one is to be judged on the training lines, one page held out at a time, not
    on the test words.
