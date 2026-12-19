import json
import musica as M, inimicus as I, letters
from fit_stop import c_letter, STEM
from PIL import Image
hand = letters.Hand()
fits = {}
for k in ("A", "B"):
    fits.update(json.load(open(f"fitstop_{k}.json")))
ms = Image.open("user_img_2.png").convert("RGB")
ms = ms.resize((ms.width * 2, ms.height * 2), Image.LANCZOS)
rows = [I.labelled(ms, "the manuscript")]
for lab, c in (("now", M.alphabet()["c"]),
               ("A: the cap stops at the r's left edge", c_letter(fits["A"], -STEM)),
               ("B: the cap ends inside the r's stem", c_letter(fits["B"], STEM))):
    a = M.piece_alphabet()
    a["c"] = c
    a["ϲ"] = M.c_letter(free=True, stop=-STEM)
    im, n = M.render_lines("ctx_tmp", ["ſacrum", "ſacra,"], hand, a, 3.0, lead=8.5, fence=False)
    rows.append(I.labelled(im, lab))
I.stack(rows, "cap_context.png")
