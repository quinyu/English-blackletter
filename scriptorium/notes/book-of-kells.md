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

The page metrics in `calibration/manuscript_metrics.py` were validated on
Textura. Two of them **do not carry over** to insular majuscule:

- the nib-angle search only looks between 15° and 65°, while this hand uses a
  much flatter pen;
- the stem filter assumes narrow upright minims.

They stay unused here until they have been validated on a synthetic majuscule
page. The line projection does not depend on the script, so it is used, and
checked each time against an overlay.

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
