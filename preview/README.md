# Preview code

The working code behind the previews: letters copied from the manuscript and tried on
the page before anything goes into `letters.py`, the fits against the manuscript's
photographs, and the brute-force checks. None of it is part of the engine. It builds on
`pen.py` and `letters.py` in the folder above, and finds them by itself.

## Running it

Run each script from inside this folder: it reads and writes its files here.

- **Python packages:** Pillow and numpy.
- **Chrome:** the sheets are drawn by headless Chrome, called as `google-chrome`.
- **The photographs:** the fits and the comparison sheets read the user's images of the
  Textura manuscript, kept in this folder:

| File | What it shows | Size (px) |
|---|---|---|
| `user_img_2.png` | the word "ſacrum": the exemplar for the forged letters and the proportions | 567 × 175 |
| `user_img_3.png` | segment 3: "et dare in templū thesau- / rarium operū ſacrum" | 1761 × 395 |
| `user_img_4.png` | segment 4: "[ar]genta mnas quīq(ue) mi- / lia. et ſtolas ſacerdota- / les centum. Et inhabi-" | 1770 × 592 |

Everything else the scripts write here (images, sheets, SVGs) is ignored by git.

## The letters

- `musica.py`: the preview alphabet. It holds:
  - the ſ, a, c and r forged after "ſacrum";
  - the c's cap that stops short of the next letter's stem (`CTop`, `stop`);
  - the e, the c's back and head with a tongue (`ETongue`), fitted to "et";
    `contextual` picks its form: the cap runs on into a following stem, and stops
    at the edge of its own room (written ė) before a letter with none;
  - the o, a hexagon two columns wide (`OLeft`, `ORoof`, `OFoot`), its peak level
    with the minims' heads;
  - the p's bite: before a p or an o, `contextual` writes the biting p (ṗ), whose right
    upright, head and all, is the next letter's left (`Biting`). The o it bites (ǒ)
    keeps its own roof, run down from that head (`OBittenRoof`), and its own bottom.
    The heads along the top and the points along the bottom stay one pitch apart;
  - an improvised capital M and a comma.

  `alphabet()` returns `letters.ALPHABET` with these added, and `render_lines` draws
  lines of text.
- `inimicus.py`: the i's tittle, the c with its hook, the -us sign (ʒ), and the drawing
  helpers (`render`, `labelled`, `stack`) the sheets use.
- `inimicus_sheets.py`: the sheets of the variants for "inimicus".

## The fits

Each fit draws our outline in the photograph's pixels and scores how well the two
overlap.

- `fit.py`: the machinery:
  - `raster` draws our outline in the photograph's pixels;
  - the score is the overlap of ink, in a window;
  - `nelder_mead` searches for the best parameters.

  It fits against "ſacrum".
- `fit_run.py`: the fits of the forged letters. Their results are `fit_a.json`,
  `fit_c.json`, `fit_r.json` and `fit_s.json`.
- `fit_stop.py`: the c's head and cap refitted with its end tied to the next column:
  - `python3 fit_stop.py A` or `B`;
  - the results are `fitstop_A.json` (overlap 0.817) and `fitstop_B.json` (0.818).
- `fit3.py`: scoring against segment 3.
- `e_fit.py`: the e's head (the cap's end, its angle, where the tongue lands) fitted
  to "et" in segment 4. Overlap 0.777 for the first draft, 0.823 fitted (`e_fit.json`),
  0.822 for the rounded values committed (`python3 e_fit.py check`).
- `p_fit.py`: the p's floor (`Floor` in `letters.py`) fitted to the p's of "templū"
  and "operū" in segment 3: its height and level run, the spur held at 0.3 nib widths.
  Overlap 0.819 fitted (`p_fit.json`) and for the rounded values committed
  (`python3 p_fit.py check`).
- `o_fit.py`: the o fitted to "operū" (segment 3) and "ſtolas" (segment 4), its peak
  held level with the minims' heads. Fitted freely, the peak rose 0.4 nib widths above
  them (overlap 0.840). Held level: overlap 0.811 (`o_fit.json`). `python3 o_fit.py
  check`, which searches the placement further, scores the rounded values committed
  0.818.
- `tbar.py`, `tbar_fit.py`: the t's bar as first fitted to "et", "te" and "th"
  (`tbar_fit_*.json`). It is superseded by `Bar` in `letters.py`.
- `hook_fit.py`, `hook_fit2.py`: the word-final hook fitted to three t's: "et" in
  segment 3, "et" and "Et" in segment 4.
  - Results: `hook_fit.json` and `hook_fit2.json`.
  - The overlap score could not tell a short hook from none, so the committed hook was
    measured on the photographs instead.
  - Importing `hook_fit` runs its fit.
- `measure.py`: stem widths, stem centres and heights, measured on an ink image the
  same way as on the manuscript.
- `proportions.py`, `overlay.py`: our "ſacrum" laid over the photograph at its scale.

## The checks

- `verify.py`, `word_check.py`, `piece_check.py`, `twist_check.py`: brute force. Each
  renders the exact outline in Chrome and compares it, pixel by pixel, with the ink
  computed directly from the nib's path. They report the pixels that differ, the ink found off the
  edge, and the number of loops.
- `pathof.py`: prints a hash of the outlines of some words, so two copies of the engine
  can be compared:

  ```
  python3 pathof.py <folder of letters.py> "nihil plumb"
  ```

## The latest sheets

- `t_vs_ms.py`: the manuscript's t's above ours, at the manuscript's scale.
- `t_joins.py`: the t's bar joined into every kind of letter, and hooked at a word's
  end.
- `cap_context.py`, `cap_sheet.py`: the c's cap, fits A and B, side by side and in
  context. Neither is chosen yet.
