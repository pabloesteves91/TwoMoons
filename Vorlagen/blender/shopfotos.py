"""Produktfotos für den Computer im Spiel (UI/ComputerUI.cs): jedes Modell einzeln, durchsichtiger Hintergrund.

    python Vorlagen/blender/shopfotos.py [name ...]

Der Dateiname ist der SpriteKey der Ware oder des Möbels. EXTRA sind Bilder ohne eigenes Modell im Laden
(Kunstrasen, Ladenerweiterung und die Laden-Upgrades: "upgrade" + Name aus Core/Upgrades.cs).
"""
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
import models  # noqa: E402
import portraits  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

OUT = os.path.join(HERE, "..", "..", "Assets", "Art", "Shop", "Resources", "Shop")
GOODS = """packMonstera packSpellforge packSoulClash sleeves binder playmat soda energyDrink filament boardGame1 boardGame2 boardGame3
printSmall printMedium printLarge""".split()
FURNITURE = """shelf plant poster showcase accessoryStand rug wallClock table chair trashBin alarm fairyLights gameTable prizeCounter
tournamentBoard fridge couch tv console printer3d printShelf neonSign gradingStation beanBag premiumShowcase arcade trophyWall moonStatue
storageDoor""".split()
# Diese schaut man von vorne an, alles andere schräg.
FRONT = "poster wallClock alarm fairyLights tournamentBoard tv neonSign trophyWall storageDoor upgradeAirCon".split()
FLAT = ("rug", "turf", "playmat")


def turf(m):
    m.box((0, 0, 0.02), (1, 1, 0.04), "turf", bevel=0.01)
    for i in range(144):
        x, y = (i % 12 - 5.5) / 12.5 + (i * 0.618 % 1 - 0.5) * 0.05, (i // 12 - 5.5) / 12.5 + (i * 0.377 % 1 - 0.5) * 0.05
        m.box((x, y, 0.06), (0.03, 0.012, 0.06), ("greenLight", "green")[i % 2], bevel=0, rot=(12, 0, i * 47))


def extension(m):
    """Leerer Raum mit Pfeil nach rechts."""
    m.box((0, 0, 0.03), (2, 1.2, 0.06), "wood", bevel=0.01)
    m.box((0, 0.58, 0.5), (2, 0.06, 0.9), "wall", bevel=0.01)
    m.box((0, 0.58, 0.97), (2.02, 0.08, 0.06), "wallTrim", bevel=0.01)
    m.box((-0.97, 0, 0.5), (0.06, 1.2, 0.9), "wall", bevel=0.01)
    m.box((-0.15, 0.5, 0.5), (0.7, 0.05, 0.16), "gold", bevel=0.01)
    m.prism((0.4, 0.5, 0.5), [(-0.2, -0.22), (0.18, 0), (-0.2, 0.22)], 0.05, "gold")


def card_reader(m):
    m.box((0, 0, 0.5), (0.5, 0.14, 0.95), "black", bevel=0.05, rot=(-14, 0, 0))
    m.box((0, -0.03, 0.74), (0.4, 0.12, 0.26), "screen", bevel=0, rot=(-14, 0, 0))
    for i in range(12):
        m.box(((i % 3 - 1) * 0.13, -0.1 - i // 3 * 0.025, 0.5 - i // 3 * 0.1), (0.1, 0.08, 0.06), ("grey", "grey", "grey", "grey", "grey", "grey", "grey", "grey", "grey", "red", "yellow", "green")[i], bevel=0.01, rot=(-14, 0, 0))
    m.box((0.1, -0.2, 0.1), (0.34, 0.5, 0.02), "gold", bevel=0.005)


def camera(m):
    m.box((0, 0.3, 0.6), (0.3, 0.05, 0.3), "metal", bevel=0.02)
    m.tube([(0, 0.3, 0.6), (0, 0.1, 0.6), (0, 0.0, 0.48)], 0.04, "metalDark")
    m.box((0, -0.1, 0.4), (0.3, 0.62, 0.26), "white", bevel=0.05)
    m.cyl((0, -0.42, 0.4), 0.11, 0.06, "black", rot=(90, 0, 0))
    m.cyl((0, -0.46, 0.4), 0.06, 0.03, "blueDark", rot=(90, 0, 0))
    m.ball((0.1, -0.415, 0.48), 0.02, "signalRed")


def big_shelf(m):
    for x in (-0.47, 0.47):
        models.house.into(m, "furniture/bookcaseClosedWide", (x - 0.46, -0.235, 0), 180, (1.15, 1.88, 1.675), {"wood": "wood"})


def air_con(m):
    m.box((0, 0, 0.5), (1.2, 0.3, 0.38), "white", bevel=0.05)
    m.box((0, -0.14, 0.36), (1.04, 0.05, 0.06), "greyDark", bevel=0.01)
    m.box((0.42, -0.155, 0.58), (0.14, 0.01, 0.06), "screenGreen", bevel=0)
    for x in (-0.3, 0, 0.3):
        m.tube([(x, -0.2, 0.3), (x + 0.05, -0.2, 0.2), (x - 0.05, -0.2, 0.1), (x, -0.2, 0)], 0.02, "blueLight")


def shop_window(m):
    m.box((0, 0.1, 0.06), (1.7, 0.5, 0.12), "woodDark", bevel=0.02)
    for x in (-0.82, 0.82):
        m.box((x, 0, 0.62), (0.08, 0.1, 1.1), "woodDark", bevel=0.02)
    m.box((0, 0, 1.18), (1.72, 0.12, 0.1), "woodDark", bevel=0.02)
    for i in range(8):
        m.box((-0.76 + i * 0.217, -0.16, 1.2), (0.21, 0.42, 0.04), ("red", "white")[i % 2], bevel=0.01, rot=(22, 0, 0))
    m.box((0, 0.36, 0.62), (1.6, 0.03, 1.0), "purpleDark", bevel=0)
    for x, c in ((-0.5, "green"), (0, "purple"), (0.5, "red")):
        m.box((x, 0.1, 0.36), (0.3, 0.05, 0.46), c, bevel=0.02)
        m.box((x, 0.07, 0.38), (0.16, 0.02, 0.18), "gold", bevel=0.01)


EXTRA = {"turf": turf, "extension": extension, "upgradeCardReader": card_reader, "upgradeCamera": camera,
         "upgradeBigShelves": big_shelf, "upgradeAirCon": air_con, "upgradeShopWindow": shop_window}


def shoot(name):
    kit.reset()
    if name in EXTRA:
        model = kit.Model(name)
        EXTRA[name](model)
    else:
        model = models.MODELS[name]()
    objects = model.build()
    scene = portraits.stage()
    image = kit.write_palette(os.path.join(tempfile.mkdtemp(), "palette.png"))
    for key in ("Glow", "Glass"):
        tree = kit.materials()[key].node_tree
        texture = tree.nodes.new("ShaderNodeTexImage")
        texture.image, texture.interpolation = image, "Closest"
        shader = tree.nodes["Principled BSDF"].inputs
        tree.links.new(texture.outputs[0], shader["Base Color"])
        if key == "Glow":
            tree.links.new(texture.outputs[0], shader["Emission Color"])
            shader["Emission Strength"].default_value = 0.8
        else:
            shader["Alpha"].default_value = 0.2

    # Kamera schräg von vorne, das Modell füllt das Bild.
    yaw = 0 if name in FRONT else 152 if name == "couch" else -28  # die Couch schaut im Laden zum Fernseher
    tilt = 8 if name in FRONT else 50 if name in FLAT else 20
    turn = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(90 - tilt), 4, "X")
    bpy.context.view_layer.update()
    points = [turn.inverted() @ (o.matrix_world @ v.co) for o in objects for v in o.data.vertices]
    low = [min(p[i] for p in points) for i in range(3)]
    high = [max(p[i] for p in points) for i in range(3)]
    scene.camera.matrix_world = turn @ Matrix.Translation(Vector(((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, high[2] + 3)))
    scene.camera.data.ortho_scale = max(high[0] - low[0], high[1] - low[1]) * 1.04
    scene.render.threads_mode, scene.render.threads = "FIXED", 2
    scene.cycles.use_denoising = True
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in [a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".py")] or GOODS + FURNITURE + list(EXTRA):
        shoot(name)


if __name__ == "__main__":
    main()
