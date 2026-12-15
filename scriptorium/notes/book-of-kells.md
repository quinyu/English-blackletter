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
