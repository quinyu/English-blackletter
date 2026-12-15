"""Leaf -> folio map for the archive.org item `book-of-kells` (TCD 2024 digitisation of
the 1990 Faksimile Verlag photographs), 682 images.

Leaf 0000 is a modern title card. Leaves 0003 and 0004 are byte-identical (fol. 2r twice).
The foliation has a starred leaf 36* (36*r, 36*v), read off the label strips of leaves
0074-0075, so the 680 manuscript images cover 1r-339v plus 36*.
Checked against label strips (leaves 0001-0005, 0068-0084) and against landmarks
(27v, 28v, 29r, 32v, 33r, 34r, 40v, 114r, 124r, 127v, 129v, 130r, 188r, 202v, 291v, 292r).
"""
import json, sys

def folio_sequence():
    seq = []
    for f in range(1, 340):
        seq += [f"{f}r", f"{f}v"]
        if f == 36:
            seq += ["36*r", "36*v"]
    return seq

def leaf_map():
    seq = folio_sequence()
    out = {0: "title card (modern)"}
    i = 0
    for leaf in range(1, 682):
        if leaf == 4:
            out[leaf] = "2r (duplicate of leaf 0003)"
            continue
        out[leaf] = seq[i]; i += 1
    assert i == len(seq), (i, len(seq))
    return out

if __name__ == "__main__":
    m = leaf_map()
    json.dump({f"{k:04d}": v for k, v in m.items()}, open(sys.argv[1], "w"), indent=0)
    for k in (1, 3, 4, 5, 15, 55, 68, 74, 75, 76, 83, 230, 262, 378, 407, 585, 586, 681):
        print(f"{k:04d}", m[k])
