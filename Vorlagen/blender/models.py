"""Alle TwoMoons-Modelle. Jede Funktion heißt wie die Datei im Spiel (Sprite-Name) und gibt ein Model zurück.

Vorderseite zeigt nach -Y (zur Kamera), Boden bei z = 0, ein Feld ist 1 breit.
"""
import math

import house
from kit import Model

MODELS = {}


def model(fn):
    MODELS[fn.__name__] = fn
    return fn


def ring(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def star(cx, cz, r, inner=0.45, points=5):
    out = []
    for i in range(points * 2):
        a = math.radians(90 + i * 180 / points)
        k = r if i % 2 == 0 else r * inner
        out.append((cx + k * math.cos(a), cz + k * math.sin(a)))
    return out


def crescent(cx, cz, r):
    outer = ring(cx, cz, r, 60, 300, 18)
    inner = ring(cx + r * 0.42, cz, r * 0.8, 292, 68, 14)
    return outer + inner[1:-1]


# ---------- Gebäude ----------

@model
def wall():
    m = Model("wall")
    # Alle Schichten gleich breit, damit zwischen den Feldern keine Fugen entstehen.
    for z0, z1, color in ((0, 0.14, "wallTrim"), (0.14, 0.7, "wallLow"), (0.7, 0.76, "wallTrim"), (0.76, 2.06, "wall"), (2.06, 2.16, "wallTop")):
        m.box((0, 0, (z0 + z1) / 2), (1.0, 1.0, z1 - z0), color, bevel=0)
    return m


@model
def wallLow():
    """Vordere Wand: niedrig, damit man in den Laden sieht (wie bei den Sims)."""
    m = Model("wallLow")
    m.box((0, 0, 0.06), (1.0, 0.6, 0.12), "wallTrim", bevel=0)
    m.box((0, 0, 0.22), (1.0, 0.6, 0.2), "wallLow", bevel=0)
    m.box((0, 0, 0.35), (1.0, 0.66, 0.06), "wallTop", bevel=0)
    return m


@model
def door():
    """Offener Durchgang mit Rahmen und Fußmatte; die Pfosten bleiben niedrig genug für den Blick nach innen."""
    m = Model("door")
    m.box((0, 0, 0.015), (0.84, 0.72, 0.03), "redDark", bevel=0.01)
    m.box((0, 0, 0.022), (0.7, 0.56, 0.03), "red", bevel=0.01)
    for x in (-0.47, 0.47):
        m.box((x, 0, 0.42), (0.1, 0.7, 0.84), "woodDark", bevel=0.02)
        m.ball((x, 0, 0.9), 0.075, "lamp")
    return m


@model
def sign():
    m = wallLow()
    m.name = "sign"
    m.parts = {"sign": m.parts["wallLow"]}
    m.pivots = {"sign": m.pivots["wallLow"]}
    m.current = "sign"
    m.cyl((-0.2, 0, 0.5), 0.018, 0.24, "woodDark", sides=8)
    m.cyl((0.2, 0, 0.5), 0.018, 0.24, "woodDark", sides=8)
    m.box((0, 0, 0.74), (0.66, 0.08, 0.32), "woodDark", bevel=0.03)
    m.box((0, -0.035, 0.74), (0.58, 0.04, 0.24), "gold", bevel=0.015)
    # Tür mit Pfeil: „hier öffnen“
    m.prism((0.02, -0.062, 0.74), [(-0.16, -0.03), (0.02, -0.03), (0.02, -0.08), (0.14, 0), (0.02, 0.08), (0.02, 0.03), (-0.16, 0.03)], 0.02, "woodRed")
    return m


@model
def signBoard():
    """Tafel fürs Logo (4,2 × 2 Felder); das Logo legt das Spiel davor."""
    m = Model("signBoard")
    m.box((0, 0.05, 0), (3.0, 0.1, 1.56), "woodDark", bevel=0.04)
    m.box((0, -0.005, 0), (2.84, 0.04, 1.4), "navy", bevel=0.02)
    for x in (-1.4, 1.4):
        for z in (-0.68, 0.68):
            m.ball((x, -0.03, z), 0.045, "lamp", detail=2)
    return m


@model
def storageDoor():
    m = Model("storageDoor")
    m.box((0, 0.03, 0.83), (0.98, 0.1, 1.66), "woodDark", bevel=0.02)
    house.into(m, "Door_3", (0.435, -0.03, 0), 0, (0.5, 0.35, 0.385), {"Wood": "wood", "Metal": "gold"})
    m.box((0, -0.115, 1.2), (0.24, 0.03, 0.22), "carton", bevel=0.01)
    m.box((0, -0.132, 1.2), (0.06, 0.01, 0.22), "tape", bevel=0)
    return m


@model
def container():
    """Zwei Tonnen nebeneinander, damit das Feld gefüllt ist."""
    m = Model("container")
    house.into(m, "Trashcan_Green", (-0.25, 0, 0), 0, (0.39, 0.39, 0.42))
    return house.into(m, "Trashcan_Green", (0.25, 0, 0), 0, (0.39, 0.39, 0.42), {"DarkGreen": "blueDark"})


@model
def parcel():
    """Päckchen aus dem Online-Shop."""
    m = Model("parcel")
    m.box((0, 0, 0.13), (0.4, 0.3, 0.26), "carton", bevel=0.012)
    m.box((0, 0, 0.13), (0.07, 0.306, 0.266), "purple", bevel=0.002)
    m.box((0.12, 0, 0.262), (0.12, 0.16, 0.006), "white", bevel=0)
    m.box((-0.12, 0.08, 0.262), (0.07, 0.08, 0.006), "gold", bevel=0)
    return m


@model
def mailbox():
    """Briefkasten vor der Tür. Steht links im Feld: rechts parkt manchmal das Polizeiauto."""
    m = Model("mailbox")
    x = -0.25
    m.box((x, 0, 0.03), (0.3, 0.3, 0.06), "greyDark", bevel=0.012)
    m.cyl((x, 0, 0.3), 0.04, 0.5, "metalDark")
    m.box((x, 0, 0.75), (0.4, 0.34, 0.46), "yellow", bevel=0.03)
    m.cyl((x, 0, 0.97), 0.17, 0.4, "yellow", rot=(0, 90, 0), sides=28, bevel=0.02)
    m.box((x, -0.172, 0.9), (0.28, 0.02, 0.045), "black", bevel=0.004)
    m.box((x, -0.18, 0.935), (0.3, 0.05, 0.018), "gold", bevel=0.005, rot=(18, 0, 0))
    m.box((x, -0.173, 0.7), (0.22, 0.012, 0.15), "navy", bevel=0.004)
    m.box((x, -0.18, 0.7), (0.15, 0.006, 0.095), "white", bevel=0)
    m.prism((x, -0.184, 0.72), [(-0.075, 0.0275), (0, -0.03), (0.075, 0.0275)], 0.004, "grey")
    return m


# ---------- Ladenkatze (Characters/ShopCat.cs bewegt leg0–leg3 und tail) ----------

CAT, CAT_LIGHT = "orange", "cream"


def cat_head(m, at, tilt=0, asleep=False):
    x, y, z = at
    m.ball(at, 0.105, CAT, scale=(1.08, 0.92, 0.92), rot=(tilt, 0, 0))
    m.ball((x, y - 0.075, z - 0.035), 0.05, CAT_LIGHT, scale=(1.15, 0.75, 0.7))
    m.ball((x, y - 0.115, z - 0.018), 0.012, "pink", scale=(1.3, 0.8, 0.8), detail=2)
    for s in (-1, 1):
        m.cyl((x + s * 0.062, y + 0.005, z + 0.095), 0.042, 0.09, CAT, top=0.004, sides=4, bevel=0, rot=(-6, s * 14, 45))
        m.cyl((x + s * 0.06, y - 0.017, z + 0.088), 0.024, 0.06, "pink", top=0.002, sides=4, bevel=0, rot=(-6, s * 14, 45))
        if asleep:
            m.box((x + s * 0.045, y - 0.092, z + 0.02), (0.034, 0.012, 0.007), "eye", bevel=0, rot=(0, s * 12, 0))
        else:
            m.ball((x + s * 0.044, y - 0.083, z + 0.022), 0.018, "eye", scale=(0.85, 0.7, 1.15), detail=2)
            m.ball((x + s * 0.038, y - 0.096, z + 0.03), 0.006, "white", detail=1)
    m.box((x, y - 0.03, z + 0.092), (0.016, 0.08, 0.012), "woodRed", bevel=0.004, rot=(-14, 0, 0))


def cat_collar(m, at, radius, rot):
    m.cyl(at, radius, 0.026, "purple", rot=rot, bevel=0.006)


@model
def cat():
    m = Model("cat")
    m.ball((0, 0.02, 0.23), 0.11, CAT, scale=(0.92, 1.85, 0.95))
    m.ball((0, -0.02, 0.185), 0.085, CAT_LIGHT, scale=(0.8, 1.5, 0.72))
    for y in (-0.05, 0.04, 0.13):
        m.box((0, y, 0.325 - abs(y - 0.03) * 0.12), (0.12, 0.024, 0.02), "woodRed", bevel=0.008)
    cat_collar(m, (0, -0.165, 0.285), 0.075, (62, 0, 0))
    m.ball((0, -0.215, 0.235), 0.02, "gold", detail=2)
    cat_head(m, (0, -0.225, 0.345))
    for i, (x, y) in enumerate(((-0.06, -0.13), (0.06, -0.13), (-0.06, 0.15), (0.06, 0.15))):
        m.part(f"leg{i}", (x, y, 0.2))
        m.cyl((x, y, 0.115), 0.028, 0.19, CAT, top=0.04, sides=12)
        m.ball((x, y - 0.014, 0.026), 0.035, CAT_LIGHT, scale=(0.95, 1.25, 0.72), detail=2)
    m.part("tail", (0, 0.2, 0.26))
    m.tube([(0, 0.19, 0.26), (0, 0.27, 0.3), (0, 0.31, 0.39), (0, 0.3, 0.48), (0, 0.33, 0.54)], [0.03, 0.03, 0.028, 0.026, 0.02], CAT)
    m.ball((0, 0.333, 0.545), 0.024, CAT_LIGHT, detail=2)
    return m


@model
def catSit():
    m = Model("catSit")
    m.ball((0, 0.07, 0.12), 0.13, CAT, scale=(1.05, 1.05, 0.95), cut_below=-0.12)
    m.ball((0, 0.0, 0.225), 0.1, CAT, scale=(0.95, 0.88, 1.45), rot=(14, 0, 0))
    m.ball((0, -0.06, 0.22), 0.065, CAT_LIGHT, scale=(0.95, 0.6, 1.45), rot=(14, 0, 0))
    for s in (-1, 1):
        m.cyl((s * 0.045, -0.085, 0.1), 0.027, 0.19, CAT, top=0.034, sides=12)
        m.ball((s * 0.045, -0.1, 0.022), 0.034, CAT_LIGHT, scale=(0.95, 1.25, 0.66), detail=2)
        m.ball((s * 0.11, 0.0, 0.07), 0.07, CAT, scale=(0.6, 1.2, 0.95))
        m.ball((s * 0.115, -0.075, 0.022), 0.032, CAT_LIGHT, scale=(0.9, 1.3, 0.66), detail=2)
    cat_collar(m, (0, -0.035, 0.345), 0.068, (12, 0, 0))
    m.ball((0, -0.105, 0.33), 0.02, "gold", detail=2)
    cat_head(m, (0, -0.055, 0.435))
    m.part("tail", (0, 0.17, 0.04))
    m.tube([(0, 0.18, 0.04), (0.12, 0.2, 0.032), (0.21, 0.12, 0.03), (0.21, 0.0, 0.03), (0.17, -0.07, 0.03)], [0.028, 0.03, 0.03, 0.027, 0.02], CAT)
    m.ball((0.165, -0.077, 0.03), 0.023, CAT_LIGHT, detail=2)
    return m


@model
def catSleep():
    m = Model("catSleep")
    m.ball((0, 0.02, 0.085), 0.19, CAT, scale=(1.05, 0.92, 0.55), cut_below=-0.085)
    for x in (-0.06, 0.03, 0.11):
        m.box((x, 0.055, 0.186 - abs(x - 0.02) * 0.2), (0.022, 0.13, 0.02), "woodRed", bevel=0.008)
    cat_head(m, (-0.1, -0.12, 0.095), asleep=True)
    m.ball((0.02, -0.155, 0.03), 0.034, CAT_LIGHT, scale=(1.4, 0.95, 0.7), detail=2)
    m.tube([(0.17, 0.08, 0.05), (0.225, -0.02, 0.045), (0.19, -0.13, 0.04), (0.1, -0.185, 0.035), (0.03, -0.2, 0.033)], [0.03, 0.034, 0.033, 0.03, 0.022], CAT)
    m.ball((0.02, -0.201, 0.033), 0.024, CAT_LIGHT, detail=2)
    return m


# ---------- Theke und Arbeitsplätze ----------

def counter_base(m):
    m.box((0, 0, 0.36), (1.0, 0.72, 0.72), "wood", bevel=0)
    m.box((0, -0.366, 0.4), (0.82, 0.03, 0.46), "woodLight", bevel=0.02)
    m.box((0, 0, 0.05), (1.0, 0.76, 0.1), "woodDark", bevel=0)
    m.box((0, -0.01, 0.76), (1.0, 0.86, 0.08), "woodRed", bevel=0)
    return m


@model
def counter():
    return counter_base(Model("counter"))


@model
def register():
    m = counter_base(Model("register"))
    house.into(m, "shop/cash-register-self", (-0.02, 0.04, 0.8), 0, (0.64, 0.64, 0.66), {"purple": "metal", "blueLight": "metal", "grey": "metal", "yellow": "gold", "white": "screenGreen"})
    # Kartenlesegerät und Klingel
    m.box((0.33, -0.2, 0.84), (0.13, 0.2, 0.05), "black", bevel=0.015, rot=(14, 0, 0))
    m.box((0.33, -0.17, 0.875), (0.09, 0.07, 0.01), "screen", bevel=0, rot=(14, 0, 0))
    m.ball((-0.36, -0.22, 0.8), 0.06, "gold", cut_below=0)
    m.ball((-0.36, -0.22, 0.87), 0.014, "metalDark", detail=1)
    return m


@model
def computer():
    m = Model("computer")
    house.into(m, "furniture/desk", (-0.47, -0.33, 0), 180, (1.31, 1.8, 1.71), {"metal": "gold"})
    house.into(m, "furniture/computerScreen", (-0.41, 0.1, 0.65), 180, (1.7, 1.7, 1.75), {"metal": "screen"})
    # Browser auf dem Bildschirm, Anteile von links oben. Die Fläche steht auch in World/Computer.cs (LowerLeft, UpperRight).
    def show(left, top, width, height, color, layer=1):
        u, v = left + width / 2, top + height / 2
        m.box((-0.398 + 0.644 * u, 0.216 - 0.055 * v - layer * 0.0015, 1.152 - 0.405 * v), (0.644 * width, 0.001, 0.409 * height), color, bevel=0, rot=(-7.7, 0, 0))
    show(0, 0, 1, 0.065, "metal", 2)
    show(0.01, 0.012, 0.16, 0.053, "white", 3)
    show(0.09, 0.08, 0.8, 0.045, "metal", 2)
    show(0, 0.13, 1, 0.1, "purple", 2)
    for i in range(6):
        left, top = 0.03 + i % 3 * 0.32, 0.27 + i // 3 * 0.37
        show(left, top, 0.3, 0.34, "white", 2)
        show(left + 0.09, top + 0.04, 0.12, 0.16, ("green", "purple", "red", "orange", "teal", "blue")[i], 3)
        show(left + 0.17, top + 0.26, 0.11, 0.05, "purple", 3)
    house.into(m, "furniture/computerKeyboard", (-0.34, -0.21, 0.65), 180, (1.6, 1.5, 1.5), {"metalDark": "white", "metalMedium": "grey"})
    house.into(m, "furniture/computerMouse", (0.23, -0.19, 0.65), 180, (2, 1.5, 2), {"metalDark": "white"})
    m.lathe((0.36, 0.12, 0.65), [(0.035, 0), (0.045, 0.1), (0.035, 0.1), (0.03, 0.02)], "red", sides=16)
    return m


@model
def packTable():
    m = Model("packTable")
    house.into(m, "NightStand_2", (0, 0, 0), 0, (1.0, 0.8, 0.69), {"Wood": "woodLight", "Metal": "gold"})
    m.box((0, 0, 0.665), (0.74, 0.54, 0.02), "purpleDark", bevel=0.008)
    m.box((0, 0, 0.671), (0.66, 0.46, 0.02), "purple", bevel=0.008)
    # aufgefächerte Karten und ein Pack
    for i, c in enumerate(("blueLight", "gold", "pink")):
        m.box((-0.17 + i * 0.075, -0.04, 0.69 + i * 0.004), (0.13, 0.19, 0.008), "white", bevel=0.002, rot=(0, 0, 14 - i * 14))
        m.box((-0.17 + i * 0.075, -0.02, 0.695 + i * 0.004), (0.1, 0.1, 0.008), c, bevel=0, rot=(0, 0, 14 - i * 14))
    m.box((0.22, 0.04, 0.7), (0.16, 0.24, 0.035), "green", bevel=0.012, rot=(0, 0, -16))
    m.box((0.22, 0.04, 0.72), (0.09, 0.09, 0.01), "yellow", bevel=0, rot=(0, 0, 29))
    house.into(m, "Light_Desk", (0.34, 0.27, 0.655), -35, (0.85, 0.85, 0.85), {"White": "gold"})
    return m


# ---------- Regale ----------

def shelf_frame(m, color):
    """Bretter bei 0,12 / 0,52 / 0,92 – darauf steht die Ware (WorldFactory.ShelfRow)."""
    return house.into(m, "furniture/bookcaseClosedWide", (-0.46, -0.235, 0), 180, (1.15, 1.88, 1.675), {"wood": color})


@model
def shelf():
    return shelf_frame(Model("shelf"), "wood")


@model
def accessoryStand():
    m = shelf_frame(Model("accessoryStand"), "teal")
    m.box((0, -0.2, 1.46), (0.6, 0.05, 0.18), "gold", bevel=0.02)
    for i, c in enumerate(("red", "white", "blue")):
        m.box((-0.16 + i * 0.16, -0.232, 1.46), (0.08, 0.012, 0.11), c, bevel=0)
    return m


@model
def printShelf():
    m = shelf_frame(Model("printShelf"), "metalDark")
    m.box((0, -0.2, 1.46), (0.5, 0.05, 0.18), "orange", bevel=0.02)
    m.prism((0, -0.235, 1.46), [(-0.06, -0.035), (0, -0.07), (0.06, -0.035), (0.06, 0.035), (0, 0.07), (-0.06, 0.035)], 0.02, "white")
    return m


@model
def fridge():
    m = Model("fridge")
    m.box((0, 0.21, 0.78), (0.86, 0.06, 1.44), "white", bevel=0.01)
    for x in (-0.42, 0.42):
        m.box((x, 0, 0.78), (0.06, 0.5, 1.44), "red", bevel=0.015)
    m.box((0, 0, 0.09), (0.9, 0.5, 0.18), "redDark", bevel=0.02)
    m.box((0, 0, 1.54), (0.9, 0.52, 0.2), "red", bevel=0.03)
    m.box((0, -0.262, 1.54), (0.7, 0.02, 0.12), "lamp", bevel=0)
    m.prism((0, -0.28, 1.54), [(-0.03, -0.05), (0.05, 0.01), (0.005, 0.01), (0.03, 0.05), (-0.05, -0.01), (-0.005, -0.01)], 0.02, "red")
    for z in (0.5, 0.9):
        m.box((0, 0, z), (0.78, 0.4, 0.02), "metal", bevel=0)
    m.box((0, 0.17, 1.4), (0.7, 0.03, 0.03), "lamp", bevel=0)
    m.box((0, -0.24, 0.81), (0.78, 0.015, 1.22), "glass", bevel=0)
    m.box((0.33, -0.275, 0.82), (0.03, 0.04, 0.42), "metal", bevel=0.012)
    return m


def showcase_base(m, frame, plinth, trim):
    m.box((0, 0, 0.2), (0.92, 0.5, 0.4), plinth, bevel=0.02)
    m.box((0, -0.255, 0.21), (0.76, 0.02, 0.24), trim, bevel=0.01)
    m.box((0, 0, 0.42), (0.96, 0.54, 0.05), frame, bevel=0.012)
    m.box((0, 0.22, 0.86), (0.86, 0.03, 0.84), "navy", bevel=0)
    m.box((0, 0.02, 0.84), (0.84, 0.38, 0.02), "glass", bevel=0)
    for x in (-0.44, 0.44):
        for y in (-0.23, 0.23):
            m.box((x, y, 0.86), (0.035, 0.035, 0.86), frame, bevel=0.008)
    m.box((0, 0, 1.3), (0.96, 0.54, 0.06), frame, bevel=0.018)
    m.box((0, -0.12, 1.262), (0.74, 0.05, 0.02), "lamp", bevel=0)
    m.box((0, -0.24, 0.86), (0.84, 0.01, 0.8), "glass", bevel=0)
    for x in (-0.445, 0.445):
        m.box((x, 0, 0.86), (0.01, 0.42, 0.8), "glass", bevel=0)
    return m


@model
def showcase():
    return showcase_base(Model("showcase"), "metalDark", "woodDark", "wood")


@model
def premiumShowcase():
    m = showcase_base(Model("premiumShowcase"), "gold", "navy", "purpleDark")
    m.prism((0, -0.275, 0.21), star(0, 0, 0.09), 0.025, "gold")
    m.prism((0, -0.02, 1.45), star(0, 0, 0.13), 0.06, "gold")
    return m


# ---------- Ware ----------

def pack(name, main, dark, emblem):
    m = Model(name)
    m.box((0, 0, 0.14), (0.17, 0.045, 0.25), main, bevel=0.014)
    for z in (0.012, 0.268):
        m.box((0, 0, z), (0.17, 0.022, 0.026), dark, bevel=0.004)
    emblem(m)
    return m


@model
def packMonstera():
    def leaf(m):
        m.ball((0, -0.022, 0.15), 0.052, "yellow", scale=(1, 0.3, 1), detail=2)
        for x in (-0.034, 0.034):
            m.prism((x, -0.024, 0.2), [(-0.016, -0.014), (0.016, -0.014), (0, 0.026)], 0.014, "yellow")
        for x in (-0.018, 0.018):
            m.ball((x, -0.037, 0.157), 0.0085, "black", detail=1)
    return pack("packMonstera", "green", "greenDark", leaf)


@model
def packSpellforge():
    def moon(m):
        m.prism((0, -0.027, 0.15), crescent(0, 0, 0.055), 0.016, "yellow")
        m.prism((0.032, -0.027, 0.16), star(0, 0, 0.022), 0.016, "white")
    return pack("packSpellforge", "purple", "purpleDark", moon)


@model
def packSoulClash():
    def flame(m):
        m.prism((0, -0.027, 0.14), [(-0.045, -0.03), (-0.02, -0.055), (0.02, -0.055), (0.045, -0.03), (0.045, 0.01), (0.022, -0.005), (0.012, 0.075), (-0.018, 0.015), (-0.04, 0.03)], 0.016, "yellow")
    return pack("packSoulClash", "red", "redDark", flame)


@model
def sleeves():
    m = Model("sleeves")
    m.box((0, 0, 0.12), (0.17, 0.08, 0.22), "blue", bevel=0.01)
    m.box((0, -0.042, 0.12), (0.11, 0.008, 0.14), "white", bevel=0)
    m.box((0, 0, 0.234), (0.12, 0.05, 0.014), "blueLight", bevel=0)
    return m


@model
def binder():
    m = Model("binder")
    m.box((0, 0, 0.16), (0.21, 0.07, 0.3), "blueDark", bevel=0.012)
    m.box((0.012, 0, 0.16), (0.2, 0.045, 0.28), "white", bevel=0)
    m.box((0, -0.037, 0.18), (0.12, 0.008, 0.1), "gold", bevel=0.004)
    m.box((-0.085, -0.037, 0.16), (0.02, 0.01, 0.28), "blue", bevel=0)
    return m


@model
def playmat():
    m = Model("playmat")
    m.cyl((0, 0, 0.17), 0.055, 0.32, "teal", sides=18, bevel=0.006)
    m.cyl((0, 0, 0.17), 0.04, 0.326, "black", sides=18, bevel=0)
    m.cyl((0, 0, 0.17), 0.058, 0.09, "white", sides=18, bevel=0.004)
    return m


def can(name, color, accent):
    m = Model(name)
    m.lathe((0, 0, 0), [(0.036, 0), (0.048, 0.015), (0.048, 0.185), (0.036, 0.205)], color, sides=18)
    m.cyl((0, 0, 0.207), 0.036, 0.008, "metal", sides=18, bevel=0)
    m.cyl((0, 0, 0.1), 0.0492, 0.07, accent, sides=18, bevel=0)
    return m


@model
def soda():
    return can("soda", "orange", "white")


@model
def energyDrink():
    return can("energyDrink", "black", "greenLight")


def game_box(name, main, accent, emblem):
    m = Model(name)
    m.box((0, 0, 0.15), (0.26, 0.09, 0.28), main, bevel=0.01)
    m.box((0, -0.046, 0.25), (0.22, 0.008, 0.045), accent, bevel=0)
    emblem(m)
    return m


@model
def boardGame1():
    def island(m):
        m.ball((0, -0.045, 0.105), 0.07, "yellow", scale=(1, 0.15, 0.55), detail=2)
        m.box((0.005, -0.055, 0.15), (0.012, 0.012, 0.07), "woodDark", bevel=0)
        m.ball((0.005, -0.055, 0.19), 0.04, "green", scale=(1.1, 0.4, 0.6), detail=2)
    return game_box("boardGame1", "blue", "cream", island)


@model
def boardGame2():
    def castle(m):
        m.box((0, -0.05, 0.12), (0.12, 0.012, 0.1), "grey", bevel=0)
        for x in (-0.055, 0, 0.055):
            m.box((x, -0.05, 0.18), (0.03, 0.012, 0.035), "grey", bevel=0)
        m.box((0, -0.058, 0.1), (0.035, 0.01, 0.06), "black", bevel=0)
    return game_box("boardGame2", "redDark", "gold", castle)


@model
def boardGame3():
    def rocket(m):
        m.ball((0, -0.045, 0.135), 0.05, "white", scale=(0.55, 0.3, 1.4), detail=2)
        m.ball((0, -0.061, 0.15), 0.014, "screen", detail=1)
        for x in (-0.035, 0.035):
            m.box((x, -0.048, 0.08), (0.025, 0.012, 0.045), "red", bevel=0)
    return game_box("boardGame3", "purpleDark", "orange", rocket)


@model
def filament():
    m = Model("filament")
    for y in (-0.05, 0.05):
        m.cyl((0, y, 0.13), 0.13, 0.016, "greyDark", rot=(90, 0, 0), bevel=0.004)
    m.cyl((0, 0, 0.13), 0.105, 0.09, "orange", rot=(90, 0, 0), bevel=0)
    m.cyl((0, 0, 0.13), 0.04, 0.12, "black", rot=(90, 0, 0), bevel=0, sides=14)
    return m


@model
def printSmall():
    """Kleiner Schleim."""
    m = Model("printSmall")
    m.ball((0, 0, 0.0), 0.085, "teal", scale=(1, 0.85, 1.25), cut_below=0.002)
    for x in (-0.028, 0.028):
        m.ball((x, -0.066, 0.055), 0.011, "black", detail=1)
    return m


@model
def printMedium():
    """Katze."""
    m = Model("printMedium")
    m.ball((0, 0.01, 0.07), 0.07, "orange", scale=(0.95, 0.8, 1.05))
    m.ball((0, -0.015, 0.17), 0.06, "orange")
    for x in (-0.035, 0.035):
        m.cyl((x, -0.01, 0.225), 0.022, 0.045, "orange", top=0.002, sides=10, bevel=0)
        m.ball((x * 0.6, -0.07, 0.178), 0.009, "black", detail=1)
    m.tube([(0.05, 0.05, 0.03), (0.1, 0.05, 0.05), (0.11, 0.03, 0.12)], 0.014, "orange", sides=8)
    return m


@model
def printLarge():
    """Drache auf Sockel."""
    m = Model("printLarge")
    m.cyl((0, 0, 0.015), 0.11, 0.03, "black")
    m.ball((0, 0.02, 0.12), 0.075, "purple", scale=(0.9, 0.9, 1.2))
    m.ball((0, -0.03, 0.25), 0.055, "purple")
    m.ball((0, -0.075, 0.238), 0.032, "purple", detail=2)
    for x in (-1, 1):
        m.ball((x * 0.025, -0.075, 0.27), 0.01, "yellow", detail=1)
        m.cyl((x * 0.03, -0.01, 0.315), 0.013, 0.05, "gold", top=0.002, sides=8, bevel=0)
        m.prism((x * 0.05, 0.055, 0.15), [(0, -0.02), (0.07 * x, 0.0), (0.12 * x, 0.045), (0.1 * x, 0.13), (0.04 * x, 0.1), (0, 0.05)], 0.014, "pinkDark")
    return m


@model
def cardIcon():
    """Einzelkarte (Rückseite in den Logo-Farben)."""
    m = Model("cardIcon")
    m.box((0, 0, 0.13), (0.17, 0.012, 0.24), "white", bevel=0.003)
    m.box((0, -0.008, 0.13), (0.145, 0.004, 0.212), "navy", bevel=0)
    m.ball((-0.022, -0.009, 0.145), 0.034, "orange", scale=(1, 0.12, 1), detail=2)
    m.ball((0.026, -0.011, 0.115), 0.028, "gold", scale=(1, 0.12, 1), detail=2)
    return m


@model
def slabIcon():
    m = Model("slabIcon")
    m.box((0, 0.012, 0.16), (0.2, 0.012, 0.31), "white", bevel=0.004)
    m.box((0, 0, 0.275), (0.17, 0.02, 0.05), "gold", bevel=0.003)
    m.box((0, 0, 0.13), (0.15, 0.012, 0.21), "navy", bevel=0)
    m.ball((-0.018, -0.006, 0.145), 0.03, "orange", scale=(1, 0.12, 1), detail=2)
    m.ball((0.024, -0.008, 0.118), 0.025, "gold", scale=(1, 0.12, 1), detail=2)
    m.box((0, -0.018, 0.16), (0.2, 0.006, 0.31), "glass", bevel=0)
    return m


# ---------- Kartons und Müll ----------

@model
def box():
    m = Model("box")
    m.box((0, 0, 0.2), (0.56, 0.46, 0.4), "carton", bevel=0.012)
    m.box((0, 0, 0.402), (0.11, 0.462, 0.008), "tape", bevel=0)
    m.box((0, -0.231, 0.34), (0.11, 0.006, 0.12), "tape", bevel=0)
    m.box((0.16, -0.232, 0.13), (0.14, 0.006, 0.1), "white", bevel=0)
    m.box((-0.14, 0, 0.404), (0.004, 0.44, 0.004), "cartonDark", bevel=0)
    return m


@model
def package():
    m = Model("package")
    m.box((0, 0, 0.3), (0.8, 0.62, 0.6), "carton", bevel=0.014)
    m.box((0, 0, 0.3), (0.12, 0.63, 0.61), "orange", bevel=0.006)
    m.box((0, 0, 0.3), (0.81, 0.12, 0.61), "orange", bevel=0.006)
    for x in (-1, 1):
        m.ball((x * 0.1, 0, 0.66), 0.09, "gold", scale=(1.15, 0.5, 0.65), rot=(0, -20 * x, 0))
    m.ball((0, 0, 0.64), 0.045, "gold")
    return m


@model
def wrappers():
    m = Model("wrappers")
    for at, r, c, rot in (((-0.09, 0.02, 0.045), 0.07, "green", (20, 10, 30)), ((0.08, -0.04, 0.04), 0.065, "purple", (0, 40, 10)), ((0.03, 0.09, 0.035), 0.055, "red", (50, 0, 60))):
        m.ball(at, r, c, scale=(1.1, 0.8, 0.62), rot=rot, detail=1)
    m.box((-0.02, -0.1, 0.008), (0.13, 0.09, 0.01), "white", bevel=0.002, rot=(0, 0, 25))
    return m


@model
def trashBag():
    m = Model("trashBag")
    m.ball((0, 0, 0.17), 0.2, "black", scale=(1, 0.95, 0.95))
    m.lathe((0, 0, 0.32), [(0.09, 0), (0.035, 0.05), (0.075, 0.11)], "black", sides=12)
    m.cyl((0, 0, 0.375), 0.042, 0.022, "yellow", sides=12, bevel=0.004)
    return m


def bin_body(m):
    house.into(m, "Trashcan_Cylindric", (0, 0, 0), 0, (0.68, 0.68, 0.6), {"LightMetal": "metalDark"})
    m.cyl((0, 0, 0.32), 0.264, 0.09, "teal", sides=24, bevel=0.004)
    return m


@model
def trashBin():
    m = bin_body(Model("trashBin"))
    m.cyl((0, 0, 0.5), 0.225, 0.02, "black", sides=24, bevel=0)
    return m


@model
def trashBinFull():
    m = bin_body(Model("trashBinFull"))
    m.ball((0, 0, 0.6), 0.235, "black", scale=(1, 1, 0.6))
    for at, c in (((-0.1, -0.08, 0.73), "green"), ((0.09, -0.06, 0.74), "red"), ((0.0, 0.08, 0.76), "purple")):
        m.ball(at, 0.06, c, scale=(1.1, 0.8, 0.7), rot=(20, 30, 10), detail=1)
    return m


# ---------- Möbel und Deko ----------

@model
def plant():
    return house.into(Model("plant"), "Houseplant_6", (-0.02, -0.02, 0), 0, (0.92, 0.92, 1.05), {"Grey": "orange", "Black": "orange", "Brown": "soil"})


@model
def rug():
    """Liegt zwischen Boden (-0,02) und Schmutzflecken (0), damit Flecken auf dem Teppich sichtbar bleiben."""
    m = Model("rug")
    for w, d, top, color in ((0.94, 0.8, -0.013, "redDark"), (0.84, 0.7, -0.010, "gold"), (0.8, 0.66, -0.007, "red"), (0.28, 0.28, -0.004, "gold")):
        m.box((0, 0, (top - 0.019) / 2), (w, d, top + 0.019), color, bevel=0, rot=(0, 0, 45 if w == d else 0))
    for x in (-1, 1):
        for i in range(9):
            m.box((x * 0.485, -0.36 + i * 0.09, -0.016), (0.03, 0.03, 0.005), "cream", bevel=0)
    return m


@model
def poster():
    m = Model("poster")
    m.box((0, 0, 0), (0.62, 0.03, 0.82), "woodDark", bevel=0.01)
    m.box((0, -0.016, 0), (0.54, 0.012, 0.74), "navy", bevel=0)
    m.ball((-0.1, -0.022, 0.12), 0.13, "orange", scale=(1, 0.06, 1), detail=2)
    m.ball((0.12, -0.026, 0.02), 0.1, "gold", scale=(1, 0.06, 1), detail=2)
    for x, z, h in ((-0.2, -0.27, 0.16), (-0.08, -0.25, 0.22), (0.05, -0.28, 0.13), (0.18, -0.24, 0.24)):
        m.box((x, -0.026, z), (0.1, 0.012, h), "purpleDark", bevel=0)
    return m


@model
def wallClock():
    m = Model("wallClock")
    m.cyl((0, 0, 0), 0.26, 0.06, "woodDark", rot=(90, 0, 0), sides=32)
    m.cyl((0, -0.028, 0), 0.22, 0.02, "cream", rot=(90, 0, 0), sides=32, bevel=0)
    for i in range(12):
        a = math.radians(i * 30)
        m.box((math.sin(a) * 0.185, -0.04, math.cos(a) * 0.185), (0.014, 0.008, 0.035), "black", bevel=0, rot=(0, i * 30, 0))
    m.box((0.035, -0.045, 0.045), (0.022, 0.01, 0.13), "black", bevel=0, rot=(0, 40, 0))
    m.box((-0.045, -0.052, 0.06), (0.016, 0.01, 0.17), "black", bevel=0, rot=(0, -38, 0))
    m.ball((0, -0.05, 0), 0.02, "red", detail=1)
    return m


@model
def fairyLights():
    m = Model("fairyLights")
    pts = [(-0.5 + i / 16, -0.02, 0.1 - 0.16 * math.sin(math.pi * i / 16)) for i in range(17)]
    m.tube(pts, 0.008, "black", sides=6)
    for i, c in zip(range(1, 16, 2), ("lamp", "neonPink", "neonBlue", "screenGreen", "lamp", "neonPink", "neonBlue", "screenGreen")):
        x, y, z = pts[i]
        m.ball((x, y - 0.01, z - 0.05), 0.034, c, scale=(0.8, 0.8, 1.2), detail=2)
    return m


@model
def neonSign():
    m = Model("neonSign")
    m.box((0, 0, 0), (0.92, 0.05, 0.62), "black", bevel=0.03)
    outer = ring(0, 0, 0.2, 55, 305, 20)
    inner = ring(0.09, 0, 0.17, 290, 70, 16)
    m.tube([(x - 0.16, -0.05, z) for x, z in outer + inner[1:-1] + outer[:1]], 0.016, "neonPink", sides=8)
    m.tube([(x, -0.05, z) for x, z in ring(0.21, 0.02, 0.13, 0, 360, 24)], 0.016, "neonBlue", sides=8)
    return m


@model
def tournamentBoard():
    m = Model("tournamentBoard")
    m.box((0, 0, 0), (0.94, 0.05, 0.86), "woodDark", bevel=0.015)
    m.box((0, -0.024, 0), (0.86, 0.02, 0.78), "greenDark", bevel=0)
    # Turnierbaum in Kreide
    for z in (0.18, -0.02, -0.12, -0.32):
        m.box((-0.28, -0.038, z), (0.2, 0.008, 0.018), "white", bevel=0)
    for z in (0.08, -0.22):
        m.box((-0.18, -0.038, z), (0.018, 0.008, 0.218), "white", bevel=0)
        m.box((-0.08, -0.038, z), (0.2, 0.008, 0.018), "white", bevel=0)
    m.box((0.02, -0.038, -0.07), (0.018, 0.008, 0.318), "white", bevel=0)
    m.box((0.12, -0.038, -0.07), (0.2, 0.008, 0.018), "white", bevel=0)
    m.prism((0.29, -0.042, -0.07), star(0, 0, 0.08), 0.014, "gold")
    m.box((0, -0.04, 0.31), (0.5, 0.01, 0.07), "gold", bevel=0)
    return m


@model
def tv():
    m = Model("tv")
    m.box((0, 0.02, 0), (0.98, 0.05, 0.6), "black", bevel=0.02)
    m.box((0, -0.012, 0.01), (0.9, 0.012, 0.5), "screen", bevel=0)
    m.box((-0.2, -0.022, -0.1), (0.5, 0.008, 0.16), "screenGreen", bevel=0)
    m.box((0.2, -0.024, 0.02), (0.12, 0.008, 0.1), "signalRed", bevel=0)
    m.box((-0.22, -0.024, 0.04), (0.1, 0.008, 0.12), "neonPink", bevel=0)
    return m


@model
def alarm():
    m = Model("alarm")
    m.box((0, 0, 0), (0.34, 0.08, 0.44), "white", bevel=0.025)
    m.cyl((0, -0.05, -0.05), 0.095, 0.03, "greyDark", rot=(90, 0, 0))
    m.cyl((0, -0.075, -0.05), 0.07, 0.04, "red", rot=(90, 0, 0))
    m.ball((0, -0.01, 0.23), 0.07, "signalRed", cut_below=0)
    return m


@model
def trophy():
    m = Model("trophy")
    m.box((0, 0, 0.03), (0.16, 0.13, 0.06), "woodDark", bevel=0.01)
    m.lathe((0, 0, 0.06), [(0.05, 0), (0.018, 0.03), (0.018, 0.09), (0.06, 0.13), (0.09, 0.2), (0.098, 0.28), (0.086, 0.28), (0.075, 0.2)], "gold", sides=20)
    for x in (-1, 1):
        m.tube([(x * 0.08, 0, 0.32), (x * 0.14, 0, 0.31), (x * 0.14, 0, 0.25), (x * 0.075, 0, 0.21)], 0.012, "gold", sides=8)
    return m


@model
def trophyWall():
    m = Model("trophyWall")
    m.box((0, 0, 0), (0.98, 0.04, 1.02), "woodRed", bevel=0.02)
    for z in (-0.4, 0.06):
        m.box((0, -0.09, z), (0.9, 0.18, 0.04), "woodDark", bevel=0.01)
    m.prism((0, -0.03, 0.44), star(0, 0, 0.07), 0.03, "gold")
    return m


@model
def gameTable():
    m = Model("gameTable")
    m.box((0, 0, 0.6), (0.94, 0.8, 0.08), "woodDark", bevel=0.025)
    m.box((0, 0, 0.638), (0.84, 0.7, 0.016), "felt", bevel=0)
    for x in (-0.38, 0.38):
        for y in (-0.31, 0.31):
            m.box((x, y, 0.28), (0.08, 0.08, 0.56), "wood", bevel=0.015)
    # Zwei Spielbereiche (links und rechts) mit Karten und Deck
    for s in (-1, 1):
        m.box((s * 0.22, 0, 0.648), (0.34, 0.58, 0.008), "greenLight" if s < 0 else "teal", bevel=0)
        for i in range(3):
            m.box((s * 0.15, -0.17 + i * 0.17, 0.655), (0.13, 0.095, 0.008), "white", bevel=0)
            m.box((s * 0.15, -0.17 + i * 0.17, 0.66), (0.09, 0.065, 0.006), ("blue", "orange", "pink")[(i + (s > 0)) % 3], bevel=0)
        m.box((s * 0.33, s * 0.2, 0.67), (0.12, 0.09, 0.05), "navy", bevel=0.006)
    m.cyl((0.0, 0.0, 0.66), 0.02, 0.03, "gold", sides=10, bevel=0)
    return m


@model
def prizeCounter():
    m = Model("prizeCounter")
    m.box((0, 0, 0.38), (0.96, 0.6, 0.76), "purpleDark", bevel=0.02)
    m.box((0, -0.31, 0.4), (0.78, 0.02, 0.5), "purple", bevel=0.01)
    m.prism((0, -0.335, 0.4), star(0, 0, 0.15), 0.03, "gold")
    m.box((0, 0, 0.79), (1.0, 0.68, 0.07), "gold", bevel=0.02)
    # Podest mit Pokal, Medaillen und Preis-Packs
    m.box((0, 0.06, 0.88), (0.24, 0.2, 0.12), "white", bevel=0.01)
    m.lathe((0, 0.06, 0.94), [(0.05, 0), (0.018, 0.03), (0.018, 0.08), (0.06, 0.12), (0.095, 0.2), (0.1, 0.27), (0.088, 0.27), (0.075, 0.2)], "gold", sides=20)
    for x in (-0.3, -0.38):
        m.box((x, 0.02, 0.93), (0.045, 0.15, 0.22), "green" if x > -0.35 else "red", bevel=0.01)
    m.cyl((0.27, -0.04, 0.84), 0.07, 0.02, "metal", sides=20, bevel=0.004)
    m.cyl((0.38, 0.1, 0.84), 0.07, 0.02, "orange", sides=20, bevel=0.004)
    return m


@model
def table():
    return house.into(Model("table"), "Table_RoundSmall", (0, 0, 0), 0, (0.48, 0.48, 0.525), {"Wood": "woodLight"})


@model
def chair():
    return house.into(Model("chair"), "Chair_3", (0, 0, 0), 0, (0.56, 0.54, 0.5), {"Cushin": "red"})


@model
def couch():
    """Lehne zur Kamera hin: Man sitzt mit Blick nach hinten zum Fernseher."""
    m = house.into(Model("couch"), "Couch_Small1", (0, 0.03, 0), 180, (0.335, 0.37, 0.34), {"Couch_Blue": "red"})
    m.box((0.15, -0.14, 0.5), (0.24, 0.1, 0.22), "gold", bevel=0.045, rot=(18, 0, 14))
    return m


@model
def console():
    m = Model("console")
    house.into(m, "Drawer_1", (0, 0, 0), 0, (0.335, 0.44, 0.257))
    m.box((-0.15, 0.04, 0.38), (0.32, 0.26, 0.075), "black", bevel=0.018)
    m.box((-0.15, -0.095, 0.385), (0.16, 0.012, 0.014), "screenGreen", bevel=0)
    # Controller
    m.box((0.22, -0.02, 0.375), (0.2, 0.1, 0.045), "white", bevel=0.02)
    for x in (-1, 1):
        m.ball((0.22 + x * 0.085, -0.06, 0.37), 0.036, "white", scale=(0.8, 1.2, 0.7), detail=2)
        m.ball((0.22 + x * 0.045, -0.02, 0.402), 0.014, "greyDark", detail=1)
    m.tube([(0.22, 0.03, 0.37), (0.16, 0.14, 0.355), (0.0, 0.16, 0.37)], 0.007, "black", sides=6)
    return m


@model
def beanBag():
    m = Model("beanBag")
    m.ball((0, 0, 0.18), 0.4, "purple", scale=(1, 0.95, 0.58), cut_below=-0.17)
    m.ball((0, 0.13, 0.36), 0.28, "purple", scale=(1.05, 0.7, 0.85), rot=(-16, 0, 0))
    m.ball((0, -0.1, 0.33), 0.24, "purpleDark", scale=(1, 0.95, 0.36), rot=(6, 0, 0))
    m.ball((0, 0.17, 0.6), 0.035, "gold", detail=2)
    return m


@model
def arcade():
    m = house.into(Model("arcade"), "arcade/arcade-machine", (0, 0.03, 0), 0, (2.05, 1.45, 2.2), {
        "teal": "blue", "green": "blue", "greenDark": "blue", "greyDark": "blueDark", "purple": "blueDark", "grey": "metal", "white": "screen"})
    m.box((0, -0.236, 1.43), (0.72, 0.02, 0.24), "neonPink", bevel=0)
    m.prism((0, -0.25, 1.43), star(0, 0, 0.1), 0.02, "yellow")
    # Kleines Spiel auf dem Bildschirm
    for x, z, w, h, c in ((-0.14, 1.0, 0.1, 0.09, "neonPink"), (0.1, 0.93, 0.08, 0.08, "yellow"), (0.02, 0.82, 0.4, 0.03, "blueDark")):
        m.box((x, -0.098 - (0.925 - z) * 0.21 - 0.004, z), (w, 0.012, h), c, bevel=0, rot=(-12, 0, 0))
    for x, c in ((-0.256, "red"), (0.103, "yellow")):
        m.cyl((x, -0.305, 0.885), 0.035, 0.03, c, sides=14, bevel=0.006)
    return m


@model
def moonStatue():
    m = Model("moonStatue")
    m.cyl((0, 0, 0.06), 0.42, 0.12, "greyDark", sides=32)
    m.cyl((0, 0, 0.19), 0.34, 0.14, "grey", sides=32)
    m.box((0, -0.325, 0.19), (0.24, 0.03, 0.08), "gold", bevel=0.01)
    m.lathe((0, 0, 0.26), [(0.16, 0), (0.07, 0.12), (0.06, 0.3), (0.12, 0.38)], "metal", sides=20)
    m.ball((-0.14, 0, 0.94), 0.3, "orange", detail=4)
    m.ball((0.22, -0.1, 0.78), 0.2, "gold", detail=4)
    for x, y, z, r in ((-0.28, -0.24, 1.0, 0.055), (-0.08, -0.28, 0.9, 0.04), (-0.17, -0.24, 1.12, 0.045)):
        m.ball((x, y, z), r, "redDark", scale=(1, 0.3, 1), detail=2)
    m.ball((0.24, -0.285, 0.81), 0.035, "yellow", scale=(1, 0.3, 1), detail=2)
    return m


@model
def printer3d():
    m = Model("printer3d")
    m.box((0, 0, 0.27), (0.9, 0.62, 0.5), "greyDark", bevel=0.02)
    for x in (-0.21, 0.21):
        m.box((x, -0.312, 0.27), (0.38, 0.02, 0.4), "grey", bevel=0.01)
        m.box((x * 0.35, -0.33, 0.27), (0.02, 0.02, 0.14), "black", bevel=0.006)
    # Drucker mit offenem Rahmen
    m.box((0, 0, 0.56), (0.66, 0.54, 0.09), "black", bevel=0.02)
    m.box((0, -0.275, 0.56), (0.14, 0.012, 0.055), "screen", bevel=0)
    for x in (-0.28, 0.28):
        m.box((x, 0.08, 0.86), (0.05, 0.06, 0.54), "orange", bevel=0.012)
    m.box((0, 0.08, 1.13), (0.62, 0.07, 0.06), "orange", bevel=0.015)
    m.box((0, 0.04, 0.9), (0.54, 0.035, 0.035), "metal", bevel=0.005)
    m.box((0.04, 0.0, 0.89), (0.11, 0.1, 0.12), "greyDark", bevel=0.015)
    m.cyl((0.04, 0.0, 0.81), 0.03, 0.05, "gold", top=0.03, sides=12, bevel=0)
    m.box((0, -0.02, 0.63), (0.42, 0.4, 0.025), "metal", bevel=0.006)
    m.ball((0.04, -0.02, 0.645), 0.08, "teal", scale=(1, 0.9, 1.1), cut_below=0)
    m.cyl((0.0, 0.16, 1.26), 0.13, 0.07, "red", rot=(90, 0, 0), sides=24, bevel=0.005)
    m.cyl((0.0, 0.16, 1.26), 0.045, 0.09, "black", rot=(90, 0, 0), sides=14, bevel=0)
    return m


@model
def gradingStation():
    m = Model("gradingStation")
    m.box((0, 0, 0.6), (0.96, 0.7, 0.07), "white", bevel=0.02)
    m.box((0, 0.04, 0.29), (0.86, 0.56, 0.55), "blueDark", bevel=0.015)
    m.box((0, -0.25, 0.32), (0.6, 0.02, 0.3), "blue", bevel=0.01)
    m.prism((0, -0.27, 0.32), [(-0.09, 0.0), (-0.03, -0.06), (0.1, 0.07), (0.07, 0.1), (-0.03, 0.0), (-0.06, 0.03)], 0.02, "gold")
    # Lupe mit Ringlicht, Karte darunter
    m.box((-0.1, -0.06, 0.645), (0.3, 0.38, 0.02), "black", bevel=0.005)
    m.box((-0.1, -0.06, 0.66), (0.17, 0.24, 0.01), "white", bevel=0)
    m.box((-0.1, -0.04, 0.667), (0.13, 0.13, 0.008), "orange", bevel=0)
    m.tube([(0.2, 0.22, 0.63), (0.2, 0.24, 0.98), (0.06, 0.1, 1.06)], 0.018, "metalDark", sides=8)
    m.tube([(-0.06 + 0.13 * math.cos(math.radians(a)), 0.0 + 0.13 * math.sin(math.radians(a)), 1.03) for a in range(0, 361, 20)], 0.022, "lamp", sides=8)
    m.cyl((-0.06, 0, 1.03), 0.115, 0.012, "glass", sides=24, bevel=0)
    m.box((0.32, -0.04, 0.72), (0.18, 0.3, 0.16), "white", bevel=0.02)
    m.box((0.32, -0.195, 0.74), (0.13, 0.012, 0.06), "screenGreen", bevel=0)
    return m


# ---------- Überfall ----------

@model
def policeTape():
    m = Model("policeTape")
    for x in (-0.48, 0.48):
        m.cyl((x, 0, 0.36), 0.026, 0.7, "greyDark", sides=12, bevel=0)
        m.cyl((x, 0, 0.02), 0.1, 0.04, "black", sides=16)
    m.box((0, 0, 0.6), (0.94, 0.012, 0.11), "yellow", bevel=0)
    for i in range(5):
        x = -0.38 + i * 0.19
        m.prism((x, -0.004, 0.6), [(-0.055, -0.055), (0.005, -0.055), (0.055, 0.055), (-0.005, 0.055)], 0.014, "black")
    return m


@model
def evidenceMarker():
    m = Model("evidenceMarker")
    m.box((0, -0.045, 0.1), (0.2, 0.012, 0.21), "yellow", bevel=0.002, rot=(-24, 0, 0))
    m.box((0, 0.045, 0.1), (0.2, 0.012, 0.21), "yellow", bevel=0.002, rot=(24, 0, 0))
    m.box((0, -0.055, 0.1), (0.028, 0.008, 0.11), "black", bevel=0, rot=(-24, 0, 0))
    return m


@model
def policeCar():
    """Fährt nach −X: Der Wagen kommt immer von rechts (PoliceScene)."""
    return house.into(Model("policeCar"), "car/police", (0, 0, 0), -90, (0.62, 0.65, 0.68), {
        "window": "navy", "grey": "white", "cream": "white", "blue": "signalBlue", "red": "signalRed", "orange": "signalRed", "yellow": "lamp", "gold": "lamp"})


# Figuren: siehe characters.py. Teppiche, Flecken und Kunstrasen bleiben flache Bilder auf dem Boden.
