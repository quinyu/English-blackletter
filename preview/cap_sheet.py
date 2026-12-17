import json, sys
import musica as M, inimicus as I, letters
from fit_stop import c_letter, STEM
from fit_run import C_FIT, c_letter as c_old
from PIL import Image
hand = letters.Hand()
fits = {}
for k in ("A", "B"):
    fits.update(json.load(open(f"fitstop_{k}.json")))
rows = []
cases = [("now: the cap's end runs past the r's stem", c_old(C_FIT)),
         ("A: the cap's ink stops at the r stem's left edge (refitted)", c_letter(fits["A"], -STEM)),
         ("B: the cap runs into the r's stem and ends inside it, never past its right edge (refitted)", c_letter(fits["B"], STEM))]
for lab, c in cases:
    im, n = M.render_lines("cap_tmp", ["cra"], hand, M.alphabet(c=c), 6.0, fence=True, guides=True)
    rows.append(I.labelled(im, lab))
I.stack(rows, "cap_stop_sheet.png")
# the manuscript, the same letters, at about the same size
ms = Image.open("user_img_2.png").convert("RGB").crop((160, 20, 330, 175))
z = 6.0 * 20 / 30
ms = ms.resize((int(ms.width * z * 1.0), int(ms.height * z)), Image.LANCZOS)
I.labelled(ms, "the manuscript: c r a").save("cap_ms.png")

# the free c (before a): its tip stopped at the a's first stem's left edge
free_rows = []
for lab, kw in (("free c now: its tip runs over the a's first column", {}),
                ("free c: its tip stops at the a's left edge", {"stop": -STEM})):
    a = M.piece_alphabet()
    a["ϲ"] = M.c_letter(free=True, **kw)
    im, n = M.render_lines("cap_tmp", ["ϲa"], hand, a, 6.0, fence=True)
    free_rows.append(I.labelled(im, lab))
I.stack(free_rows, "free_c_sheet.png")
