#!/bin/bash
# usage: fetch.sh OUTDIR SCALE PAGE...   (scale 1 = full res, 8 = 1/8)
out=$1; scale=$2; shift 2
for n in "$@"; do
  p=$(printf %04d "$n"); f="$out/p$p.jpg"
  [ -s "$f" ] && continue
  for try in 1 2 3; do
    curl -sS --fail --max-time 900 -o "$f.part" "https://ia800809.us.archive.org/BookReader/BookReaderImages.php?zip=/19/items/ms_1057_029/ms_1057_029_jp2.zip&file=ms_1057_029_jp2/ms_1057_029_$p.jp2&id=ms_1057_029&scale=$scale&rotate=0" && mv "$f.part" "$f" && break
    sleep $((try*5))
  done
  [ -s "$f" ] && echo "ok $n $(stat -c%s "$f")" || echo "FAIL $n"
done
