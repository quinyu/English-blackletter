"""The manuscript's t's above, ours below, at the manuscript's scale (nib 30 px), then enlarged."""
from PIL import Image, ImageDraw
import musica as M, inimicus as I, letters
hand = letters.Hand()
a = M.alphabet()
s3 = Image.open('user_img_3.png').convert('RGB'); s4 = Image.open('user_img_4.png').convert('RGB')
PAIRS = [("\"centum\"", s4, (410, 385, 760, 565), "ntum"),
         ("\"[ar]genta\"", s4, (190, 25, 470, 200), "nta"),
         ("\"ſacerdota\"", s4, (1420, 195, 1620, 380), "ta"),
         ("\"thesau\"", s3, (1250, 5, 1430, 180), "th"),
         ("\"et\", \"et\", \"Et\": the word's end", None, None, "ut it"),
         ]
cols = []
for lab, src, box, text in PAIRS:
    ours, _ = I.render("tv_tmp", text, hand, a, 1.5, pad=0.4)
    if src is None:
        ms = [s3.crop((40, 5, 215, 180)), s4.crop((330, 205, 490, 380)), s4.crop((890, 385, 1115, 565))]
        w = sum(m.width for m in ms) + 8 * (len(ms) - 1)
        top = Image.new("RGB", (w, max(m.height for m in ms)), "white"); x = 0
        for m in ms: top.paste(m, (x, 0)); x += m.width + 8
    else:
        top = src.crop(box)
    w = max(top.width, ours.width)
    col = Image.new("RGB", (w, 30 + top.height + 10 + ours.height), "white")
    d = ImageDraw.Draw(col)
    d.text((4, 6), lab, fill=(200, 30, 30), font=I.FONT)
    col.paste(top, (0, 30)); col.paste(ours, (0, 30 + top.height + 10))
    cols.append(col)
W = sum(c.width for c in cols) + 30 * (len(cols) - 1); H = max(c.height for c in cols)
sheet = Image.new("RGB", (W, H), "white"); x = 0
for c in cols:
    sheet.paste(c, (x, 0)); x += c.width
    if c is not cols[-1]:
        ImageDraw.Draw(sheet).line((x + 14, 0, x + 14, H), fill=(210, 210, 210), width=2); x += 30
sheet = sheet.resize((int(W * 1.4), int(H * 1.4)), Image.LANCZOS)
sheet.save("t_vs_ms.png"); print(sheet.size)
