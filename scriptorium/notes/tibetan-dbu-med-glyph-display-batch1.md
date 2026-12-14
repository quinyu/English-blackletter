# Tibetan dbu med glyph display, batch 1 (specimen images 4–8)

The display is signed by its maker as "ten years a Tibetan monk". The user
sent it as entertaining and asked me to find the gaps. The images are of
unknown licence, so they are **not committed**. The measuring scripts are in
`calibration/specimen/` (set `SPECIMEN_DIR` to the folder holding `4.png`…`8.png`;
they need numpy, Pillow and scipy).

Measure-only: nothing here was rendered or imitated.

## What the display is

Most rows show one consonant four times, once with each vowel sign (i, u, e, o),
and these groups of four run along the line. A group of four is set with a
constant pitch: within a group the pitch varies by 1–2 px, and it changes from
one group to the next. In other words, the advance belongs to the consonant and
the vowel signs add none. That is how a font behaves.

## Findings (with evidence)

1. **It is typeset, not written.**
   - The bodies of the i, e and o forms in each group are pixel copies:
     median IoU 1.000 over 73 groups (`spec_twins.py`). In 45 of 73 groups the
     e and o bodies are bit-identical with no shift at all.
   - The handwritten control (MS 1057/29) gave 0 % twins; the typeset Tibetan
     pages gave 59–84 %.
   - The u form has its own body (median IoU 0.89 against the others).

2. **The gaps are literal.** The right-hand stem of every letter that has one is
   a separate piece, not joined to the body.
   - Found as a separate piece in 226 of the 301 bodies. The 75 without one
     include stemless letters such as nga, which correctly have none.
   - 224 of these stems are the *same bitmap*: 43 × 8 px, tapered to a point at
     both ends, leaning 1.6° (`spec_bars.py`). The other 3 are overlapped by marks.
   - Between stem and body there is always white: 1–5 px at its narrowest
     (1 px: 22 times; 2: 77; 3: 101; 4: 17; 5: 9).
   - A pen stroke laid against a body overlaps it in ink. It does not stop
     1–3 px short, every time, with the same stem.

3. **The vowel signs ignore their neighbours.**
   - Each sign is one fixed shape at one fixed offset, whatever the letter's width.
   - The i sign (gigu) starts about one full advance to the left of its letter.
   - The u sign (zhabkyu) is a long swash that runs left, under the previous
     letter, and often crosses that letter's stem.
   - In 23 rows, 42 ink pieces join two or more different letters (`spec_coll.py`).
   - 36 of 190 pieces above the letters are wider than 3 advances, because the
     e and o signs of one group run into the i sign of the next group and merge
     with it.
   - Under nga, which has no stem, the u swash floats free, attached to nothing.

4. **Marks pile up when there are two below.** In rows 6.0, 8.0 (glyphs 5–8)
   and 8.5, every letter carries a sweep below as well as the u swash. They stack
   into two or three parallel layers of scales across the whole row. A scribe
   would shorten or reshape one of them; this display draws both, unchanged.

5. **The numerals are uneven.**
   - The zero is about 40 % heavier than the other digits: its stroke is
     10.0 px against 6.3–8.2 px for the rest (row 4.2).
   - 8 and 9 touch each other.

6. **Loose ends in the inventory.**
   - Row 8.0 ends with two glyphs that carry no vowel sign at all: an
     incomplete group.
   - No consonant is ever shown bare, with its inherent a, so the base
     letterforms are never on display by themselves.
   - The two test rows at the top of image 4 pile i signs on top of each other
     at the left margin.

## Inventory

The rows 4.3, 4.4, 5.0–5.5 hold 4+4+4+4+4+4+4+2 = 30 groups. That is the order
and count of the 30 Tibetan consonants (ka … a). There is also some internal
evidence for that reading: the tsa row repeats the ca row with a tick added, as
the alphabet does. So the base set appears complete.

Letter identifications are mine and **uncertain**: I do not read this cursive
reliably. The rows in images 6–8 (stacked and extended forms) are left
unidentified.

## Not claimed

- Nothing here says anything about the maker's life or vows. "Typeset" is a
  finding about the display, not about the person.
- I did not judge the letterforms as calligraphy.
