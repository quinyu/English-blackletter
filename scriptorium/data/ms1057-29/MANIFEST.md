# Rosenbach MS 1057/29: what was measured, and how to get it back

The scan images are **not** in the repo, only the measurements made on them.
The book is on archive.org under the Public Domain Mark (item `ms_1057_029`),
so every image can be fetched again:

    calibration/tools/fetch.sh OUTDIR SCALE PAGE...

- `SCALE` 1 gives full resolution, 6030 × 7501 px.
- `SCALE` 8 gives thumbnails, 754 × 938 px.
- Leaf images are numbered 0000–0399.

| set | scale | pages |
|---|---|---|
| thumbs | 8 | all 400 (0000–0399) |
| full | 1 | 0027 0028 0032 0036 0064 0120 0160 0200 0236 0248 0300 0352 0366 0384 0386 0387 0388 0389 0390 0391 |
| test | 1 | 0013 (first full-resolution test) |

To remake the contact sheets (40 numbered pages each):

    python -I calibration/tools/contact.py THUMBDIR OUTDIR

## Files

- `bench/`: synthetic-page instrument sweeps (`calibration/instrument_check.py`),
  JSON plus console logs. This is the evidence behind the validation table in
  `notes/ms-1057-29.md`.
- `results/`: per-page and per-hand measurements (`manuscript_metrics.py`,
  `compare_hands.py`): `hands.json` is the first run, `hands2.json` the run after
  the instrument fixes, plus `all.json`, `gospels.json` and `p27.json`.
- `fetch-logs/`: download logs (page, bytes).

Not kept, because they can be regenerated from the code and the scans: debug
overlays, contact sheets and the 13 MB partial PDF download.
