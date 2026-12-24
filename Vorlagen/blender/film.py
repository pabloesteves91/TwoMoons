"""Rendert die Zwischenfilme des Spiels (Assets/StreamingAssets/Film/<name>.mp4).

    python film.py <quelle der figuren> <ordner für die bilder> <einstellung> <figur 1-3> [start schritt breite samples]

Jede Einstellung besteht aus „entry“ Bildern Bewegung und danach einer Ruheschleife von 50 Bildern (24 Bilder/s),
von der nur jedes zweite Bild gerendert wird. film_video.py macht daraus die Videos.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_sets as f  # noqa: E402
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
import house  # noqa: E402
import kit  # noqa: E402

SHOTS = {}


def shot(entry=0, player=False):
    def register(function):
        SHOTS[function.__name__] = (function, entry, player)
        return function
    return register


def wave(frame, phase=0.0):
    return math.sin(2 * math.pi * (frame / f.LOOP + phase))


# ---------- Kinderzimmer ----------

@shot(entry=84)
def zimmer(s, player):
    """Die zwei Monde vor dem Fenster, die Kamera fährt ins Zimmer."""
    f.bedroom(s, door=0)
    s.camera((0.55, -1.7, 1.55), (0.45, 1.7, 1.62), 34, move=((0.9, -4.4, 1.75), 84))


@shot(player=True)
def wach(s, player):
    """Das Kind liegt wach im Bett."""
    f.bedroom(s, player)
    s.camera((-1.15, -1.25, 1.42), (-1.8, 0.95, 0.72), 50, focus=(-2.05, 0.9, 0.7))
    s.light("AREA", (-0.9, -1.2, 2.4), 26, (0.6, 0.7, 1), 0.7, (-2, 0.9, 0.6))


@shot(entry=126)
def tuer(s, player):
    """Papa kommt durch die Tür."""
    door = f.bedroom(s, door=0)
    papa = s.person("papa", (0.45, 0.2), -70)
    papa.walk([(2.4, 3.1), (2.42, 0.5), (1.7, 0.1), (0.55, 0.1)], 92, 18)

    def swing(frame):
        door.rotation_euler[2] = math.radians(82 * f.ease((frame - 4) / 26))
    s.updates.append(swing)
    s.camera((0.75, -3.9, 1.5), (1.25, 1, 1.15), 33, move=((1.35, -4.3, 1.6), 118), focus=(1.0, 0.4, 1.2))


@shot(player=True)
def geschichte(s, player):
    """Papa sitzt auf der Bettkante und erzählt."""
    f.bedroom(s, player)
    s.person("papa", (-0.62, 0.26, 0.02), -46, pose=f.gentle)
    s.camera((-0.75, -2.5, 1.62), (-1.2, 0.75, 0.86), 36, blur=4.5, focus=(-1.1, 0.4, 1.0))
    s.light("AREA", (-1.6, -1.8, 2.3), 24, (0.75, 0.75, 1), 0.8, (-1.6, 0.8, 0.6))


# ---------- Himmel ----------

@shot(entry=54)
def himmel(s, player):
    """Die zwei Monde schweben aufeinander zu (auch für die Titelkarte „Kapitel X“)."""
    s.sky((0, 14, 3), (26, 15), (0.16, 0.08, 0.34), (0.012, 0.018, 0.10), stars=130, star=0.022)
    red, gold = s.moons((0, 11, 5.6), (0, 11.4, 5.2), 1.05)
    m = kit.Model("Wald")
    s.trees(m, -8, 8.6, 6, 8, -0.7, 1.5, "navy", 34)
    s.trees(m, -6, 6.6, 4, 5, -1.0, 1.1, "black", 24)
    m.box((0, 6, -1), (20, 6, 0.8), "navy", bevel=0)
    m.build()

    def drift(frame):
        k = f.ease(frame / 54)
        red.location = (-9 + 7.75 * k, 11, 5.0 + 0.7 * k + 0.05 * wave(frame))
        gold.location = (9 - 7.75 * k, 11.4, 4.7 + 0.55 * k + 0.05 * wave(frame, 0.3))
    s.updates.append(drift)
    s.world((0.2, 0.2, 0.45), 0.7)
    s.light("AREA", (0, 2, 9), 500, (1, 0.62, 0.4), 4, (0, 6, 0))
    s.camera((0, -6, 1.7), (0, 11, 3.1), 34, blur=16)


@shot(entry=120, player=True)
def jahre(s, player):
    """Auf dem Hügel: Die Monde ziehen vorbei, aus dem Kind wird ein Erwachsener."""
    s.sky((0, 16, 4), (32, 18), (0.20, 0.10, 0.38), (0.012, 0.018, 0.10), stars=140, star=0.025)
    red, gold = s.moons((0, 13, 5), (0, 13.4, 5), 0.95)
    m = kit.Model("Huegel")
    m.ball((0, 1.5, -6), 6, "greenDark", detail=4)
    for i in range(70):
        a, r = random.uniform(0, 6.28), random.uniform(0.5, 2.6)
        x, y = r * math.cos(a), r * math.sin(a) + 0.4
        z = math.sqrt(max(0, 36 - x * x - (y - 1.5) ** 2)) - 6
        m.cyl((x, y, z + 0.05), 0.012, 0.13, "green", top=0.002, sides=5, rot=(random.uniform(-14, 14), random.uniform(-14, 14), 0))
    s.trees(m, -9, 9.5, 7, 9, -1.4, 1.7, "navy", 34)
    m.build()
    child = s.person(player, (0, 0.2, -0.13), 168, pose=f.look_up)

    def years(frame):
        k = min(1, frame / 120)
        child.root.scale = (0.6 + 0.4 * f.ease(k),) * 3
        for moon, offset in ((red, 0.0), (gold, 0.13)):
            # Zwei Durchgänge, der dritte endet hoch am Himmel.
            turn = 2.5 * (1 - (1 - k) ** 1.6) - offset + (0.13 if moon is gold else 0) * 1.0
            phase = turn % 1 if k < 1 else 0.5
            side = -1.5 if moon is red else 1.3
            moon.location = (-13 + 26 * phase + side, 13 if moon is red else 13.4, 1.0 + 4.9 * math.sin(math.pi * phase) + (0 if moon is red else -0.5))
    s.updates.append(years)
    s.world((0.16, 0.16, 0.4), 0.9)
    s.light("AREA", (0.5, 7, 6), 700, (1, 0.62, 0.42), 2, (0, 0, 1))
    s.light("AREA", (-3, -4, 4), 130, (0.5, 0.6, 1), 2, (0, 0, 1))
    s.camera((0, -4.9, 1.0), (0, 2, 1.75), 32, blur=5, focus=(0, 0.2, 1.2))


# ---------- 18. Geburtstag ----------

@shot(player=True)
def geburtstag(s, player):
    f.kitchen(s)
    s.person(player, (-1.0, -0.42), 52, shift=17)
    s.person("papa", (1.05, -0.42), -50, clip="Wave")
    s.camera((0.05, -4.0, 1.62), (0.05, 0.6, 1.12), 35, focus=(0.4, -0.3, 1.2))


@shot()
def schluessel(s, player):
    """Der alte Schlüssel in seiner Schachtel, am Anhänger zwei kleine Monde."""
    f.table_top(s)
    m = kit.Model("Schachtel")
    m.box((-0.02, 0, 0.02), (0.44, 0.27, 0.04), "purple", bevel=0.008)
    m.box((-0.02, 0, 0.042), (0.40, 0.23, 0.006), "cream", bevel=0.003)
    m.box((0.40, 0.10, 0.012), (0.44, 0.27, 0.04), "purple", bevel=0.008, rot=(0, 0, 24))
    m.box((0.40, 0.10, 0.034), (0.05, 0.27, 0.006), "gold", bevel=0.002, rot=(0, 0, 24))
    m.build()
    m = kit.Model("Schluessel")
    m.tube([(0.042 * math.cos(a / 24 * math.tau), 0.042 * math.sin(a / 24 * math.tau), 0) for a in range(25)], 0.009, "gold", sides=12)
    m.cyl((0.12, 0, 0), 0.009, 0.16, "gold", sides=14, rot=(0, 90, 0))
    m.cyl((0.05, 0, 0), 0.0145, 0.016, "gold", sides=14, rot=(0, 90, 0))
    for x, w in ((0.19, 0.05), (0.168, 0.036)):
        m.box((x, -w / 2, 0), (0.014, w, 0.011), "gold", bevel=0.002)
    m.tube([(0.018 * math.cos(a / 16 * math.tau) - 0.052, 0.018 * math.sin(a / 16 * math.tau) - 0.012, 0.004) for a in range(17)], 0.0026, "metal", sides=8)
    for x, y in ((-0.092, -0.052), (-0.03, -0.075)):
        m.tube([(-0.055, -0.03, 0.004), (x, y, 0.004)], 0.002, "metal", sides=6)
    m.ball((-0.108, -0.066, 0.012), 0.027, "orange", detail=4)
    m.ball((-0.022, -0.094, 0.01), 0.023, "yellow", detail=4)
    chain = m.build()[0]
    chain.location, chain.rotation_euler = (-0.06, 0.02, 0.056), (0, 0, math.radians(12))
    s.light("AREA", (0.6, 0.4, 0.9), 9, (1, 0.9, 0.75), 0.3, (0, 0, 0))
    s.camera((0, -0.5, 0.62), (0.01, -0.035, 0.0), 38, blur=6)


@shot()
def papa_muede(s, player):
    """Papa lächelt, hinter ihm die Tablettendosen."""
    f.kitchen(s)
    s.person("papa", (1.15, 0.1), -22, pose=lambda a, b: f.characters.turn(a, ["Neck"], "Neck", 6 + 3 * b))
    s.camera((1.05, -1.75, 1.5), (1.45, 0.6, 1.42), 46, blur=5, focus=(1.15, 0.0, 1.6))


# ---------- Der alte Laden ----------

@shot(entry=104, player=True)
def laden_alt(s, player):
    f.street(s, night=False, old=True)
    s.person("papa", (0.95, -1.0), -42).walk([(-4.4, -1.25), (-2.6, -1.3), (-0.8, -1.2), (0.95, -1.0)], 104)
    s.person(player, (-0.05, -1.35), 62, shift=20).walk([(-5.5, -1.45), (-3.6, -1.6), (-1.8, -1.55), (-0.05, -1.35)], 104)
    s.camera((-0.6, -7.2, 1.75), (0.0, 0, 1.72), 34, move=((-1.5, -7.8, 1.9), 104), focus=(0.4, -1.1, 1.3))


@shot()
def papa_laden(s, player):
    """Papa nah, hinter ihm die vernagelte Tür."""
    f.street(s, night=False, old=True)
    s.person("papa", (0.95, -1.0), -32)
    s.camera((0.35, -2.85, 1.6), (0.8, 0, 1.52), 44, focus=(0.95, -1.05, 1.65))


@shot(entry=96, player=True)
def laden_leer(s, player):
    f.shop(s, "empty")
    s.prop("box", (0.75, 0.35, 0), yaw=14, scale=1.1)
    s.person("papa", (-0.35, 0.25), -58).walk([(-4.3, -1.3), (-2.8, -1.0), (-1.4, 0.0), (-0.35, 0.25)], 92)
    s.person(player, (-1.3, -0.35), 58, shift=20).walk([(-5.4, -1.7), (-3.9, -1.6), (-2.4, -0.7), (-1.3, -0.35)], 92, 4)
    dust = s.glow((1, 0.9, 0.7), 1.2)
    grains = [(s.ball((0, 0, 0), random.uniform(0.004, 0.009), dust, 1), random.uniform(-1.6, 1.6), random.uniform(-1.6, 1.5), random.uniform(0.3, 2.3), random.random()) for _ in range(60)]

    def dance(frame):
        for grain, x, y, z, p in grains:
            grain.location = (x + 0.05 * wave(frame, p), y, z + 0.06 * wave(frame, p * 3))
    s.updates.append(dance)
    s.camera((0.1, -4.5, 1.65), (0.05, 1, 1.18), 30, move=((0.7, -4.9, 1.75), 96), focus=(-0.6, 0.1, 1.2))


# ---------- Abend im Laden und Telefon ----------

@shot(player=True)
def abend(s, player):
    """Nach Ladenschluss hinter der Theke, das Handy leuchtet."""
    f.shop(s, "night")
    s.person(player, (-2.85, 1.02), 10, pose=f.lean)
    m = kit.Model("Handy")
    m.box((-2.52, 0.12, 1.012), (0.09, 0.18, 0.014), "black", bevel=0.006, rot=(0, 0, 18))
    m.box((-2.52, 0.12, 1.021), (0.078, 0.16, 0.003), "screen", bevel=0, rot=(0, 0, 18))
    m.build()
    s.light("POINT", (-2.52, 0.12, 1.12), 1.2, (0.4, 0.75, 1), 0.05)
    s.camera((-1.35, -2.6, 1.62), (-2.05, 0.9, 1.3), 36, focus=(-2.85, 0.9, 1.5))
    s.light("AREA", (-2.2, -0.9, 1.9), 20, (1, 0.74, 0.45), 0.6, (-2.85, 1.0, 1.5))


def armchair(s, cough):
    f.living_room(s)
    papa = s.person("papa", (0, -0.16, 0.06), -6, pose=f.phone(cough))
    m = kit.Model("Hoerer")
    m.box((0, 0, 0), (0.028, 0.085, 0.17), "black", bevel=0.01)
    m.box((0.016, 0, 0), (0.003, 0.074, 0.15), "screen", bevel=0)
    handset = m.build()[0]

    def follow(frame):
        hand = papa.hand("R")
        handset.location = (hand.x + 0.03, hand.y - 0.01, hand.z + 0.05)
        handset.rotation_euler = (math.radians(-18), 0, 0)
    s.updates.append(follow)
    s.camera((0.75, -2.35, 1.4), (0.02, 0.2, 0.98), 36, focus=(0, -0.2, 1.2))


@shot()
def telefon(s, player):
    armchair(s, False)


@shot()
def husten(s, player):
    armchair(s, True)


# ---------- Licht im Fenster ----------

@shot()
def licht(s, player):
    """Von der anderen Straßenseite: Papa von hinten, der Laden leuchtet."""
    f.street(s, night=True)
    s.person("papa", (1.75, -5.6), 192)
    s.camera((2.0, -9.4, 1.75), (0.1, 0, 2.4), 32, blur=5, focus=(0, -0.5, 2))


@shot()
def papa_nacht(s, player):
    """Papas Gesicht im warmen Licht."""
    f.street(s, night=True)
    s.person("papa", (-0.55, -1.75), -28)
    s.camera((-1.35, -3.55, 1.6), (-0.3, 0, 1.55), 42, focus=(-0.55, -1.8, 1.65))
    s.light("AREA", (-2.6, -3.6, 1.9), 60, (1, 0.7, 0.4), 0.8, (-0.55, -1.75, 1.6))


@shot(entry=112)
def heimweg(s, player):
    """Papa geht langsam nach Hause."""
    f.street(s, night=True)
    s.person("papa", (5.6, -1.2), 90).walk([(-0.9, -1.35), (1.2, -1.3), (3.4, -1.25), (5.6, -1.2)], 110)
    s.camera((0.6, -7.0, 1.7), (1.1, 0, 1.85), 32, focus=(1, -1.2, 1.3))


# ---------- Briefe ----------

def lines(m, x, y, z, width, rows, color="greyDark", step=0.032):
    for i in range(rows):
        w = width * (1 - 0.35 * ((i * 7) % 5) / 5)
        m.box((x - width / 2 + w / 2, y - i * step, z), (w, 0.005, 0.0012), color, bevel=0)


def two_moons(m, x, y, z, r):
    m.cyl((x - r * 0.75, y, z), r, 0.003, "orange", sides=40, bevel=0)
    m.cyl((x + r * 0.85, y - r * 0.3, z + 0.001), r * 0.82, 0.003, "gold", sides=40, bevel=0)


def desk_camera(s):
    s.camera((0, -0.72, 0.92), (0, -0.055, 0), 38, blur=7)


@shot()
def brief(s, player):
    """Papas Brief mit den alten Fotos."""
    f.table_top(s)
    m = kit.Model("Brief")
    m.box((-0.2, 0.06, 0.004), (0.34, 0.24, 0.008), "carton", bevel=0.002, rot=(0, 0, 9))
    m.box((-0.1, -0.03, 0.011), (0.25, 0.34, 0.003), "cream", bevel=0, rot=(0, 0, -4))
    lines(m, -0.1, 0.09, 0.0135, 0.19, 8)
    m.build()
    # Foto: Papa hinter der Theke, das Kind auf dem Arm hält eine Karte hoch.
    m = kit.Model("Foto")
    m.box((0, 0, 0), (0.25, 0.29, 0.004), "white", bevel=0.001)
    m.box((0, 0.02, 0.0025), (0.21, 0.2, 0.001), "wall", bevel=0)
    m.box((-0.055, 0.075, 0.0032), (0.08, 0.05, 0.001), "woodLight", bevel=0)
    for i in range(4):
        m.box((-0.085 + i * 0.02, 0.078, 0.004), (0.014, 0.03, 0.001), ("red", "gold", "teal", "purple")[i], bevel=0)
    m.box((-0.012, -0.012, 0.004), (0.075, 0.1, 0.001), "green", bevel=0)
    m.cyl((-0.012, 0.062, 0.0045), 0.026, 0.001, "skin", sides=28, bevel=0)
    m.cyl((-0.012, 0.075, 0.0052), 0.024, 0.001, "hairBrown", sides=28, bevel=0)
    m.cyl((-0.012, 0.055, 0.0058), 0.0215, 0.001, "skin", sides=28, bevel=0)
    m.box((0.042, 0.005, 0.0055), (0.042, 0.055, 0.001), "gold", bevel=0)
    m.cyl((0.042, 0.05, 0.006), 0.021, 0.001, "hairBlond", sides=28, bevel=0)
    m.cyl((0.042, 0.044, 0.0068), 0.018, 0.001, "skin", sides=28, bevel=0)
    m.box((0.068, 0.045, 0.0062), (0.01, 0.055, 0.001), "skin", bevel=0, rot=(0, 0, -12))
    m.box((0.075, 0.085, 0.0072), (0.026, 0.036, 0.001), "red", bevel=0, rot=(0, 0, -10))
    m.box((0, -0.06, 0.0072), (0.21, 0.045, 0.001), "woodRed", bevel=0)
    for face in ((-0.02, 0.057), (-0.004, 0.057), (0.036, 0.046), (0.048, 0.046)):
        m.cyl((*face, 0.0076), 0.0023, 0.001, "eye", sides=10, bevel=0)
    photo = m.build()[0]
    photo.location, photo.rotation_euler = (0.16, -0.03, 0.018), (0, 0, math.radians(-8))
    desk_camera(s)


@shot()
def notizbuch(s, player):
    f.table_top(s)
    m = kit.Model("Notizbuch")
    m.box((0, 0, 0.008), (0.62, 0.42, 0.016), "woodRed", bevel=0.006)
    for side in (-1, 1):
        m.box((side * 0.148, 0, 0.024), (0.29, 0.39, 0.022), "cream", bevel=0.006, rot=(0, side * 2.5, 0))
    z = 0.043
    lines(m, -0.15, 0.15, z, 0.21, 4)
    # Skizzen: Figur und Turnierplan
    m.tube([(-0.21, -0.02, z), (-0.21, -0.08, z), (-0.235, -0.13, z)], 0.0022, "greyDark", sides=6)
    m.tube([(-0.21, -0.08, z), (-0.185, -0.13, z)], 0.0022, "greyDark", sides=6)
    m.tube([(-0.245, -0.045, z), (-0.175, -0.045, z)], 0.0022, "greyDark", sides=6)
    m.cyl((-0.21, 0.0, z), 0.021, 0.002, "greyDark", sides=24, bevel=0)
    for y in (0.0, -0.05, -0.10):
        m.tube([(-0.13, y, z), (-0.085, y, z), (-0.085, y - 0.025, z), (-0.05, y - 0.025, z)], 0.0018, "blueDark", sides=6)
    two_moons(m, 0.15, 0.075, z, 0.058)
    lines(m, 0.15, -0.045, z, 0.21, 4)
    m.cyl((0.4, -0.02, 0.012), 0.009, 0.3, "gold", rot=(90, 0, 16), sides=6)
    m.build()
    desk_camera(s)


@shot()
def einladung(s, player):
    f.table_top(s)
    m = kit.Model("Einladung")
    m.box((-0.03, 0.05, 0.004), (0.58, 0.36, 0.008), "gold", bevel=0.002, rot=(0, 0, 7))
    m.box((0, 0, 0.012), (0.36, 0.46, 0.005), "cream", bevel=0, rot=(0, 0, -3))
    m.build()
    m = kit.Model("Text")
    for x, y, w, h in ((0, 0.205, 0.32, 0.004), (0, -0.205, 0.32, 0.004), (-0.158, 0, 0.004, 0.41), (0.158, 0, 0.004, 0.41)):
        m.box((x, y, 0), (w, h, 0.0015), "gold", bevel=0)
    m.box((0, 0.155, 0), (0.2, 0.016, 0.0015), "redDark", bevel=0)
    lines(m, 0, 0.11, 0, 0.25, 5)
    # Goldenes Siegel mit zwei Monden
    m.lathe((0, -0.105, 0), [(0.0, 0.0), (0.074, 0.0), (0.078, 0.007), (0.068, 0.014), (0.058, 0.010), (0.0, 0.010)], "gold", sides=36)
    m.cyl((-0.018, -0.1, 0.012), 0.027, 0.005, "orange", sides=32, bevel=0.001)
    m.cyl((0.021, -0.112, 0.013), 0.022, 0.005, "yellow", sides=32, bevel=0.001)
    paper = m.build()[0]
    paper.location, paper.rotation_euler = (0, 0, 0.0155), (0, 0, math.radians(-3))
    desk_camera(s)


# ---------- Voller Laden ----------

GUESTS = ["guest01", "guest04", "guest05", "guest07", "guest03", "guest09", "guest12", "guest02"]


@shot(entry=96)
def traum(s, player):
    """Der Traum vom eigenen Laden: Regale voller Karten, zufriedene Kunden."""
    f.shop(s, "day")
    s.person("guest04", (1.75, 0.95), 165, clip="Interact", shift=9)
    s.person("guest05", (3.0, 0.75), 205)
    s.person("guest01", (-1.7, -0.75), 150, clip="Wave", shift=20)
    s.person("employee", (-2.95, 1.05), 12, clip="Wave")
    s.person("guest07", (0.3, 0.55), -30, pose=f.hold).walk([(3.4, -0.4), (2.4, -0.5), (1.2, 0.2), (0.3, 0.55)], 90)
    s.camera((0.3, -4.4, 1.7), (0.15, 1, 1.2), 30, move=((0.9, -5.0, 1.9), 96), focus=(0.3, 0.5, 1.2))


@shot(player=True)
def kasse(s, player):
    """Papa hilft an der Kasse."""
    f.shop(s, "day")
    s.person("papa", (-2.75, 1.05), 14, clip="Wave")
    s.person(player, (-0.85, -0.7), -118, shift=13)
    s.camera((-0.9, -3.3, 1.65), (-1.75, 0.8, 1.22), 34, focus=(-2.3, 0.6, 1.4))


def bunting(m, y, z):
    for i in range(22):
        x = -4.1 + i * 0.39
        if abs(x) < 1.7:
            continue  # hier hängt das Banner
        m.prism((x, y, z - 0.16 * math.sin(math.pi * ((i % 5.5) / 5.5))), [(-0.12, 0.12), (0.12, 0.12), (0, -0.16)], 0.012, ("red", "gold", "teal", "purple", "orange")[i % 5])


def hall(s):
    f.shop(s, "day")
    m = kit.Model("Fest")
    bunting(m, 2.0, 2.94)
    m.box((0, 2.04, 2.72), (3.1, 0.05, 0.42), "redDark", bevel=0.01)
    m.box((0, 1.15, 0.12), (1.7, 1.1, 0.24), "woodRed", bevel=0.02)
    m.box((0, 0.59, 0.2), (1.7, 0.02, 0.05), "gold", bevel=0)
    m.build()
    s.text("STADTTURNIER", (0, 2.0, 2.72), 0.3, (1, 0.72, 0.2))


@shot(player=True)
def turnier(s, player):
    """Die Siegerin hält den Pokal hoch, alle jubeln."""
    hall(s)
    winner = s.person("guest01", (0, 1.05, 0.24), 0, pose=f.cheer)
    trophy = s.prop("trophy", (0, 0, 0), scale=1.0)

    def lift(frame):
        trophy.location = (winner.hand("L") + winner.hand("R")) / 2 + f.Vector((0, 0, 0.02))
    s.updates.append(lift)
    for i, (name, x, y, facing) in enumerate((("guest04", -1.45, 0.75, 60), ("guest05", 1.5, 0.8, -62), ("guest07", -2.2, 0.1, 100), ("guest03", 2.3, 0.2, -100),
                                               ("guest09", 1.35, -0.75, -150), ("guest12", -1.75, -1.0, 140))):
        s.person(name, (x, y), facing, pose=f.cheer, shift=(i * 19) % 50)
    s.person("papa", (0.5, -0.95), 205, pose=f.cheer, shift=8)
    s.person(player, (-0.55, -1.05), 150, pose=f.cheer, shift=31)
    s.camera((0.15, -4.5, 1.9), (0.05, 1, 1.35), 31, blur=4, focus=(0, 0.6, 1.6))


def golden_box(open_angle):
    m = kit.Model("Kaestchen")
    m.box((0, 0, 0.045), (0.3, 0.22, 0.09), "gold", bevel=0.012)
    m.box((0, 0, 0.088), (0.26, 0.18, 0.012), "redDark", bevel=0)
    m.box((0, -0.113, 0.06), (0.05, 0.012, 0.045), "orange", bevel=0.005)
    m.part("Deckel", (0, 0.11, 0.09))
    m.box((0, 0, 0.115), (0.31, 0.23, 0.05), "gold", bevel=0.014)
    two_moons(m, 0, 0.01, 0.141, 0.042)
    root = bpy.data.objects.new("Kaestchen", None)
    bpy.context.scene.collection.objects.link(root)
    for part in m.build():
        part.parent = root
        if part.name.startswith("Deckel"):
            part.rotation_euler[0] = math.radians(open_angle)
    return root


@shot()
def kaestchen(s, player):
    """Die Frau vom Hersteller mit dem goldenen Kästchen."""
    hall(s)
    lady = s.person("guest10", (0, 0.15), -8, pose=f.hold)
    casket = golden_box(0)

    def carry(frame):
        casket.location = (lady.hand("L") + lady.hand("R")) / 2 + f.Vector((0, -0.03, -0.015))
        casket.rotation_euler[2] = math.radians(-8)
    s.updates.append(carry)
    for i, (name, x, y, facing) in enumerate((("guest04", -1.5, 1.3, 25), ("guest05", 1.4, 1.25, -28), ("guest07", -0.75, 1.5, 12), ("guest01", 0.8, 1.45, -14))):
        s.person(name, (x, y), facing, shift=(i * 17) % 50)
    s.camera((-0.25, -1.95, 1.62), (0.02, 0.3, 1.36), 40, blur=3.2, focus=(0, 0, 1.35))


@shot()
def legende(s, player):
    """Das offene Kästchen unter den zwei Monden; die Karte selbst zeichnet das Spiel darüber."""
    s.sky((0, 14, 1.5), (26, 13), (0.22, 0.10, 0.36), (0.012, 0.018, 0.10), stars=140, star=0.022)
    s.moons((-4.0, 11, 2.9), (4.0, 11.4, 2.7), 1.1)
    m = kit.Model("Tisch")
    m.cyl((0, 0, -0.03), 0.75, 0.06, "purpleDark", sides=48)
    m.cyl((0, 0, -0.2), 0.7, 0.3, "purple", sides=48)
    m.build()
    golden_box(-105).scale = (1.5,) * 3
    sparks = [(s.ball((0, 0, 0), random.uniform(0.003, 0.007), gleam, 1), random.uniform(-0.32, 0.32), random.uniform(0.2, 0.95), random.random())
              for gleam in [s.glow((1, 0.78, 0.3), 5)] for _ in range(45)]

    def float_up(frame):
        for spark, x, z, p in sparks:
            spark.location = (x + 0.02 * wave(frame, p), 0.05 + 0.2 * p, z + 0.03 * wave(frame, p * 5))
    s.updates.append(float_up)
    s.world((0.2, 0.16, 0.42), 0.8)
    s.light("POINT", (0, 0, 0.24), 10, (1, 0.72, 0.28), 0.08)
    s.light("AREA", (-1, -2, 1.6), 25, (1, 0.7, 0.5), 1, (0, 0, 0.1))
    s.camera((0, -3.4, 0.75), (0, 0, 0.5), 38, blur=6, focus=(0, -0.1, 0.15))


@shot(player=True)
def finale(s, player):
    """Die beiden vor dem erleuchteten Laden, darüber die zwei Monde."""
    f.street(s, night=True, moons=10.6)
    s.person("papa", (0.62, -3.0), -26)
    s.person(player, (-0.42, -3.1), 30, shift=21)
    s.camera((0.1, -8.6, 0.95), (0.1, 0, 2.75), 31, blur=4, focus=(0.1, -2.9, 1.3))
    s.light("AREA", (-2.2, -6.2, 2.6), 60, (1, 0.72, 0.45), 1, (0.1, -3, 1.4))


def frame_player(scene, root):
    bpy.context.view_layer.update()
    corners = [root.matrix_world @ f.Vector((x, y, z)) for x in (-0.65, 0.65) for y in (-0.65, 0.65) for z in (-0.12, 2.35)]
    points = [world_to_camera_view(scene, scene.camera, c) for c in corners]

    def span(values):
        # Steht die Figur (fast) außerhalb des Bildes, bleibt ein schmaler Streifen: Leere Ausschnitte lehnt Blender ab.
        low, high = min(max(min(values), 0), 0.94), max(min(max(values), 1), 0.06)
        return low, max(high, low + 0.06)

    render = scene.render
    render.border_min_x, render.border_max_x = span([p.x for p in points])
    render.border_min_y, render.border_max_y = span([p.y for p in points])


def main():
    source, out, name, player = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3], int(sys.argv[4])
    start, step, width, samples = (int(v) for v in sys.argv[5:9]) if len(sys.argv) > 8 else (0, 1, 1280, 5)
    function, entry, _ = SHOTS[name]
    s = f.Stage(source)
    function(s, f"player{player}")
    scene, render = s.scene, s.scene.render
    # Figur 2 und 3: nur der Ausschnitt um die Figur, film_video.py setzt ihn in die Bilder von Figur 1.
    render.use_border = player > 1
    render.film_transparent = False
    render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = samples, True, 2
    scene.cycles.sample_clamp_indirect = 4
    scene.cycles.denoising_prefilter, scene.cycles.denoising_quality = "FAST", "BALANCED"
    render.use_persistent_data = True
    render.threads_mode, render.threads = "FIXED", int(os.environ.get("FILM_THREADS", 1))
    render.resolution_x, render.resolution_y = width, width * 9 // 16
    scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure = "AgX", "AgX - Punchy", 1.0
    os.makedirs(out, exist_ok=True)
    frames = [*range(entry), *range(entry, entry + f.LOOP, 2)]
    if step < 0:
        frames, start, step = [entry + (0 if step == -1 else -entry // -2 - entry)], 0, 1  # Probebild am Ende bzw. in der Mitte
    for frame in frames[start::step]:
        path = os.path.join(out, f"{frame:04d}.png")
        if os.path.exists(path):
            continue
        for update in s.updates:
            update(frame)
        if player > 1:
            frame_player(scene, s.people[f"player{player}"])
        # Nach einem Abbruch darf kein halbes Bild liegen bleiben.
        render.filepath = os.path.join(out, f"tmp{start}.png")
        bpy.ops.render.render(write_still=True)
        os.replace(render.filepath, path)


if __name__ == "__main__":
    main()
