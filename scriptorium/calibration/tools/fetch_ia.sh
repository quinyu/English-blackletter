#!/bin/bash
# Fetch single page images of an archive.org book item through the BookReader endpoint.
# usage: fetch_ia.sh SERVER ZIPPATH STEM ID OUTDIR SCALE PAGE...
#   SERVER   e.g. ia800800.us.archive.org
#   ZIPPATH  e.g. /26/items/book-of-kells/the-book-of-kells_jp2.zip
#   STEM     e.g. the-book-of-kells   (file = STEM_jp2/STEM_NNNN.jp2)
#   ID       archive.org identifier, e.g. book-of-kells
#   SCALE    1 = full resolution, 8 = 1/8
server=$1; zip=$2; stem=$3; id=$4; out=$5; scale=$6; shift 6
mkdir -p "$out"
for n in "$@"; do
  p=$(printf %04d "$n"); f="$out/p$p.jpg"
  [ -s "$f" ] && continue
  for try in 1 2 3; do
    curl -sS --fail --max-time 900 -o "$f.part" \
      "https://$server/BookReader/BookReaderImages.php?zip=$zip&file=${stem}_jp2/${stem}_$p.jp2&id=$id&scale=$scale&rotate=0" \
      && mv "$f.part" "$f" && break
    sleep $((try*5))
  done
  [ -s "$f" ] && echo "ok $n $(stat -c%s "$f")" || echo "FAIL $n"
done
