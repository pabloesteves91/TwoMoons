"""Alle TwoMoons-Modelle. Jede Funktion heißt wie die Datei im Spiel (Sprite-Name) und gibt ein Model zurück.

Vorderseite zeigt nach -Y (zur Kamera), Boden bei z = 0, ein Feld ist 1 breit.
"""
import math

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
    m.box((0, 0, 1.05), (1.0, 1.0, 2.1), "wall", bevel=0)
    m.box((0, 0, 2.14), (1.0, 1.0, 0.08), "wallTrim", bevel=0)
    m.box((0, 0, 0.09), (1.03, 1.03, 0.18), "wallTrim", bevel=0)
    m.box((0, 0, 0.72), (1.02, 1.02, 0.04), "wallTop", bevel=0)
    m.box((0, 0, 0.45), (1.01, 1.01, 0.5), "wallLow", bevel=0)
    return m


@model
def wallLow():
    """Vordere Wand: niedrig, damit man in den Laden sieht (wie bei den Sims)."""
    m = Model("wallLow")
    m.box((0, 0, 0.17), (1.0, 0.6, 0.34), "wallLow", bevel=0)
    m.box((0, 0, 0.36), (1.0, 0.68, 0.06), "wallTrim", bevel=0)
    m.box((0, 0, 0.05), (1.0, 0.64, 0.1), "wallTop", bevel=0)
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
    m.box((0, 0.02, 0.8), (0.9, 0.12, 1.6), "woodDark", bevel=0.02)
    m.box((0, -0.045, 0.78), (0.74, 0.06, 1.5), "wood", bevel=0.02)
    m.box((0, -0.08, 1.14), (0.54, 0.03, 0.5), "woodLight", bevel=0.02)
    m.box((0, -0.08, 0.42), (0.54, 0.03, 0.56), "woodLight", bevel=0.02)
    m.ball((0.29, -0.12, 0.76), 0.045, "gold")
    m.box((0, -0.105, 1.16), (0.2, 0.03, 0.2), "carton", bevel=0.01)
    m.box((0, -0.122, 1.16), (0.05, 0.01, 0.2), "tape", bevel=0)
    return m


@model
def container():
    m = Model("container")
    m.box((0, 0, 0.42), (0.86, 0.62, 0.62), "greenDark", bevel=0.04, taper=1.08)
    m.box((0, 0.02, 0.77), (0.98, 0.72, 0.07), "green", bevel=0.03, rot=(-4, 0, 0))
    for x in (-0.28, 0, 0.28):
        m.box((x, -0.325, 0.42), (0.05, 0.03, 0.46), "green", bevel=0.01)
    m.tube([(-0.2, -0.36, 0.76), (-0.2, -0.41, 0.76), (0.2, -0.41, 0.76), (0.2, -0.36, 0.76)], 0.016, "metal")
    for x in (-0.34, 0.34):
        for y in (-0.22, 0.22):
            m.cyl((x, y, 0.07), 0.07, 0.05, "black", rot=(0, 90, 0), sides=14)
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
    m.box((-0.04, 0.02, 0.86), (0.46, 0.42, 0.12), "greyDark", bevel=0.025)
    m.box((-0.04, 0.05, 0.98), (0.4, 0.3, 0.16), "grey", bevel=0.03, taper=0.85)
    for i in range(3):
        for j in range(2):
            m.box((-0.14 + i * 0.08, 0.2, 0.96 + j * 0.05), (0.05, 0.03, 0.03), "white" if i < 2 else "green", bevel=0.008)
    m.cyl((-0.04, 0.02, 1.08), 0.025, 0.1, "greyDark", sides=10)
    m.box((-0.04, 0.0, 1.2), (0.36, 0.05, 0.2), "black", bevel=0.02, rot=(8, 0, 0))
    m.box((-0.04, -0.03, 1.2), (0.3, 0.012, 0.14), "screenGreen", bevel=0, rot=(8, 0, 0))
    # Kartenlesegerät und Klingel
    m.box((0.33, -0.2, 0.84), (0.13, 0.2, 0.05), "black", bevel=0.015, rot=(14, 0, 0))
    m.box((0.33, -0.17, 0.875), (0.09, 0.07, 0.01), "screen", bevel=0, rot=(14, 0, 0))
    m.ball((-0.36, -0.22, 0.8), 0.06, "gold", cut_below=0)
    m.ball((-0.36, -0.22, 0.87), 0.014, "metalDark", detail=1)
    return m


@model
def computer():
    m = Model("computer")
    m.box((0, 0.02, 0.62), (0.96, 0.68, 0.06), "wood", bevel=0.015)
    for x in (-0.4, 0.4):
        m.box((x, 0.02, 0.3), (0.07, 0.6, 0.6), "woodDark", bevel=0.015)
    m.box((0.22, 0.05, 0.46), (0.34, 0.56, 0.26), "woodLight", bevel=0.015)
    m.box((0.22, -0.24, 0.46), (0.12, 0.03, 0.03), "gold", bevel=0.01)
    m.cyl((-0.08, 0.16, 0.67), 0.12, 0.03, "greyDark")
    m.box((-0.08, 0.18, 0.76), (0.06, 0.04, 0.18), "greyDark", bevel=0.01)
    m.box((-0.08, 0.14, 1.0), (0.62, 0.06, 0.4), "black", bevel=0.025)
    m.box((-0.08, 0.105, 1.01), (0.55, 0.012, 0.33), "screen", bevel=0)
    for i, w in enumerate((0.34, 0.24, 0.4)):
        m.box((-0.3 + w / 2, 0.096, 1.1 - i * 0.09), (w, 0.008, 0.035), "blueDark", bevel=0)
    m.box((-0.12, -0.12, 0.665), (0.4, 0.15, 0.03), "white", bevel=0.01)
    for i in range(3):
        m.box((-0.12, -0.17 + i * 0.045, 0.685), (0.35, 0.03, 0.012), "grey", bevel=0.004)
    m.ball((0.2, -0.12, 0.66), 0.045, "white", scale=(0.75, 1.1, 0.7), cut_below=0)
    m.lathe((0.36, 0.12, 0.65), [(0.035, 0), (0.045, 0.1), (0.035, 0.1), (0.03, 0.02)], "red", sides=16)
    return m


@model
def packTable():
    m = Model("packTable")
    m.box((0, 0, 0.62), (0.96, 0.76, 0.07), "woodLight", bevel=0.02)
    m.box((0, 0, 0.665), (0.74, 0.54, 0.02), "purpleDark", bevel=0.008)
    m.box((0, 0, 0.671), (0.66, 0.46, 0.02), "purple", bevel=0.008)
    for x in (-0.4, 0.4):
        for y in (-0.3, 0.3):
            m.box((x, y, 0.3), (0.08, 0.08, 0.6), "wood", bevel=0.015)
    m.box((0, 0, 0.18), (0.84, 0.62, 0.04), "wood", bevel=0.01)
    # aufgefächerte Karten und ein Pack
    for i, c in enumerate(("blueLight", "gold", "pink")):
        m.box((-0.17 + i * 0.075, -0.04, 0.69 + i * 0.004), (0.13, 0.19, 0.008), "white", bevel=0.002, rot=(0, 0, 14 - i * 14))
        m.box((-0.17 + i * 0.075, -0.02, 0.695 + i * 0.004), (0.1, 0.1, 0.008), c, bevel=0, rot=(0, 0, 14 - i * 14))
    m.box((0.22, 0.04, 0.7), (0.16, 0.24, 0.035), "green", bevel=0.012, rot=(0, 0, -16))
    m.box((0.22, 0.04, 0.72), (0.09, 0.09, 0.01), "yellow", bevel=0, rot=(0, 0, 29))
    # Schreibtischlampe
    m.cyl((0.36, 0.26, 0.67), 0.07, 0.03, "greyDark")
    m.tube([(0.36, 0.26, 0.68), (0.4, 0.28, 0.9), (0.26, 0.2, 1.06)], 0.013, "greyDark")
    m.cyl((0.22, 0.17, 1.03), 0.09, 0.09, "gold", top=0.035, rot=(-20, 25, 0))
    m.ball((0.205, 0.155, 0.99), 0.05, "lamp", detail=2)
    return m


# ---------- Regale ----------

def shelf_frame(m, frame, board, back, height=1.36, boards=(0.1, 0.5, 0.9)):
    for x in (-0.45, 0.45):
        m.box((x, 0, height / 2), (0.05, 0.44, height), frame, bevel=0.012)
    m.box((0, 0.2, height / 2 + 0.03), (0.88, 0.03, height - 0.08), back, bevel=0)
    for z in boards:
        m.box((0, 0, z), (0.88, 0.42, 0.04), board, bevel=0.008)
        m.box((0, -0.215, z + 0.015), (0.88, 0.02, 0.05), frame, bevel=0.006)
    m.box((0, 0, height), (0.98, 0.48, 0.06), frame, bevel=0.018)
    m.box((0, 0.02, 0.04), (0.88, 0.38, 0.08), frame, bevel=0)
    return m


@model
def shelf():
    return shelf_frame(Model("shelf"), "woodDark", "wood", "woodLight")


@model
def accessoryStand():
    m = shelf_frame(Model("accessoryStand"), "teal", "white", "cream")
    m.box((0, -0.2, 1.46), (0.6, 0.05, 0.18), "gold", bevel=0.02)
    for i, c in enumerate(("red", "white", "blue")):
        m.box((-0.16 + i * 0.16, -0.232, 1.46), (0.08, 0.012, 0.11), c, bevel=0)
    return m


@model
def printShelf():
    m = shelf_frame(Model("printShelf"), "greyDark", "grey", "white")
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
    m.lathe((0, 0, 0), [(0.2, 0), (0.215, 0.02), (0.265, 0.58), (0.285, 0.6), (0.285, 0.63), (0.245, 0.63), (0.235, 0.5)], "metalDark", sides=24)
    m.cyl((0, 0, 0.3), 0.242, 0.09, "teal", sides=24, bevel=0.004)
    return m


@model
def trashBin():
    m = bin_body(Model("trashBin"))
    m.cyl((0, 0, 0.5), 0.236, 0.02, "black", sides=24, bevel=0)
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
    m = Model("plant")
    m.lathe((0, 0, 0), [(0.15, 0), (0.17, 0.02), (0.22, 0.28), (0.24, 0.28), (0.24, 0.34), (0.2, 0.34), (0.19, 0.29)], "orange", sides=24)
    m.cyl((0, 0, 0.3), 0.19, 0.02, "soil", bevel=0)
    # Monstera-Blätter an gebogenen Stielen
    for i in range(9):
        a = math.radians(i * 137.5)
        tier = i / 8
        reach = 0.36 - 0.24 * tier
        top = 0.58 + 0.44 * tier
        dx, dy = math.cos(a), math.sin(a)
        end = (dx * reach, dy * reach, top)
        m.tube([(dx * 0.03, dy * 0.03, 0.3), (dx * reach * 0.45, dy * reach * 0.45, top * 0.86), end], 0.011, "greenDark", sides=6)
        color = "green" if i % 2 else "greenDark" if i % 3 == 0 else "greenLight"
        deg = math.degrees(a)
        m.ball((dx * (reach + 0.08), dy * (reach + 0.08), top - 0.02), 0.13, color, scale=(1.05, 0.78, 0.12), rot=(0, 0, deg), detail=2)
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
    m = Model("table")
    m.cyl((0, 0, 0.57), 0.45, 0.06, "woodLight", sides=36, bevel=0.02)
    m.cyl((0, 0, 0.3), 0.055, 0.5, "wood", sides=16, bevel=0)
    m.lathe((0, 0, 0), [(0.26, 0), (0.26, 0.03), (0.07, 0.09)], "woodDark", sides=28)
    return m


@model
def chair():
    m = Model("chair")
    m.box((0, 0, 0.36), (0.44, 0.44, 0.05), "wood", bevel=0.02)
    m.box((0, -0.01, 0.4), (0.38, 0.38, 0.05), "red", bevel=0.022)
    for x in (-0.18, 0.18):
        for y in (-0.18, 0.18):
            m.cyl((x, y, 0.17), 0.024, 0.34, "woodDark", sides=10, bevel=0)
        m.box((x, 0.2, 0.58), (0.045, 0.04, 0.42), "wood", bevel=0.012)
    for z in (0.58, 0.74):
        m.box((0, 0.2, z), (0.36, 0.03, 0.09), "woodLight", bevel=0.012)
    return m


@model
def couch():
    """Lehne zur Kamera hin offen: Man sitzt mit Blick nach hinten zum Fernseher."""
    m = Model("couch")
    m.box((0, 0, 0.19), (0.96, 0.76, 0.22), "red", bevel=0.05)
    m.box((0, -0.3, 0.42), (0.96, 0.2, 0.52), "red", bevel=0.075)
    for x in (-0.41, 0.41):
        m.box((x, 0.02, 0.36), (0.16, 0.72, 0.26), "redDark", bevel=0.06)
    m.box((0, 0.07, 0.34), (0.64, 0.52, 0.14), "orange", bevel=0.05)
    m.box((0.15, -0.14, 0.5), (0.24, 0.1, 0.22), "gold", bevel=0.045, rot=(18, 0, 14))
    for x in (-0.4, 0.4):
        for y in (-0.28, 0.28):
            m.cyl((x, y, 0.04), 0.03, 0.08, "woodDark", sides=10, bevel=0)
    return m


@model
def console():
    m = Model("console")
    m.box((0, 0, 0.17), (0.84, 0.46, 0.26), "woodDark", bevel=0.02)
    m.box((0, 0, 0.32), (0.92, 0.52, 0.05), "wood", bevel=0.015)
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
    m = Model("arcade")
    for x in (-0.36, 0.36):
        # Seitenteile mit typischem Automaten-Profil
        profile = [(-0.36, 0.02), (0.32, 0.02), (0.32, 1.62), (-0.2, 1.62), (-0.26, 1.42), (-0.1, 1.34), (-0.02, 0.92), (-0.36, 0.78)]
        m.prism((x, 0, 0), profile, 0.06, "blueDark", rot=(0, 0, 90))
    m.box((0, -0.2, 0.39), (0.66, 0.24, 0.74), "blue", bevel=0)
    m.box((0, 0.1, 0.8), (0.66, 0.4, 1.56), "blueDark", bevel=0)
    m.box((0, -0.19, 0.84), (0.66, 0.33, 0.05), "black", bevel=0.01, rot=(20, 0, 0))
    m.box((0, -0.095, 1.13), (0.66, 0.03, 0.44), "black", bevel=0, rot=(-14, 0, 0))
    m.box((0, -0.115, 1.13), (0.54, 0.015, 0.34), "screen", bevel=0, rot=(-14, 0, 0))
    m.box((-0.1, -0.13, 1.17), (0.09, 0.01, 0.08), "neonPink", bevel=0, rot=(-14, 0, 0))
    m.box((0.12, -0.125, 1.06), (0.09, 0.01, 0.06), "signalRed", bevel=0, rot=(-14, 0, 0))
    m.box((0, -0.235, 1.52), (0.66, 0.03, 0.17), "neonPink", bevel=0, rot=(-16, 0, 0))
    m.prism((0, -0.26, 1.52), star(0, 0, 0.07), 0.02, "yellow", rot=(-16, 0, 0))
    m.cyl((-0.16, -0.22, 0.91), 0.012, 0.11, "metal", sides=8, bevel=0)
    m.ball((-0.16, -0.22, 0.98), 0.035, "red", detail=2)
    for i, c in enumerate(("yellow", "green", "red")):
        m.cyl((0.04 + i * 0.1, -0.22 - 0.02 * (i % 2), 0.88), 0.03, 0.03, c, rot=(20, 0, 0), sides=14, bevel=0.006)
    m.box((0, -0.325, 0.42), (0.2, 0.02, 0.26), "black", bevel=0.01)
    for x in (-0.045, 0.045):
        m.box((x, -0.337, 0.48), (0.03, 0.01, 0.05), "signalRed", bevel=0)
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
    m = Model("policeCar")
    m.box((0, 0, 0.36), (2.0, 0.84, 0.32), "white", bevel=0.09, segments=3)
    m.box((0, 0, 0.35), (2.02, 0.86, 0.1), "blue", bevel=0.02)
    m.box((-0.05, 0, 0.66), (1.06, 0.74, 0.36), "white", bevel=0.09, taper=0.8, segments=3)
    m.box((-0.05, -0.335, 0.66), (0.78, 0.03, 0.2), "black", bevel=0.01, rot=(-11, 0, 0))
    m.box((-0.05, 0.335, 0.66), (0.78, 0.03, 0.2), "black", bevel=0.01, rot=(11, 0, 0))
    m.box((-0.05, -0.345, 0.66), (0.05, 0.04, 0.22), "white", bevel=0, rot=(-11, 0, 0))
    m.box((0.44, 0, 0.67), (0.03, 0.56, 0.22), "black", bevel=0.01, rot=(0, -17, 0))
    m.box((-0.54, 0, 0.67), (0.03, 0.56, 0.22), "black", bevel=0.01, rot=(0, 17, 0))
    m.box((-0.05, 0, 0.87), (0.16, 0.5, 0.05), "greyDark", bevel=0.01)
    m.box((-0.05, -0.15, 0.92), (0.14, 0.2, 0.08), "signalBlue", bevel=0.02)
    m.box((-0.05, 0.15, 0.92), (0.14, 0.2, 0.08), "signalRed", bevel=0.02)
    for y in (-0.28, 0.28):
        m.box((-1.0, y, 0.4), (0.03, 0.16, 0.09), "signalRed", bevel=0.01)
        m.box((1.0, y, 0.4), (0.03, 0.16, 0.09), "lamp", bevel=0.01)
    for x in (-0.62, 0.62):
        for y in (-0.4, 0.4):
            m.cyl((x, y, 0.18), 0.18, 0.13, "black", rot=(90, 0, 0), sides=24, bevel=0.025)
            m.cyl((x, y * 1.02, 0.18), 0.1, 0.14, "metal", rot=(90, 0, 0), sides=18, bevel=0.01)
    return m


# ---------- Figuren ----------
# Teile: Body, Head, ArmL, ArmR, LegL, LegR – mit Drehpunkten an Hals, Schultern und Hüfte für die Animation im Spiel.

NECK, SHOULDER, HIP = 0.76, 0.69, 0.36


def on_head(azimuth, elevation, r=0.232):
    """Punkt auf dem Kopf: azimuth 0 = Gesicht, 90 = rechts (vom Betrachter), 180 = Hinterkopf."""
    a, e = math.radians(azimuth), math.radians(elevation)
    return (math.sin(a) * math.cos(e) * r, -math.cos(a) * math.cos(e) * r * 0.97, 0.99 + math.sin(e) * r)


def lock(m, c, azimuth, end, width=0.075, swirl=0.0, lift=0.016, start=78):
    """Eine Strähne vom Wirbel bis zum Haaransatz: am Ansatz breit, an der Spitze dünn."""
    pts, sizes = [], []
    for i in range(8):
        t = i / 7
        e = start + (end - start) * t
        bulge = lift * math.sin(math.pi * min(1, t * 1.15)) + 0.012 * t
        pts.append(on_head(azimuth + swirl * t * t, e, 0.232 + bulge))
        sizes.append(width * (0.55 + 0.45 * math.sin(math.pi * min(1, 0.25 + t * 0.6))) * (1 - max(0, t - 0.55) / 0.45 * 0.86))
    m.tube(pts, sizes, c, sides=10, flat=0.42)


def hair_base(m, c):
    """Glatter Unterbau: Hinterkopf und Seiten."""
    m.ball((0, 0.022, 1.0), 0.236, c, scale=(1.0, 0.97, 0.99), cut_below=0.075, rot=(20, 0, 0), detail=4)
    m.ball((0, 0.06, 0.975), 0.205, c, scale=(1.075, 0.9, 0.98), detail=4)


def hair_short(m, c):
    hair_base(m, c)
    # Pony, zur Seite gestrichen
    for azimuth, end, width, swirl in ((-52, 14, 0.07, -8), (-30, 24, 0.075, -12), (-6, 28, 0.08, -16), (20, 30, 0.08, -18), (44, 22, 0.075, 8), (64, 8, 0.065, 6)):
        lock(m, c, azimuth, end, width, swirl)
    # Seiten und Hinterkopf
    for azimuth, end in ((88, -8), (112, -26), (136, -36), (160, -40), (184, -42), (208, -40), (232, -34), (256, -24), (280, -6)):
        lock(m, c, azimuth, end, 0.072, 6, lift=0.02)
    # Wirbel oben
    m.tube([(0.0, 0.05, 1.2), (0.03, 0.04, 1.265), (0.085, 0.015, 1.285)], [0.034, 0.024, 0.003], c, sides=8)
    m.tube([(-0.01, 0.06, 1.2), (-0.02, 0.085, 1.262), (0.012, 0.115, 1.292)], [0.032, 0.02, 0.003], c, sides=8)


def hair_bob(m, c):
    hair_base(m, c)
    for azimuth, end, width, swirl in ((-46, 14, 0.075, -14), (-22, 24, 0.08, -12), (4, 26, 0.08, 10), (28, 22, 0.08, 14), (50, 10, 0.075, 14)):
        lock(m, c, azimuth, end, width, swirl)
    # Kinnlange Seiten, Spitzen nach innen
    for x in (-1, 1):
        for y, z, k in ((-0.055, 0.83, 1.0), (0.02, 0.81, 1.1), (0.1, 0.8, 1.1)):
            m.tube([(x * 0.13, y + 0.02, 1.17), (x * 0.235, y, 1.04), (x * 0.25, y, 0.93), (x * 0.215, y - 0.012, z)], [0.05 * k, 0.062 * k, 0.058 * k, 0.012], c, sides=10)
    for x in (-0.15, -0.075, 0.0, 0.075, 0.15):
        m.tube([(x * 0.7, 0.13, 1.17), (x, 0.235 - abs(x) * 0.35, 1.02), (x * 1.05, 0.245 - abs(x) * 0.35, 0.9), (x, 0.19 - abs(x) * 0.3, 0.79)], [0.055, 0.07, 0.064, 0.012], c, sides=10)


def hair_pony(m, c):
    hair_base(m, c)
    for azimuth, end, width, swirl in ((-58, 0, 0.065, 10), (-36, 18, 0.075, -14), (-12, 26, 0.08, -16), (14, 28, 0.08, 14), (38, 20, 0.075, 14), (60, 0, 0.065, -10)):
        lock(m, c, azimuth, end, width, swirl)
    for azimuth in (90, 120, 150, 180, 210, 240, 270):
        lock(m, c, azimuth, -14 if azimuth in (90, 270) else -28, 0.075, 0, lift=0.012)
    m.ball((0, 0.235, 1.12), 0.05, "pinkDark", scale=(1, 0.8, 1), detail=2)
    for x, y, z in ((-0.05, 0.33, 0.83), (0.0, 0.36, 0.78), (0.055, 0.32, 0.85)):
        m.tube([(0, 0.23, 1.12), (x * 0.8, 0.33, 1.13), (x * 1.3, 0.375, 1.0), (x, y, z)], [0.035, 0.062, 0.062, 0.005], c, sides=10)


def hair_bun(m, c):
    hair_base(m, c)
    for azimuth, end, swirl in ((-56, 2, -4), (-34, 18, -18), (-11, 28, -22), (12, 28, 22), (34, 18, 18), (56, 2, 4)):
        lock(m, c, azimuth, end, 0.075, swirl, lift=0.01)
    for azimuth in (90, 120, 150, 180, 210, 240, 270):
        lock(m, c, azimuth, -10 if azimuth in (90, 270) else -30, 0.075, 0, lift=0.01)
    m.ball((0, 0.07, 1.285), 0.1, c, scale=(1, 1, 0.9), detail=3)
    m.tube([(0.075 * math.cos(math.radians(a)), 0.065 + 0.075 * math.sin(math.radians(a)), 1.225) for a in range(0, 361, 24)], 0.018, "gold", sides=8)


def hair_under(m, c):
    """Unter einer Mütze: nur Seiten und Hinterkopf."""
    m.ball((0, 0.05, 0.97), 0.21, c, scale=(1.06, 0.92, 0.92), detail=4)
    for azimuth in (96, 124, 152, 180, 208, 236, 264):
        lock(m, c, azimuth, -12 if azimuth in (96, 264) else -34, 0.07, 0, lift=0.012, start=20)


def cap(m, c, badge=None):
    m.lathe((0, 0.012, 1.06), [(0.236, 0), (0.24, 0.06), (0.275, 0.12), (0.27, 0.155), (0.2, 0.185), (0.0, 0.2)], c, sides=32)
    m.lathe((0, 0.012, 1.06), [(0.243, 0.0), (0.246, 0.05)], "black", arc=(0, 360), sides=32)
    m.ball((0, -0.2, 1.07), 0.17, "black", scale=(1.0, 0.72, 0.14), rot=(14, 0, 0))
    if badge:
        m.ball((0, -0.262, 1.17), 0.034, badge, scale=(1, 0.5, 1), detail=2)


def person(name, skin, shirt, pants, shoe="white", hair=None, hat=None, apron=None, stripe=None, beard=None, glasses=False,
           belly=1.0, mask=None, hood=None, sleeves=None, extra=None):
    m = Model("Body")
    m.name = name
    # Rumpf: unten breiter, weiche Schultern
    m.lathe((0, 0, 0.31), [(0.1, 0), (0.158 * belly, 0.03), (0.168 * belly, 0.12), (0.155, 0.26), (0.135, 0.35), (0.085, 0.42), (0.05, 0.45)], shirt, sides=24)
    m.lathe((0, 0, 0.3), [(0.09, 0), (0.162 * belly, 0.02), (0.172 * belly, 0.09), (0.168 * belly, 0.095)], pants, sides=24)
    if stripe:
        m.lathe((0, 0, 0), [(0.1655 * belly, 0.49), (0.1605, 0.55)], stripe, arc=(0, 360), sides=32)
    if apron:
        # Latzschürze: liegt vorne am Körper an
        m.lathe((0, 0, 0), [(0.186, 0.27), (0.18, 0.34), (0.177, 0.44), (0.168, 0.5)], apron, arc=(-172, -8), sides=24)
        m.lathe((0, 0, 0), [(0.168, 0.5), (0.163, 0.57), (0.148, 0.65)], apron, arc=(-125, -55), sides=12)
        m.lathe((0, 0, 0), [(0.183, 0.355), (0.181, 0.425)], "gold", arc=(-108, -72), sides=8)
        for x in (-1, 1):
            m.tube([(x * 0.075, -0.13, 0.645), (x * 0.07, -0.07, 0.715), (x * 0.065, 0.03, 0.735)], 0.012, apron, sides=6)
    if extra:
        extra(m)

    m.part("Head", (0, 0, NECK))
    m.cyl((0, 0, 0.78), 0.05, 0.08, skin, sides=14, bevel=0)
    m.ball((0, 0, 0.99), 0.225, skin, scale=(1, 0.95, 0.98), detail=4)
    for x in (-1, 1):
        m.ball((x * 0.222, 0.0, 0.965), 0.042, skin, scale=(0.6, 0.9, 1.1), detail=2)
        m.ball((x * 0.082, -0.2, 0.985), 0.028, "eye", scale=(0.85, 0.5, 1.25), detail=2)
        m.ball((x * 0.076, -0.2155, 0.999), 0.0085, "white", detail=1)
        if not mask:
            m.ball((x * 0.135, -0.175, 0.92), 0.033, "blush", scale=(1.1, 0.35, 0.65), rot=(0, 0, x * 34), detail=2)
        if hair and not hood:
            m.box((x * 0.084, -0.208, 1.052), (0.05, 0.014, 0.013), beard or hair[1], bevel=0.005, rot=(12, x * 9, x * 20))
    if mask:
        m.ball((0, -0.105, 0.915), 0.145, mask, scale=(1.0, 0.86, 0.6), detail=3)
    else:
        m.ball((0, -0.224, 0.94), 0.02, skin, detail=2)
        # Lächeln
        m.tube([(0.045 * math.sin(math.radians(a)), -0.2085 + 0.006 * abs(a) / 50, 0.9 - 0.022 * math.cos(math.radians(a))) for a in range(-60, 61, 20)], 0.006, "redDark", sides=6)
    if beard:
        m.ball((0, -0.09, 0.875), 0.155, beard, scale=(1.05, 0.82, 0.62), detail=3)
        m.ball((0, -0.225, 0.915), 0.045, beard, scale=(1.5, 0.45, 0.5), detail=2)
    if glasses:
        for x in (-1, 1):
            m.tube([(x * 0.082 + 0.052 * math.cos(math.radians(a)), -0.228, 0.985 + 0.05 * math.sin(math.radians(a))) for a in range(0, 361, 24)], 0.0075, "black", sides=6)
        m.box((0, -0.23, 0.99), (0.06, 0.01, 0.012), "black", bevel=0)
    if hood:
        m.ball((0, 0.05, 1.0), 0.26, hood, scale=(1.0, 0.95, 1.0), detail=6)
        m.tube([(0.198 * math.sin(math.radians(a)), -0.118 - 0.012 * math.cos(math.radians(a)), 1.0 + 0.198 * math.cos(math.radians(a))) for a in range(0, 361, 15)], 0.02, hood, sides=8)
    elif hair:
        hair[0](m, hair[1])
    if hat:
        hat(m)

    sleeve = sleeves or shirt
    for side, x in (("L", -1), ("R", 1)):
        m.part("Arm" + side, (x * 0.155, 0, SHOULDER))
        m.ball((x * 0.16, 0, 0.66), 0.0585, sleeve, detail=2)
        m.cyl((x * 0.185, 0, 0.58), 0.05, 0.17, sleeve, top=0.058, sides=16, bevel=0, rot=(0, x * -12, 0))
        m.ball((x * 0.203, 0, 0.495), 0.0505, sleeve, detail=2)
        m.cyl((x * 0.21, 0, 0.455), 0.037, 0.07, skin, sides=14, bevel=0, rot=(0, x * -8, 0))
        m.ball((x * 0.217, -0.005, 0.405), 0.05, skin, scale=(0.9, 1.0, 1.1), detail=2)
    for side, x in (("L", -1), ("R", 1)):
        m.part("Leg" + side, (x * 0.082, 0, HIP))
        m.ball((x * 0.082, 0, 0.35), 0.077, pants, detail=2)
        m.cyl((x * 0.082, 0, 0.22), 0.062, 0.26, pants, top=0.076, sides=16, bevel=0)
        m.ball((x * 0.084, -0.04, 0.058), 0.077, shoe, scale=(0.92, 1.5, 0.78), detail=3, cut_below=-0.056)
    return m


@model
def player1():
    return person("player1", "skin", "red", "jeans", hair=(hair_short, "hairBrown"), sleeves="white")


@model
def player2():
    return person("player2", "skin", "blue", "khaki", hair=(hair_pony, "hairBlond"), stripe="white")


@model
def player3():
    return person("player3", "skinDark", "purple", "jeansDark", hair=(hair_short, "hairBlack"), stripe="gold")


@model
def customer1():
    return person("customer1", "skinTan", "teal", "jeansDark", hair=(hair_bob, "hairBrown"))


@model
def customer2():
    return person("customer2", "skin", "orange", "jeans", hair=(hair_short, "hairBlack"), glasses=True)


@model
def customer3():
    return person("customer3", "skinDark", "pink", "khaki", hair=(hair_bun, "hairBlack"), stripe="white")


@model
def employee():
    return person("employee", "skin", "cream", "jeansDark", hair=(hair_short, "hairRed"), apron="greenDark")


@model
def papa():
    return person("papa", "skin", "greenDark", "khaki", shoe="woodDark", hair=(hair_short, "hairGrey"), beard="hairGrey", glasses=True, belly=1.14)


@model
def police():
    def gear(m):
        m.cyl((0, 0, 0.41), 0.177, 0.045, "black", sides=24, bevel=0.005)
        m.box((0, -0.172, 0.41), (0.05, 0.02, 0.045), "gold", bevel=0.006)
        m.prism((-0.075, -0.15, 0.6), star(0, 0, 0.032), 0.02, "gold")
    return person("police", "skin", "blue", "navy", shoe="black", hair=(hair_under, "hairBrown"),
                  hat=lambda m: cap(m, "navy", "gold"), extra=gear)


@model
def forensic():
    return person("forensic", "skin", "white", "white", shoe="blueLight", hood="white", mask="blueLight")


# Teppiche, Flecken und Kunstrasen bleiben flache Bilder auf dem Boden.
