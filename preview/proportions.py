import numpy as np
from dataclasses import replace
from PIL import Image
import musica as M, inimicus as I, letters, fit as F
OLD = letters.Hand()
NEW = replace(OLD, x_height=3.4, counter=0.9, bearing=0.45, ascender=1.25, descender=1.25)
SC = 4.5                                     # px per unit: the photo's nib (30 px) at 3x
ms = Image.open("user_img_2.png").convert("RGB")
ms = ms.resize((ms.width * 3, ms.height * 3), Image.LANCZOS)
rows = [I.labelled(ms, "the manuscript (nib 30 px, shown at 3x)")]
for lab, h in (("ours now: x-height 5, counter 1.0, ascender 2.5", OLD),
               ("adjusted: x-height 3.4, counter 0.9, ascender 1.25", NEW)):
    im, n = M.render_lines("prop_tmp", ["ſacrum"], h, M.alphabet(), SC, guides=True, pad=0.4)
    rows.append(I.labelled(im, lab + " (same nib, same scale)"))
I.stack(rows, "proportions_sacrum.png")
rows = []
for lab, h in (("now", OLD), ("adjusted", NEW)):
    im, n = I.render("prop_tmp2", "n m i t u h l b d p q plumb quid", h, letters.ALPHABET, 2.0)
    rows.append(I.labelled(im, lab))
I.stack(rows, "proportions_alphabet.png")
