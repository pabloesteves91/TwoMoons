"""Notenschilder der Slabs als ein Bild: Reihe 0 = Rückseite ohne Note, 1–10 = BSA-Note, 11 = Black Label (von unten nach oben).

    python Vorlagen/blender/slab_labels.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Art")
FONT = os.path.join(ROOT, "UI", "Resources", "Fonts", "LiberationSans-Bold.ttf")
W, H, ROWS = 340, 100, 12
GOLD, WHITE, DARK = (255, 199, 64), (250, 247, 240), (36, 32, 44)


def font(size):
    return ImageFont.truetype(FONT, size)


def label(row):
    black = row == 11
    colour = (90, 102, 128) if row < 8 else (204, 48, 48) if row < 10 else (222, 158, 28)
    im = Image.new("RGB", (W, H), DARK if black else WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=GOLD if black else colour, width=7)
    ink = GOLD if black else DARK
    d.text((22, 36), "BSA", font=font(40), fill=ink, anchor="lm")
    if row == 0:
        d.text((W - 24, 36), "GRADING", font=font(30), fill=ink, anchor="rm")
    else:
        d.rectangle((W - 112, 0, W, H), fill=GOLD if black else colour)
        d.text((W - 56, 50), str(min(row, 10)), font=font(76), fill=DARK if black else WHITE, anchor="mm")
    if black:
        d.text((22, 74), "BLACK LABEL", font=font(27), fill=GOLD, anchor="lm")
        return im
    # Strichcode
    x, right = 22, W - (24 if row == 0 else 130)
    for i in range(200):
        width = 2 + (i * 7 + row * 5) % 4
        if x + width > right:
            break
        d.rectangle((x, 62, x + width - 1, 82), fill=ink)
        x += width + 2 + (i * 5 + row * 3) % 4
    return im


sheet = Image.new("RGB", (W, H * ROWS))
for r in range(ROWS):
    sheet.paste(label(r), (0, H * (ROWS - 1 - r)))
sheet.save(os.path.join(ROOT, "Models", "Resources", "Models", "slabLabels.png"))
