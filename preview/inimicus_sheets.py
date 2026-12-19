from PIL import Image, ImageDraw
import inimicus as m, letters
H = letters.Hand()

def row(tiles, gap=16):
    s = Image.new("RGB", (sum(t.width for t in tiles) + gap * (len(tiles) - 1), max(t.height for t in tiles)), "white")
    x = 0
    for t in tiles:
        s.paste(t, (x, 0)); x += t.width
        if x < s.width:
            ImageDraw.Draw(s).line((x + gap // 2, 0, x + gap // 2, s.height), fill=(210, 210, 210), width=2)
        x += gap
    return s

TITTLES = [
    ("now: the thick flag", m.Tittle(kind="flag")),
    ("1  nib turned, straight", m.Tittle(kind="straight")),
    ("2  nib turned, on its corner", m.Tittle(kind="straight", contact=0.5, slide=0.3, dy=1.0)),
    ("3  at speed, on its corner", m.Tittle(kind="arched", start=50, sweep=60, radius=1.0, contact=0.5, dx=0.1, dy=1.0)),
    ("4  at speed, the whole edge", m.Tittle(kind="arched", start=55, sweep=65, radius=1.0, dx=0.1)),
    ("5  not written", m.Tittle(kind=None)),
]
HOOKS = [("hook 60°", 60), ("hook 90°", 90), ("hook 120°", 120)]
USES = [("ʒ angular (ezh)", m.Us(upper="angular", waist_x=0.0)), ("ʒ round (a lowered 3)", m.Us())]

if __name__ == "__main__":
    tiles = []
    for lab, t in TITTLES:
        im = m.render("t_tile", "in", H, m.alphabet(tittle=t), 4.0, pad=0.3)[0]
        tiles.append(m.labelled(im.crop((0, 0, im.width, 330)), lab))
    m.stack([row(tiles[:3]), row(tiles[3:])], "sheet_tittles.png")

    tiles = [m.labelled(m.render("c_tile", "c", H, m.alphabet(hook=m.CCap(hook=d)), 4.0, pad=0.3)[0], lab) for lab, d in HOOKS]
    row(tiles).save("sheet_c.png")

    tiles = [m.labelled(m.render("u_tile", "cʒ", H, m.alphabet(us=u), 4.0, pad=0.3)[0], lab) for lab, u in USES]
    row(tiles).save("sheet_us.png")

    rows = []
    for lab, u in USES:
        im, n = m.render("word", "inimicʒ", H, m.alphabet(us=u), 2.0)
        rows.append(m.labelled(im, f"tittle 1, hook 90°, {lab}"))
        print(lab, n, "loops")
    m.stack(rows, "sheet_word.png")
