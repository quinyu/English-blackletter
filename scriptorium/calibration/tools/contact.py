"""usage: python -I contact.py THUMBDIR OUTDIR  -> sheets of 40 numbered pages (8x5)"""
import sys, pathlib
from PIL import Image, ImageDraw
src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True)
files = sorted(src.glob("p*.jpg"))
W, H, COLS, ROWS = 200, 250, 8, 5
for s in range(0, len(files), COLS * ROWS):
    sheet = Image.new("RGB", (COLS * W, ROWS * (H + 18)), (40, 40, 40)); d = ImageDraw.Draw(sheet)
    for i, f in enumerate(files[s:s + COLS * ROWS]):
        im = Image.open(f).convert("RGB"); im.thumbnail((W - 6, H - 6))
        x, y = (i % COLS) * W, (i // COLS) * (H + 18)
        sheet.paste(im, (x + 3, y + 3)); d.text((x + 6, y + H), f.stem[1:].lstrip("0"), fill=(255, 220, 0))
    sheet.save(out / f"sheet_{s + 1:03d}.jpg", quality=85)
print("sheets:", len(list(out.glob("*.jpg"))))
