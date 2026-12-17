import musica as M, inimicus as I, letters
hand = letters.Hand()
SC = 3.0
a = M.alphabet()
rows = []
for lab, text in (("joined within the word", "ti tn tu tr tt ta tc"),
                  ("joined into round and tall letters", "td tq th tl tb tp"),
                  ("at a word's end: the small hook", "ut it mit")):
    im, n = I.render("tj_tmp", text, hand, a, SC)
    rows.append(I.labelled(im, lab))
I.stack(rows, "t_joins.png")
