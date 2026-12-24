"""Bühne für die Zwischenfilme: Licht, Kamera, Figuren und die Kulissen (Kinderzimmer, Küche, Laden, Straße …).

1 Einheit = 1 Meter, Figuren sind 1,85 m groß. Blickrichtung 0° = zur Kamera (−Y), 90° = nach rechts (+X).
"""
import math
import os
import random
import tempfile

import kit
import bpy
import characters
import house
import models
from mathutils import Matrix, Vector

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Art")
LOOP = 50  # Länge der Ruhebewegungen in Bildern


class Stage:
    def __init__(self, source):
        self.source = source
        kit.reset()
        self.scene = bpy.context.scene
        self.link = self.scene.collection.objects.link
        self.updates = []
        self.people = {}
        random.seed(4)
        image = kit.write_palette(os.path.join(tempfile.mkdtemp(), "palette.png"))
        for name, material in kit.materials().items():
            tree = material.node_tree
            shader = tree.nodes["Principled BSDF"]
            texture = tree.nodes.new("ShaderNodeTexImage")
            texture.image, texture.interpolation = image, "Closest"
            tree.links.new(texture.outputs[0], shader.inputs["Base Color"])
            shader.inputs["Roughness"].default_value = 0.75
            shader.inputs["Specular IOR Level"].default_value = 0  # matt; spart ein Drittel der Rechenzeit
            if name == "Glow":
                tree.links.new(texture.outputs[0], shader.inputs["Emission Color"])
                shader.inputs["Emission Strength"].default_value = 2.5
            if name == "Glass":
                shader.inputs["Alpha"].default_value = 0.18

    # ---------- Licht, Kamera ----------

    def world(self, color, strength):
        world = bpy.data.worlds.new("Welt")
        world.use_nodes = True
        self.scene.world = world
        inputs = world.node_tree.nodes["Background"].inputs
        inputs[0].default_value, inputs[1].default_value = (*color, 1), strength

    def light(self, kind, at, energy, color=(1, 1, 1), size=0.1, to=None):
        data = bpy.data.lights.new("Licht", kind)
        data.energy, data.color = energy, color
        obj = bpy.data.objects.new("Licht", data)
        obj.location = at
        self.link(obj)
        if kind == "AREA":
            data.size = size
        elif kind == "SUN":
            data.angle = size
        else:
            data.shadow_soft_size = size
        if to:
            obj.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        return obj

    def camera(self, at, to, lens=35, blur=2.8, focus=None, move=None):
        """move = (Startpunkt, Bilder): Die Kamera fährt von dort weich an ihren Platz."""
        data = bpy.data.cameras.new("Kamera")
        data.lens = lens
        obj = bpy.data.objects.new("Kamera", data)
        self.link(obj)
        self.scene.camera = obj
        data.dof.use_dof = True
        data.dof.aperture_fstop = blur

        def update(frame):
            here = Vector(at)
            if move:
                here = Vector(move[0]).lerp(here, ease(frame / move[1]))
            obj.location = here
            obj.rotation_euler = (Vector(to) - here).to_track_quat("-Z", "Y").to_euler()
            data.dof.focus_distance = (Vector(focus or to) - here).length
        self.updates.append(update)

    def glow(self, color, strength, craters=None):
        """Selbstleuchtendes Material, mit craters als Mondoberfläche."""
        material = bpy.data.materials.new("Leuchten")
        material.use_nodes = True
        tree = material.node_tree
        tree.nodes.clear()
        emission = tree.nodes.new("ShaderNodeEmission")
        emission.inputs[0].default_value, emission.inputs[1].default_value = (*color, 1), strength
        tree.links.new(emission.outputs[0], tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
        if craters:
            cells, ramp, place = (tree.nodes.new("ShaderNode" + n) for n in ("TexVoronoi", "ValToRGB", "TexCoord"))
            cells.inputs["Scale"].default_value = 2.6
            low, high = ramp.color_ramp.elements
            low.color, low.position, high.color, high.position = (*craters, 1), 0.32, (*color, 1), 0.36
            tree.links.new(place.outputs["Object"], cells.inputs["Vector"])
            tree.links.new(cells.outputs["Distance"], ramp.inputs[0])
            tree.links.new(ramp.outputs[0], emission.inputs[0])
        return material

    def ball(self, at, radius, material, detail=5):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=1, location=at)
        obj = bpy.context.object
        obj.scale = (radius,) * 3
        obj.data.materials.append(material)
        bpy.ops.object.shade_smooth()
        return obj

    def moons(self, red, gold, size=0.6):
        return (self.ball(red, size, self.glow((0.95, 0.12, 0.02), 0.62, (0.42, 0.05, 0.015))),
                self.ball(gold, size * 0.82, self.glow((1, 0.6, 0.1), 0.78, (0.6, 0.32, 0.06))))

    def sky(self, center, size, low=(0.10, 0.07, 0.30), high=(0.012, 0.018, 0.10), stars=60, star=0.015):
        bpy.ops.mesh.primitive_plane_add(size=1, location=center, rotation=(math.pi / 2, 0, 0))
        plane = bpy.context.object
        plane.scale = (*size, 1)
        material = self.glow(low, 1)
        tree = material.node_tree
        place, split, ramp = (tree.nodes.new("ShaderNode" + n) for n in ("TexCoord", "SeparateXYZ", "ValToRGB"))
        bottom, top = ramp.color_ramp.elements
        bottom.color, bottom.position, top.color, top.position = (*low, 1), 0.3, (*high, 1), 0.8
        tree.links.new(place.outputs["Generated"], split.inputs[0])
        tree.links.new(split.outputs[1], ramp.inputs[0])
        tree.links.new(ramp.outputs[0], tree.nodes["Emission"].inputs[0])
        plane.data.materials.append(material)
        white = self.glow((1, 0.97, 0.85), 4)
        for _ in range(stars):
            at = (center[0] + size[0] * random.uniform(-0.48, 0.48), center[1] - 0.4, center[2] + size[1] * random.uniform(-0.2, 0.48))
            self.ball(at, star * random.uniform(0.6, 1.6), white, 1)

    def trees(self, m, x0, x1, y0, y1, ground=0.0, size=1.0, color="navy", count=26):
        for i in range(count):
            x, y, h = x0 + (x1 - x0) * i / count, random.uniform(y0, y1), random.uniform(0.7, 1.5) * size
            for k in range(3):
                m.cyl((x, y, ground + h * 0.35 * k + h * 0.25), (0.34 - 0.09 * k) * size, h * 0.5, color, top=0.02, sides=7)

    # ---------- Figuren und Dinge ----------

    def person(self, name, at, facing=0, clip="Idle_Neutral", pose=None, scale=1.0, shift=0):
        return Person(self, name, at, facing, clip, pose, scale, shift)

    def prop(self, name, at, yaw=0, scale=1.25):
        """Ein Möbel aus dem Spiel (models.py)."""
        root = bpy.data.objects.new(name, None)
        self.link(root)
        for part in models.MODELS[name]().build():
            part.parent = root
        root.location, root.rotation_euler[2], root.scale = at, math.radians(yaw), (scale,) * 3
        return root

    def picture(self, file, at, size, rotation=(90, 0, 0), strength=1.0):
        """Bild aus dem Spiel (Logo, Karte) auf einer leuchtenden oder matten Fläche."""
        bpy.ops.mesh.primitive_plane_add(size=1, location=at, rotation=[math.radians(r) for r in rotation])
        plane = bpy.context.object
        plane.scale = (*size, 1)
        material = bpy.data.materials.new("Bild")
        material.use_nodes = True
        tree = material.node_tree
        shader, texture = tree.nodes["Principled BSDF"], tree.nodes.new("ShaderNodeTexImage")
        texture.image = bpy.data.images.load(os.path.abspath(os.path.join(ART, file)))
        for socket in ("Base Color", "Emission Color"):
            tree.links.new(texture.outputs[0], shader.inputs[socket])
        tree.links.new(texture.outputs[1], shader.inputs["Alpha"])
        shader.inputs["Emission Strength"].default_value = strength
        plane.data.materials.append(material)
        return plane

    def text(self, words, at, size, color):
        curve = bpy.data.curves.new("Schrift", "FONT")
        curve.body, curve.size, curve.extrude, curve.align_x, curve.align_y = words, size, 0.012, "CENTER", "CENTER"
        obj = bpy.data.objects.new("Schrift", curve)
        obj.location, obj.rotation_euler = at, (math.pi / 2, 0, 0)
        obj.data.materials.append(self.glow(color, 0.9))
        self.link(obj)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def breathe(pose):
    """Haltung mit leichtem Atmen als Schleife: pose(armature, 0…1)."""
    return [(1, lambda a: pose(a, 0)), (1 + LOOP // 2, lambda a: pose(a, 1)), (1 + LOOP, lambda a: pose(a, 0))]


class Person:
    def __init__(self, stage, name, at, facing, clip, pose, scale, shift):
        known = set(bpy.data.actions)
        self.armature, self.body = characters.character(stage.source, name)
        self.actions = {}
        for action in bpy.data.actions:
            if action not in known:
                self.actions[action.name.split("|")[-1].split(".")[0]] = action
        self.root = bpy.data.objects.new(name, None)
        stage.link(self.root)
        self.armature.parent = self.root
        stage.people[name] = self.root
        self.root.scale = (scale,) * 3
        self.scale, self.shift = scale, shift
        self.path = None
        self.place(at, facing)
        self.clip = characters.make_clip(self.armature, self.actions["Idle"], "Haltung", breathe(pose)) if pose else self.actions[clip]
        stage.updates.append(self.update)
        self.stage = stage

    def place(self, at, facing):
        self.root.location = (*at, 0) if len(at) == 2 else at
        self.facing = facing
        self.root.rotation_euler[2] = math.radians(facing)

    def walk(self, points, frames, start=0):
        """Geht eine weiche Kurve (4 Punkte) entlang und bleibt dort stehen; die Schritte passen zum Weg."""
        p = [Vector(q) for q in points]
        curve = [p[0] * (1 - t) ** 3 + p[1] * 3 * t * (1 - t) ** 2 + p[2] * 3 * t * t * (1 - t) + p[3] * t ** 3 for t in (i / 300 for i in range(301))]
        length = [0.0]
        for a, b in zip(curve, curve[1:]):
            length.append(length[-1] + (b - a).length)
        self.path = (curve, length, frames, start)
        return self

    def play(self, action, frame):
        # Wechselt nur, wenn nötig: Jede neue Zuweisung kostet Zeit.
        if self.armature.animation_data is None or self.armature.animation_data.action != action:
            characters.use(self.armature, action)
        return frame

    def update(self, frame):
        rest = 1 + (frame + self.shift) % LOOP
        if self.path is None:
            return self.pose(self.clip, rest)
        curve, length, frames, start = self.path
        k = min(1.0, max(0.0, (frame - start) / frames))
        distance = k * length[-1]
        i = min(299, next((n for n, d in enumerate(length) if d >= distance), 299))
        step = curve[min(300, i + 6)] - curve[max(0, i - 6)]
        heading = math.degrees(math.atan2(step.y, step.x)) + 90
        self.root.location = (*curve[i if k < 1 else 300], 0)
        if 0 < k < 1:
            self.root.rotation_euler[2] = math.radians(heading)
            return self.pose(self.actions["Walk"], 1 + (distance / (1.95 * self.scale) % 1) * 40)
        turned = ease((frame - start - frames) / 14) if k >= 1 else 0
        difference = (self.facing - heading + 180) % 360 - 180
        self.root.rotation_euler[2] = math.radians(heading + difference * turned)
        self.pose(self.clip, rest)

    def pose(self, action, frame):
        """Stellt die Figur direkt auf ein Bild der Bewegung, unabhängig von den anderen Figuren."""
        data = self.armature.animation_data_create()
        data.action = None
        for curve in curves_of(action):
            self.set(curve, frame)

    def set(self, curve, frame):
        target = self.armature.path_resolve(curve.data_path)
        target[curve.array_index] = curve.evaluate(frame)

    def hand(self, side):
        bpy.context.view_layer.update()
        return self.armature.matrix_world @ self.armature.pose.bones["Middle1." + side].head


def curves_of(action):
    if action.name not in curves_of.cache:
        bag = action.layers[0].strips[0].channelbag(action.slots[0])
        curves_of.cache[action.name] = [c for c in bag.fcurves if c.data_path.startswith("pose.bones")]
    return curves_of.cache[action.name]


curves_of.cache = {}


# ---------- Haltungen ----------

def sit(armature, breath):
    characters.sit_pose(3 * breath)(armature)


def hold(armature, breath):
    characters.hold_pose(armature)
    characters.turn(armature, ["Torso"], "Torso", breath * 1.5)


def cheer(armature, breath):
    characters.cheer_pose(150 + 18 * breath, 12 + 22 * breath)(armature)


def lean(armature, breath):
    """Hände auf die Theke gelegt, Kopf leicht gesenkt."""
    characters.arms(armature, -26, -44)
    characters.turn(armature, ["Neck"], "Neck", 10 + 2 * breath)


def gentle(armature, breath):
    """Sitzt am Bett und beugt sich zum Kind."""
    characters.sit_pose(0)(armature)
    characters.arms(armature, 26, 14)
    characters.turn(armature, ["Abdomen"], "Abdomen", 9 + 1.5 * breath)
    characters.turn(armature, ["Neck"], "Neck", 9 - 2 * breath)


def phone(cough):
    def pose(armature, breath):
        characters.sit_pose(0)(armature)
        characters.turn(armature, ["UpperArm.L"], "UpperArm.L", 22)
        characters.turn(armature, ["UpperArm.R"], "UpperArm.R", -14)
        characters.turn(armature, ["LowerArm.R"], "LowerArm.R", -92)
        characters.turn(armature, ["LowerArm.R"], "LowerArm.R", 12, "Y")
        characters.turn(armature, ["Abdomen"], "Abdomen", (4 + 15 * breath) if cough else -5 + breath)
        characters.turn(armature, ["Neck"], "Neck", 14 * breath if cough else 2 * breath)
    return pose


def look_up(armature, breath):
    characters.turn(armature, ["Neck"], "Neck", -16 - 2 * breath)


# ---------- Kulissen ----------

def planks(m, x0, x1, y0, y1, colors, width=0.24, z=-0.03):
    for i in range(math.ceil((y1 - y0) / width)):
        x = x0 - (i * 7 % 5) * 0.35
        j = 0
        while x < x1:
            m.box((x + 0.8, y0 + i * width + width / 2, z), (1.585, width - 0.012, 0.06), colors[(i * 3 + j * 5) % len(colors)], bevel=0.006)
            x, j = x + 1.6, j + 1


def back_wall(m, y, x0, x1, height, color, holes, trim="cream"):
    """Rückwand mit Öffnungen (x0, x1, z0, z1), Fußleiste und Deckenleiste."""
    x = x0
    for a, b, low, high in sorted(holes):
        m.box(((x + a) / 2, y + 0.06, height / 2), (a - x, 0.12, height), color, bevel=0)
        if low > 0:
            m.box(((a + b) / 2, y + 0.06, low / 2), (b - a, 0.12, low), color, bevel=0)
        m.box(((a + b) / 2, y + 0.06, (high + height) / 2), (b - a, 0.12, height - high), color, bevel=0)
        x = b
    m.box(((x + x1) / 2, y + 0.06, height / 2), (x1 - x, 0.12, height), color, bevel=0)
    start = x0
    for a, b, low, _ in [h for h in sorted(holes) if h[2] == 0] + [(x1, x1, 0, 0)]:
        m.box(((start + a) / 2, y - 0.02, 0.07), (a - start, 0.04, 0.14), trim, bevel=0.01)
        start = b
    m.box(((x0 + x1) / 2, y - 0.01, height - 0.14), (x1 - x0, 0.05, 0.08), trim, bevel=0.01)


def bedroom(s, kid=None, door=82):
    """Gibt die Tür zurück (door = wie weit sie offen steht, in Grad)."""
    back = 1.7
    m = kit.Model("Zimmer")
    planks(m, -3.2, 5.4, -3.4, back, ("wood", "woodDark", "wood", "woodRed"))
    back_wall(m, back, -3.1, 5.4, 3, "blueDark", [(-0.15, 1.35, 1.05, 2.35), (1.95, 2.85, 0, 2.15)])
    m.box((-3.1, -0.5, 1.5), (0.12, 5, 3), "blueDark", bevel=0)
    m.box((1.15, back, 3.4), (8.5, 0.12, 0.8), "blueDark", bevel=0)  # über der Leiste: Die Kamera sieht anfangs so hoch
    m.box((-3.1, -0.5, 3.4), (0.12, 5, 0.8), "blueDark", bevel=0)
    for x in (1.95, 2.85):
        m.box((x, back, 1.08), (0.09, 0.2, 2.16), "cream", bevel=0.015)
    m.box((2.4, back, 2.17), (1.0, 0.2, 0.09), "cream", bevel=0.015)
    m.box((2.95, back + 1.7, 1.5), (2.1, 0.1, 3), "cream", bevel=0)
    m.box((2.4, back + 0.95, -0.025), (2.4, 1.76, 0.06), "woodLight", bevel=0)
    # Regal mit Büchern, Poster, Umzugskarton und Karten auf dem Boden
    m.box((-1.4, back - 0.14, 1.75), (1.3, 0.26, 0.04), "woodLight", bevel=0.012)
    x = -1.98
    for i in range(9):
        w, h = random.uniform(0.035, 0.06), random.uniform(0.2, 0.3)
        m.box((x + w / 2, back - 0.13, 1.77 + h / 2), (w, 0.18, h), ("red", "gold", "teal", "purple", "orange", "blue", "green")[i % 7], bevel=0.006)
        x += w + 0.004
    for i, c in enumerate(("red", "blue", "gold", "purple")):
        m.box((-1.32, back - 0.15, 1.80 + i * 0.045), (0.2 - 0.01 * i, 0.15, 0.04), c, bevel=0.006, rot=(0, 0, i * 7 - 9))
    m.ball((-0.98, back - 0.14, 1.86), 0.09, "orange")
    m.box((-1.4, back - 0.015, 2.44), (0.74, 0.02, 0.5), "woodDark", bevel=0.006)
    m.box((-1.4, back - 0.028, 2.44), (0.68, 0.01, 0.44), "navy", bevel=0)
    m.cyl((-1.51, back - 0.036, 2.47), 0.11, 0.01, "orange", rot=(90, 0, 0))
    m.cyl((-1.27, back - 0.04, 2.41), 0.085, 0.01, "yellow", rot=(90, 0, 0))
    m.box((-1.75, -0.6, 0.16), (0.5, 0.36, 0.32), "carton", bevel=0.012)
    m.box((-1.75, -0.6, 0.323), (0.5, 0.07, 0.006), "tape", bevel=0)
    for i in range(7):
        m.box((-0.95 + 0.17 * (i % 4), -0.85 + 0.24 * (i // 4), 0.005 + i * 0.001), (0.1, 0.14, 0.004), ("red", "gold", "teal", "purple")[i % 4], bevel=0, rot=(0, 0, random.uniform(-40, 40)))
    m.cyl((0.26, 1.24, 0.49), 0.055, 0.04, "teal", rot=(90, 0, 0))
    m.cyl((0.26, 1.217, 0.49), 0.044, 0.01, "white", rot=(90, 0, 0))
    s.trees(m, -3, 5.6, 6, 7.5, 0.1)
    m.box((1, 7, 0), (14, 3, 1), "navy", bevel=0)
    m.build()
    house.load("Window_Large1", (0.6, back + 0.03, 1.04), scale=0.8, drop=("Glass", "Black"))
    for x in (-0.46, 1.62):
        house.load("Curtains_Single", (x, back - 0.2, 0.42), scale=0.56, colors={"Couch_Blue": "red"}).scale[0] = 0.36
    leaf = house.load("Door_3", (2.84, back - 0.02, 0), yaw=door, colors={"Wood": "woodRed"})
    house.load("Bed_Single", (-1.42, 0.95, 0), yaw=90, scale=0.54, colors={"Red": "blue", "DarkRed": "gold"})
    house.load("NightStand_3", (0.12, 1.35, 0), scale=0.52)
    house.load("Light_Floor3", (0.02, 1.38, 0.43), scale=0.55, colors={"White": "lamp", "Light": "lamp"})
    house.load("Carpet_Round", (0.6, -0.2, 0.004), scale=0.95, colors={"Red": "purple", "DarkRed": "purpleDark"})
    house.load("Houseplant_6", (3.25, 1.2, 0), scale=0.72)
    house.load("Drawer_1", (-2.72, -1.0, 0), yaw=90)
    blanket(s, bool(kid))
    s.sky((1, 14, 2.5), (14, 8))
    s.moons((-0.15, 12, 2.75), (1.05, 12.4, 2.35), 0.62)
    if kid:
        child = s.person(kid, (0, 0), scale=0.8)
        child.root.matrix_world = (Matrix.Translation((-0.80, 0.95, 0.5)) @ Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0))).to_4x4()
                                   @ Matrix.Rotation(math.radians(-50), 4, "Z") @ Matrix.Scale(0.8, 4))
    s.world((0.10, 0.10, 0.26), 0.8)
    s.light("POINT", (0.02, 1.38, 0.98), 14, (1, 0.6, 0.28), 0.09)
    s.light("AREA", (1.2, 4.6, 3.9), 1100, (0.45, 0.58, 1), 0.8, (-0.2, -0.6, 0))
    s.light("AREA", (2.5, 3.1, 2.5), 75, (1, 0.72, 0.42), 0.7, (2.1, 0.2, 0.3))
    s.light("AREA", (-1.5, -5, 3.4), 55, (0.5, 0.55, 1), 3, (0, 0.8, 0.6))
    s.light("AREA", (2.6, -2.8, 2.2), 22, (1, 0.7, 0.5), 1.2, (0.6, 0.6, 0.9))
    return leaf


def blanket(s, bump):
    """Weiche Decke mit Falten; bump = darunter liegt jemand."""
    nx, ny, points, faces = 60, 44, [], []
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, t = -1.72 + 1.36 * i / nx, (j / ny - 0.5) * 1.52
            side = max(0, abs(t) - 0.56)
            y, z, narrow = 0.95 + math.copysign(min(abs(t), 0.56 + side * 0.12), t), 0.575 - side * 1.35, 1 - 0.35 * i / nx
            if bump and side == 0:
                z += 0.21 * narrow * math.exp(-((y - 0.95) / (0.27 * narrow)) ** 2)
            z += 0.014 * math.sin(x * 13 + t * 9) + 0.010 * math.sin(x * 23 - t * 17)
            y += 0.014 * math.sin(x * 26) if side else 0
            points.append((x, y, z + (0.03 * math.sin(math.pi * i / 4) if i < 4 else 0)))
    for i in range(nx):
        for j in range(ny):
            a = i * (ny + 1) + j
            faces.append((a, a + ny + 1, a + ny + 2, a + 1))
    mesh = bpy.data.meshes.new("Decke")
    mesh.from_pydata(points, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for polygon in mesh.polygons:
        i, j = divmod(polygon.index, ny)
        color = "white" if i < 4 else "gold" if i in (5, 6) else "blue" if (i // 9 + j // 9) % 2 else "blueLight"
        polygon.use_smooth = True
        for corner in polygon.loop_indices:
            layer.data[corner].uv = kit.uv_of(color)
    mesh.materials.append(kit.materials()["Palette"])
    obj = bpy.data.objects.new("Decke", mesh)
    s.link(obj)
    thick = obj.modifiers.new("Dicke", "SOLIDIFY")
    thick.thickness, thick.offset = 0.035, 1


def kitchen(s):
    back = 2.0
    m = kit.Model("Küche")
    planks(m, -3.6, 3.8, -3.0, back, ("woodLight", "wood", "woodLight", "woodLight"))
    back_wall(m, back, -3.6, 3.8, 3, "yellow", [(-1.55, 0.05, 1.15, 2.5)], "white")
    m.box((-3.6, -0.5, 1.5), (0.12, 5, 3), "yellow", bevel=0)
    # Tortentisch
    m.cyl((0, 0.25, 0.60), 0.2, 0.02, "white", sides=32)
    for z, r, c in ((0.66, 0.17, "cream"), (0.71, 0.172, "red"), (0.76, 0.17, "cream"), (0.80, 0.175, "white")):
        m.cyl((0, 0.25, z), r, 0.055, c, sides=32)
    for i in range(3):
        m.cyl((-0.07 + i * 0.07, 0.25, 0.88), 0.01, 0.12, ("blue", "gold", "pink")[i], sides=8)
        m.ball((-0.07 + i * 0.07, 0.25, 0.965), 0.014, "lamp", (1, 1, 1.8))
    # Tablettendosen auf der Arbeitsplatte
    for i in range(5):
        m.cyl((1.72 + i * 0.13, 1.62, 0.90), 0.045, 0.13, "orange", sides=14)
        m.cyl((1.72 + i * 0.13, 1.62, 0.98), 0.048, 0.035, "white", sides=14)
        m.box((1.72 + i * 0.13, 1.574, 0.90), (0.05, 0.006, 0.06), "white", bevel=0)
    # Girlande
    for i in range(12):
        x = -3.2 + i * 0.58
        m.prism((x, back - 0.05, 2.62 - 0.12 * math.sin(math.pi * ((i % 4) + 0.5) / 4)), [(-0.12, 0.12), (0.12, 0.12), (0, -0.14)], 0.012, ("red", "gold", "teal", "purple")[i % 4])
    # Landschaft vor dem Fenster
    s.trees(m, -4, 3, 7, 8.5, 0.2, 1.2, "green", 14)
    m.box((0, 8, 0), (16, 4, 1), "greenLight", bevel=0)
    m.build()
    house.load("Window_Large1", (-0.75, back + 0.03, 1.13), scale=0.84, drop=("Glass", "Black"))
    for x in (-1.72, 0.2):
        house.load("Curtains_Single", (x, back - 0.12, 0.95), scale=0.42, colors={"Couch_Blue": "red"}).scale[0] = 0.26
    house.load("Table_RoundLarge", (0, 0.25, 0), scale=0.52)
    for x, yaw in ((-0.62, 180), (0.62, 180)):
        house.load("Chair_3", (x, 1.0, 0), yaw=yaw, scale=0.55)
    house.load("Kitchen_Fridge", (3.15, 1.55, 0), scale=0.6)
    for i, name in enumerate(("Kitchen_Oven", "Kitchen_3Drawers", "Kitchen_Sink", "Kitchen_1Drawers")):
        house.load(name, ((2.36, 1.8, 1.24, 0.68)[i], 1.62, 0), scale=0.53)
    for x in (2.36, 1.8, 1.24, 0.68):
        house.load("Kitchen_Cabinet1", (x, 1.82, 1.68), scale=0.53)
    house.load("Houseplant_7", (-2.9, 1.3, 0), scale=0.9)
    house.load("Drawer_4", (-2.95, 0.1, 0), yaw=90, scale=0.45)
    house.load("Light_Ceiling1", (0, 0.25, 2.9), scale=1.2, colors={"Light": "lamp"})
    for x, y in ((-0.45, 0.05), (0.45, 0.05)):
        house.load("Plate_1", (x, y, 0.595), scale=0.55)
    s.sky((0, 12, 3), (24, 12), (0.75, 0.88, 1.0), (0.30, 0.58, 0.95), stars=0)
    s.world((1, 0.93, 0.82), 0.55)
    s.light("SUN", (0, 0, 5), 2.4, (1, 0.88, 0.68), 0.06, (0.8, -2.4, 1.4))
    s.light("AREA", (-0.8, 3.0, 2.6), 160, (1, 0.93, 0.8), 1.4, (0, 0, 0.6))
    s.light("AREA", (-1.5, -4, 3.2), 130, (1, 0.9, 0.8), 3, (0, 0.6, 0.9))


def street(s, night, old=False, moons=8.9):
    """Die Straße vor dem Laden; Hauswand bei y = 0."""
    wall, m = "purple", kit.Model("Strasse")
    m.box((0, 2.0, 2.1), (6.2, 0.1, 4.2), "navy" if old else "cream", bevel=0)
    for a, b, low, high in ((-3.1, -2.35, 0, 4.2), (-2.35, -0.05, 0, 0.62), (-2.35, -0.05, 2.45, 4.2), (-0.05, 0.75, 0, 4.2), (0.75, 1.7, 2.18, 4.2), (1.7, 3.1, 0, 4.2)):
        m.box(((a + b) / 2, 0.08, (low + high) / 2), (b - a, 0.16, high - low), wall, bevel=0)
    m.box((0, 0.03, 4.25), (6.4, 0.42, 0.16), "purpleDark", bevel=0.03)
    m.box((0, 0.0, 0.14), (6.24, 0.1, 0.28), "purpleDark", bevel=0.02)
    frame = "woodDark" if old else "woodRed"
    for x in (-2.35, -0.05):
        m.box((x, 0, 1.54), (0.1, 0.24, 1.92), frame, bevel=0.015)
    for z in (0.62, 2.45):
        m.box((-1.2, 0, z), (2.4, 0.26, 0.1), frame, bevel=0.015)
    m.box((-1.2, 0.02, 1.54), (0.05, 0.1, 1.85), frame, bevel=0.01)
    for x in (0.75, 1.7):
        m.box((x, 0, 1.1), (0.1, 0.24, 2.2), "cream", bevel=0.015)
    m.box((1.225, 0, 2.2), (1.05, 0.24, 0.1), "cream", bevel=0.015)
    m.box((0, -0.06, 3.22), (3.9, 0.16, 1.02), "woodDark", bevel=0.03)
    m.box((0, -0.15, 3.22), (3.74, 0.02, 0.88), "greyDark" if old else "black", bevel=0.01)
    if old:
        for tilt, z, y in ((24, 1.6, -0.16), (-22, 1.5, -0.22)):
            m.box((-1.2, y, z), (2.7, 0.05, 0.2), "wood", bevel=0.01, rot=(0, tilt, 0))
        m.box((1.22, -0.05, 1.45), (0.4, 0.02, 0.28), "cream", bevel=0, rot=(0, 4, 0))
    else:
        # Volles Schaufenster
        for z in (0.95, 1.55):
            m.box((-1.2, 0.75, z), (2.2, 0.3, 0.04), "wood", bevel=0.01)
            for i in range(13):
                m.box((-2.12 + i * 0.155, 0.7, z + 0.15), (0.11, 0.06, 0.24), ("red", "gold", "teal", "purple", "orange", "blue")[(i + int(z * 10)) % 6], bevel=0.01)
        # Markise
        for i in range(8):
            m.box((-2.3 + i * 0.31 + 0.02, -0.32, 2.5), (0.31, 0.72, 0.03), "red" if i % 2 else "cream", bevel=0.005, rot=(24, 0, 0))
    # Gehweg, Straße, Nachbarhäuser
    for i in range(13):
        m.box((-7.2 + i * 1.2, -0.85, -0.05), (1.18, 1.7, 0.1), "grey", bevel=0.012)
    m.box((0, -1.78, -0.06), (17, 0.16, 0.14), "metalDark", bevel=0.02)
    m.box((0, -5, -0.14), (17, 6.3, 0.08), "asphalt", bevel=0)
    for i in range(6):
        m.box((-6 + i * 2.4, -4.4, -0.098), (1.2, 0.13, 0.006), "white", bevel=0)
    for x0, w, h, c, roof in ((-6.0, 5.6, 5.0, "woodRed", "woodDark"), (6.1, 5.8, 4.7, "blue", "blueDark")):
        m.box((x0, 1.5, h / 2), (w, 3, h), c, bevel=0)
        m.box((x0, 1.5, h + 0.08), (w + 0.2, 3.2, 0.18), roof, bevel=0.02)
        for i in range(3):
            for z in (1.5, 3.4):
                x = x0 + (i - 1) * 1.6
                lit = night and (i + int(z)) % 3 == 0
                m.box((x, -0.02, z), (0.86, 0.08, 1.16), "white", bevel=0.01)
                m.box((x, -0.05, z), (0.72, 0.06, 1.02), "lamp" if lit else "navy" if night else "blueLight", bevel=0)
    for x in (-3.55, 3.75):
        m.cyl((x, -1.45, 1.55), 0.045, 3.1, "black", sides=10)
        m.cyl((x, -1.45, 0.12), 0.1, 0.24, "black", sides=10)
        m.ball((x, -1.45, 3.2), 0.16, "lamp" if night else "white")
    s.trees(m, -9, 9, 8, 10, 0.2, 3.2, "navy" if night else "greenDark", 14)
    m.build()
    house.load("Door_6" if not old else "Door_1", (1.69, 0.04, 0), scale=0.52, colors={"Wood": "redDark", "White": "redDark"})
    house.load("Trashcan_Large", (2.55, -0.45, 0), scale=0.45)
    house.load("Houseplant_6", (0.36, -0.42, 0), scale=0.75)
    if not old:
        s.picture("UI/Resources/logo.png", (0, -0.17, 3.22), (1.95, 0.87), strength=1.1 if night else 0.25)
    if night:
        s.sky((0, 13, 6), (34, 16), stars=110, star=0.03)
        s.moons((-1.5, 12, moons), (1.3, 12.4, moons - 0.6), 0.95)
        s.world((0.10, 0.11, 0.28), 0.75)
        s.light("AREA", (-1.2, 1.8, 2.3), 420, (1, 0.66, 0.3), 1.2, (-1.2, -2.2, 0.2))
        s.light("POINT", (-1.2, 1.1, 2.3), 110, (1, 0.7, 0.36), 0.2)
        s.light("AREA", (3, -7, 7), 240, (0.45, 0.55, 1), 3, (0, 0, 1.2))
        for x in (-3.55, 3.75):
            s.light("POINT", (x, -1.6, 3.1), 70, (1, 0.75, 0.42), 0.16)
        s.light("SPOT", (0, -1.5, 4.6), 90, (1, 0.8, 0.55), 0.2, (0, 0, 3.1))
    else:
        s.sky((0, 13, 6), (34, 16), (0.75, 0.88, 1.0), (0.25, 0.52, 0.92), stars=0)
        s.world((0.72, 0.84, 1), 0.7)
        s.light("SUN", (0, 0, 5), 3.2, (1, 0.9, 0.74), 0.05, (1.8, 3, 0.8))


def shop(s, mood):
    """Der Laden von innen. mood: empty (alt, staubig), night (Lampe über der Kasse), day (voll)."""
    back, stocked = 2.2, mood != "empty"
    m = kit.Model("Laden")
    planks(m, -4.2, 4.2, -3.6, back, ("woodDark", "wood", "woodDark", "woodDark") if not stocked else ("wood", "woodLight", "wood", "wood"))
    back_wall(m, back, -4.2, 4.2, 3.1, "wall", [(-0.85, 0.85, 1.1, 2.45)], "wallTrim")
    m.box((0, 1.2, 3.16), (8.6, 2.2, 0.12), "wallTrim", bevel=0)
    m.box((-4.2, -0.6, 1.55), (0.12, 5.8, 3.1), "wallLow", bevel=0)
    m.box((4.2, -0.6, 1.55), (0.12, 5.8, 3.1), "wallLow", bevel=0)
    if stocked:
        colors = ("red", "gold", "teal", "purple", "orange", "blue", "green")
        for k, x in enumerate((1.75, 3.15)):
            m.box((x, back - 0.24, 1.0), (1.25, 0.05, 2.0), "woodDark", bevel=0.01)
            for side in (-0.62, 0.62):
                m.box((x + side, back - 0.42, 1.0), (0.05, 0.42, 2.0), "woodLight", bevel=0.012)
            for row in range(4):
                z = 0.18 + row * 0.5
                m.box((x, back - 0.42, z), (1.22, 0.42, 0.045), "woodLight", bevel=0.01)
                for p in range(7):
                    m.box((x - 0.5 + p * 0.166, back - 0.48, z + 0.17), (0.125, 0.08, 0.27), colors[(p + row * 2 + k * 3) % 7], bevel=0.015)
                    m.box((x - 0.5 + p * 0.166, back - 0.523, z + 0.19), (0.075, 0.006, 0.1), "cream", bevel=0)
    else:
        # Schiefes Regal, Spinnweben, Bretter und Staub
        for side in (-0.55, 0.55):
            m.box((2.5 + side, back - 0.4, 0.95), (0.06, 0.36, 1.95), "woodDark", bevel=0.01, rot=(0, 9, 0))
        for i, z in enumerate((0.3, 0.9, 1.5)):
            m.box((2.5 + (z - 0.95) * 0.15, back - 0.4, z), (1.15, 0.34, 0.045), "wood", bevel=0.008, rot=(0, (9, -13, 6)[i], 0))
        for sx in (-1, 1):
            corner = Vector((sx * 4.1, back - 0.05, 2.9))
            for k in range(6):
                a = math.radians(k * 18)
                m.tube([corner, corner + Vector((-sx * math.cos(a), 0, -math.sin(a))) * 0.9], 0.004, "white", sides=4)
            for r in (0.25, 0.45, 0.65, 0.85):
                m.tube([corner + Vector((-sx * math.cos(math.radians(k * 18)), 0, -math.sin(math.radians(k * 18)))) * r * (0.94 if k % 2 else 1) for k in range(6)], 0.003, "white", sides=4)
        m.box((-2.9, 1.2, 0.05), (1.3, 0.2, 0.05), "woodDark", bevel=0.01, rot=(0, 0, 18))
        m.box((-2.7, 1.0, 0.1), (1.1, 0.18, 0.05), "wood", bevel=0.01, rot=(0, 0, -25))
    s.trees(m, -5, 5, 8, 9.5, 0.2, 1.6, "navy" if mood == "night" else "green", 16)
    m.build()
    house.load("Window_Large2", (0, back + 0.03, 1.09), scale=0.93, drop=("Glass", "Black"))
    if stocked:
        s.prop("counter", (-3.15, 0.35, 0))
        s.prop("register", (-1.9, 0.35, 0))
        house.load("Houseplant_7", (-3.65, 1.65, 0), scale=0.95)
        house.load("Carpet_2", (0.5, -0.4, 0.004), scale=0.9, yaw=90, colors={"Red": "purple", "DarkRed": "purpleDark"})
        s.prop("poster", (-2.2, back - 0.06, 1.35), scale=1.5)
    if mood == "night":
        s.sky((0, 14, 3), (20, 10))
        s.moons((-0.75, 12, 3.0), (0.7, 12.4, 2.6), 0.6)
        s.world((0.08, 0.09, 0.24), 0.65)
        house.load("Light_Ceiling1", (-2.7, 0.45, 3.0), scale=1.2, colors={"Light": "lamp"})
        s.light("SPOT", (-2.7, 0.45, 2.45), 230, (1, 0.68, 0.34), 0.12, (-2.7, 0.4, 0)).data.spot_size = math.radians(115)
        s.light("AREA", (0.4, 4.2, 3.9), 650, (0.45, 0.58, 1), 0.9, (0.2, -0.8, 0))
        s.light("AREA", (1, -5, 3.4), 60, (0.45, 0.52, 1), 3, (-1, 0.6, 0.8))
    else:
        s.sky((0, 14, 3), (24, 12), (0.75, 0.88, 1.0), (0.30, 0.58, 0.95), stars=0)
        warm = mood == "day"
        s.world((1, 0.92, 0.82) if warm else (0.75, 0.72, 0.85), 0.6 if warm else 0.32)
        s.light("SUN", (0, 0, 5), 4.0, (1, 0.87, 0.64), 0.03, (0.9, -2.9, 2.0))
        s.light("AREA", (-1, -4.5, 3.4), 210 if warm else 75, (1, 0.9, 0.78), 3, (0, 0.6, 0.8))
        if warm:
            for x in (-2.2, 1.6):
                house.load("Light_Ceiling1", (x, 0.2, 3.0), scale=1.2, colors={"Light": "lamp"})
                s.light("POINT", (x, 0.2, 2.3), 35, (1, 0.8, 0.55), 0.2)


def living_room(s):
    """Papas Wohnzimmer am Abend."""
    back = 1.6
    m = kit.Model("Wohnzimmer")
    planks(m, -3, 3.2, -2.6, back, ("woodRed", "woodDark", "woodRed", "woodRed"))
    back_wall(m, back, -3, 3.2, 3, "greenDark", [(0.75, 1.95, 1.05, 2.25)])
    m.box((-3, -0.5, 1.5), (0.12, 4.4, 3), "greenDark", bevel=0)
    # Gerahmte Fotos
    for x, z, w, h, c in ((-0.42, 1.95, 0.42, 0.52, "purple"), (0.18, 2.12, 0.34, 0.28, "gold"), (0.2, 1.72, 0.34, 0.34, "teal")):
        m.box((x, back - 0.02, z), (w, 0.03, h), "woodLight", bevel=0.01)
        m.box((x, back - 0.04, z), (w - 0.08, 0.012, h - 0.08), "cream", bevel=0)
        m.cyl((x, back - 0.05, z + 0.04), 0.07, 0.012, "skin", rot=(90, 0, 0))
        m.box((x, back - 0.05, z - 0.08), (0.16, 0.012, 0.12), c, bevel=0.02)
    m.box((-1.72, 1.12, 0.79), (0.24, 0.17, 0.03), "red", bevel=0.005, rot=(0, 0, 14))
    m.cyl((-1.98, 1.0, 0.83), 0.04, 0.1, "white", sides=16)
    s.trees(m, -3, 5, 6, 7.5, 0.1)
    m.build()
    house.load("Window_Small2", (1.35, back + 0.03, 1.03), scale=0.97, drop=("Glass", "Black")).scale[0] = 1.27
    for x in (0.62, 2.14):
        house.load("Curtains_Single", (x, back - 0.16, 0.42), scale=0.5, colors={"Couch_Blue": "gold"}).scale[0] = 0.3
    house.load("Couch_Small2", (0, 0.35, 0), scale=0.62, colors={"Couch_BeigeDark": "redDark", "Couch_Beige": "red"})
    house.load("NightStand_2", (-1.82, 1.05, 0), scale=0.8)
    house.load("Light_Stand2", (-1.05, 1.15, 0), scale=0.6, colors={"White": "lamp", "Light": "lamp"})
    house.load("Carpet_Round", (0, -0.4, 0.004), scale=1.0, colors={"Red": "gold", "DarkRed": "orange", "LightOrange": "redDark"})
    house.load("Houseplant_3", (2.6, 0.9, 0), scale=1.3)
    house.load("Shelf_2", (-2.5, 1.3, 0), scale=0.48, colors={"White": "woodLight"})
    s.sky((1, 14, 2.5), (14, 8))
    s.moons((0.9, 12, 2.9), (1.95, 12.4, 2.4), 0.5)
    s.world((0.16, 0.12, 0.2), 0.8)
    s.light("POINT", (-1.05, 1.0, 1.62), 60, (1, 0.62, 0.3), 0.14)
    s.light("AREA", (2.4, -2.6, 2.4), 60, (1, 0.72, 0.5), 1.4, (0, 0.3, 0.9))
    s.light("AREA", (-2.4, -3.2, 2.2), 35, (0.5, 0.55, 1), 2, (0, 0.3, 0.9))


def table_top(s):
    """Nahaufnahme auf dem Tresen, Licht der Lampe von links oben."""
    m = kit.Model("Tresen")
    for i in range(8):
        m.box((0, -0.85 + i * 0.24, -0.03), (3.4, 0.234, 0.06), ("wood", "woodLight", "wood", "woodRed")[i % 4], bevel=0.006)
    m.build()
    s.world((0.10, 0.10, 0.24), 0.8)
    s.light("SPOT", (-0.55, 0.55, 1.5), 60, (1, 0.7, 0.38), 0.1, (0, 0, 0)).data.spot_size = math.radians(80)
    s.light("AREA", (1.6, -1.2, 1.6), 14, (0.5, 0.6, 1), 1, (0, 0, 0))
