"""Druckbilder der Booster-Packs fürs 3D-Öffnen: Motiv in 3D gerendert, Hintergrund und Schrift gezeichnet.

    python Vorlagen/blender/packs.py [packMonstera packSpellforge packSoulClash]     (braucht bpy und Pillow)

Ergebnis: Assets/Art/Packs/Resources/Packs/<name>.png. Seitenverhältnis wie PackMesh (0,96 × 1,5), gerissen wird
bei PackMesh.TearY, darüber liegt nur die Kopfleiste.
"""
import math
import os
import random
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import kit  # noqa: E402
import portraits  # noqa: E402
from models import crescent, star  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

OUT = os.path.join(HERE, "..", "..", "Assets", "Art", "Packs", "Resources", "Packs")
W, H = 640, 1000
BIG = 2  # doppelt so groß zeichnen, dann verkleinern
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
CRIMP = 60 * BIG  # Schweißnaht, wie PackMesh.Crimp


def monster(m):
    m.ball((0, 0, 0.62), 0.5, "green", scale=(1, 0.8, 0.95), detail=3)
    m.ball((0, -0.26, 0.5), 0.33, "greenLight", scale=(1, 0.6, 0.9), detail=3)
    for x in (-1, 1):
        m.cyl((x * 0.27, 0, 1.13), 0.11, 0.36, "yellow", top=0.004, bevel=0, rot=(0, x * 22, 0))
        m.ball((x * 0.17, -0.36, 0.79), 0.125, "white", detail=3)
        m.ball((x * 0.16, -0.465, 0.79), 0.06, "black", detail=2)
        m.ball((x * 0.5, -0.12, 0.56), 0.14, "green", scale=(1, 0.8, 1.2), detail=2)
        m.ball((x * 0.24, -0.14, 0.13), 0.17, "greenDark", scale=(1, 1.3, 0.7), detail=2)
        m.cyl((x * 0.09, -0.475, 0.545), 0.035, 0.09, "white", top=0.004, bevel=0, rot=(180, 0, 0))
    m.box((0, -0.45, 0.6), (0.34, 0.06, 0.035), "black", bevel=0.015)


def wizard(m):
    m.prism((0.02, 0, 0.66), crescent(0, 0, 0.56), 0.2, "yellow")
    m.cyl((0.06, -0.24, 0.5), 0.04, 1.15, "woodDark", rot=(0, 28, 0), sides=10)
    m.ball((0.35, -0.24, 1.05), 0.17, "blueLight", detail=1)
    m.prism((-0.32, -0.26, 0.4), star(0, 0, 0.15), 0.07, "white", bevel=0.01)
    m.prism((0.42, -0.2, 0.52), star(0, 0, 0.1), 0.06, "pink", bevel=0.01)
    m.prism((-0.05, -0.2, 1.12), star(0, 0, 0.09), 0.06, "blueLight", bevel=0.01)


def swords(m):
    flame = [(-0.42, 0.25), (-0.2, 0.02), (0.2, 0.02), (0.42, 0.25), (0.45, 0.62), (0.27, 0.5), (0.12, 1.25), (-0.14, 0.72), (-0.36, 0.95)]
    m.prism((0, 0.16, 0), flame, 0.16, "orange", bevel=0.03)
    m.prism((0, 0.05, 0.03), [(x * 0.6, z * 0.62) for x, z in flame], 0.12, "yellow", bevel=0.02)
    for s in (-1, 1):
        a = math.radians(38 * s)
        def at(d):
            return (math.sin(a) * d, -0.16 - 0.05 * s, 0.6 + math.cos(a) * d)
        rot = (0, 38 * s, 0)
        m.prism(at(0), [(-0.065, -0.26), (0.065, -0.26), (0.065, 0.56), (0, 0.74), (-0.065, 0.56)], 0.05, "metal", rot=rot, bevel=0.015)
        m.box(at(-0.28), (0.36, 0.09, 0.07), "gold", rot=rot, bevel=0.02)
        m.cyl(at(-0.42), 0.04, 0.24, "blueDark", rot=rot, sides=10)
        m.ball(at(-0.56), 0.065, "gold", detail=2)


COVERS = {
    # Motiv, Schrift, Farben: Rand, Mitte, Strahlen, Leiste
    "packMonstera": (monster, "MONSTERA", (18, 92, 62), (126, 214, 110), (196, 240, 140), (12, 66, 48)),
    "packSpellforge": (wizard, "SPELLFORGE", (52, 26, 120), (150, 96, 230), (196, 160, 255), (34, 16, 84)),
    "packSoulClash": (swords, "SOUL CLASH", (120, 18, 26), (244, 96, 50), (255, 176, 90), (80, 10, 20)),
}


def motif(build):
    kit.reset()
    model = kit.Model("motiv")
    build(model)
    model.build()
    scene = portraits.stage()
    scene.cycles.samples = 48
    scene.render.resolution_x = scene.render.resolution_y = 560 * BIG
    camera = scene.camera
    camera.data.ortho_scale = 1.5
    camera.location, camera.rotation_euler = (0, -8, 1.35), (math.radians(85), 0, 0)
    path = os.path.join(tempfile.mkdtemp(), "motiv.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return Image.open(path).convert("RGBA")


def fitted(text, width, size):
    while ImageFont.truetype(FONT, size).getlength(text) > width:
        size -= 2
    return ImageFont.truetype(FONT, size)


def cover(name):
    build, title, rim, middle, ray, bar = COVERS[name]
    w, h = W * BIG, H * BIG
    cx, cy = w // 2, int(h * 0.56)
    # Farbverlauf von der Mitte zum Rand, darauf Strahlen
    glow = Image.new("L", (w // 8, h // 8))
    glow.putdata([max(0, int(255 * (1 - math.hypot((x * 8 - cx) / (w * 0.75), (y * 8 - cy) / (h * 0.5))))) for y in range(h // 8) for x in range(w // 8)])
    glow = glow.resize((w, h), Image.BICUBIC)
    image = Image.composite(Image.new("RGB", (w, h), middle), Image.new("RGB", (w, h), rim), glow)
    rays = Image.new("L", (w, h))
    pen = ImageDraw.Draw(rays)
    for i in range(18):
        a, b = math.radians(i * 20 - 4), math.radians(i * 20 + 5)
        pen.polygon([(cx, cy), (cx + math.cos(a) * h, cy + math.sin(a) * h), (cx + math.cos(b) * h, cy + math.sin(b) * h)], fill=110)
    image.paste(Image.new("RGB", (w, h), ray), mask=rays)
    rng = random.Random(name)
    pen = ImageDraw.Draw(image)
    for _ in range(26):
        x, y, r = rng.randrange(w), rng.randrange(int(h * 0.3), int(h * 0.85)), rng.randrange(4, 13) * BIG // 2
        pen.polygon([(x, y - r * 2), (x + r // 2, y - r // 2), (x + r * 2, y), (x + r // 2, y + r // 2), (x, y + r * 2), (x - r // 2, y + r // 2), (x - r * 2, y), (x - r // 2, y - r // 2)], fill=(255, 250, 225))

    # Motiv mit weichem Schatten
    art = motif(build)
    at = (cx - art.width // 2, cy - art.height // 2 + 10 * BIG)
    shade = art.getchannel("A").filter(ImageFilter.GaussianBlur(14 * BIG)).point(lambda v: v * 0.55)
    image.paste(Image.new("RGB", art.size, bar), (at[0], at[1] + 14 * BIG), shade)
    image.paste(art, at, art)

    # Kopfleiste (wird abgerissen), Schriftzug, Fußleiste
    pen = ImageDraw.Draw(image)
    pen.rectangle((0, 0, w, 122 * BIG), fill=bar)
    pen.rectangle((0, 122 * BIG, w, 127 * BIG), fill=(255, 200, 70))
    small = ImageFont.truetype(FONT, 25 * BIG)
    pen.text((cx, 92 * BIG), "TRADING CARD GAME", font=small, fill=(255, 214, 110), anchor="mm")
    font = fitted(title, w * 0.84, 124 * BIG)
    y = 212 * BIG
    pen.text((cx, y + 7 * BIG), title, font=font, fill=bar, anchor="mm", stroke_width=11 * BIG, stroke_fill=bar)
    pen.text((cx, y), title, font=font, fill=(255, 226, 96), anchor="mm", stroke_width=6 * BIG, stroke_fill=bar)
    pen.rounded_rectangle((cx - 150 * BIG, 846 * BIG, cx + 150 * BIG, 904 * BIG), 29 * BIG, fill=bar, outline=(255, 200, 70), width=4 * BIG)
    pen.text((cx, 875 * BIG), "10 KARTEN", font=ImageFont.truetype(FONT, 31 * BIG), fill=(255, 245, 220), anchor="mm")

    # Geriffelte Schweißnähte in Silber
    for top in (0, h - CRIMP):
        for x in range(0, w, 10 * BIG):
            pen.rectangle((x, top, x + 5 * BIG, top + CRIMP), fill=(206, 210, 222))
            pen.rectangle((x + 5 * BIG, top, x + 10 * BIG, top + CRIMP), fill=(158, 163, 180))
    os.makedirs(OUT, exist_ok=True)
    image.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))


if __name__ == "__main__":
    for each in sys.argv[1:] or COVERS:
        cover(each)
        print("fertig:", each)
