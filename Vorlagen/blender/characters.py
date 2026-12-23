"""Macht aus den Figuren von Quaternius (CC0, https://quaternius.com) die Figuren des Spiels.

Gebraucht werden die FBX-Dateien aus „Ultimate Modular Men“ und „Ultimate Modular Women“ (Ordner Individual Characters/FBX),
abgelegt als <quelle>/Men/*.fbx und <quelle>/Women/*.fbx:

    blender --background --python Vorlagen/blender/characters.py -- <quelle> [name ...]

Jede Figur bekommt die Spiel-Palette (ein Material) und kommt ohne Waffen. Die Bewegungen liegen je einmal in
„motionsMen.fbx“ und „motionsWomen.fbx“ (das Mesh heißt entsprechend „Men“ bzw. „Women“, daran erkennt das Spiel sie).
Sitzen, Tragen und Jubeln entstehen hier.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from build import OUT  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

# Farbe je Material-Name im Paket; einzelne Figuren überschreiben das.
DEFAULT = {
    "Skin": "skin", "Skin_Darker": "skinTan", "Eye": "eye", "Eyebrows": "hairBrown", "Hair": "hairBrown", "Hair_Brown": "hairBrown",
    "Hair_Blond": "hairBlond", "Hair_Black": "hairBlack", "Hair_White": "hairGrey", "Moustache": "hairBrown", "Brown": "woodDark",
    "Brown2": "wood", "Brown_02": "woodRed", "DarkBrown": "hairBrown", "LightBrown": "khaki", "Beige": "cream", "Black": "black",
    "Grey": "greyDark", "White": "white", "Gold": "gold", "Green": "greenDark", "LightGreen": "green", "LimeGreen": "teal", "Red": "red",
    "Red_Dark": "redDark", "Blue": "blue", "LightBlue": "jeans", "Purple": "purple", "Pink": "pinkDark", "Orange": "orange", "Earrings": "gold",
    "Suit": "navy", "Tie": "red", "Metal": "metal", "Metal_Dark": "metalDark", "Swat": "greyDark", "Swat_Black": "black", "Visor": "blueLight",
    "Worker_Vest": "orange", "Worker_Yellow": "yellow", "SciFi_Light": "white", "SciFi_Light_Accent": "orange", "SciFi_Main": "teal",
    "SciFi_MainDark": "greyDark",
}


def police_cap(m):
    m.lathe((0, 0.0, 0), [(0.236, 0), (0.24, 0.06), (0.275, 0.12), (0.27, 0.155), (0.2, 0.185), (0.0, 0.2)], "navy", sides=28)
    m.lathe((0, 0.0, 0), [(0.243, 0.0), (0.246, 0.05)], "black", arc=(0, 360), sides=28)
    m.ball((0, -0.21, 0.01), 0.17, "black", scale=(1.0, 0.72, 0.14), rot=(14, 0, 0))
    m.ball((0, -0.265, 0.11), 0.036, "gold", scale=(1, 0.5, 1), detail=2)


# name: (Datei, Farben (None = Teil weglassen), {Körperteil: andere Datei}, Zubehör am Kopf)
CHARACTERS = {
    "player1": ("Men/Casual_Hoodie", {"Purple": "red"}, {}, None),
    "player2": ("Women/Casual", {"White": "blue", "Orange": "khaki", "Grey": "white"}, {}, None),
    "player3": ("Men/Casual_2", {"Skin": "skinDark", "Skin_Darker": "skinDark", "Hair": "hairBlack", "Eyebrows": "hairBlack", "LightBrown": "purple"}, {}, None),
    "employee": ("Men/Farmer", {"LightBlue": "greenDark", "Brown2": "cream", "Brown": "woodDark", "Hair": "hairRed", "Eyebrows": "hairRed"}, {"Head": "Men/Casual_Hoodie"}, None),
    "papa": ("Men/Adventurer", {"Gold": None}, {"Head": "Men/King"}, None),
    "police": ("Men/Suit", {}, {}, police_cap),
    "police2": ("Women/Suit", {"Black": "navy"}, {}, police_cap),
    "forensic": ("Men/Spacesuit", {"SciFi_Main": "white", "SciFi_MainDark": "blueLight", "SciFi_Light_Accent": "blueLight", "Grey": "navy"}, {}, None),
    "robber": ("Men/Swat", {}, {}, None),
    "guest01": ("Women/Formal", {}, {}, None),
    "guest02": ("Men/Beach", {"LightBrown": "yellow", "Red_Dark": "blue"}, {}, None),
    "guest03": ("Women/Punk", {}, {}, None),
    "guest04": ("Men/Punk", {}, {}, None),
    "guest05": ("Women/Casual", {"White": "pink", "Orange": "jeansDark", "Hair_Blond": "hairBlack", "Hair_Brown": "hairBlack", "Skin": "skinTan"}, {}, None),
    "guest06": ("Men/Suit", {"Suit": "greyDark"}, {}, None),
    "guest07": ("Men/Casual_Hoodie", {"Purple": "teal", "LightBlue": "khaki", "Hair": "hairBlond", "Eyebrows": "hairBlond"}, {}, None),
    "guest08": ("Women/Adventurer", {}, {}, None),
    "guest09": ("Men/Farmer", {}, {}, None),
    "guest10": ("Women/Suit", {"Black": "purpleDark", "Hair_Blond": "hairRed", "Hair_Brown": "hairRed"}, {}, None),
    "guest11": ("Men/Adventurer", {"LightBrown": "blueLight"}, {"Body": "Men/Casual_2"}, None),
    "guest12": ("Women/Witch", {}, {}, None),
    "guest13": ("Women/Medieval", {}, {}, None),
    "guest14": ("Men/King", {}, {}, None),
    "guest15": ("Women/SciFi", {}, {}, None),
}

# Bewegungen aus dem Paket, die das Spiel benutzt
CLIPS = {"Idle_Neutral": "Idle", "Walk": "Walk", "Run": "Run", "Interact": "Interact", "Wave": "Wave"}
PARTS = ("Body", "Head", "Legs", "Feet")


def load(source, file):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(source, file + ".fbx"))
    new = [o for o in bpy.data.objects if o not in before]
    armature = next(o for o in new if o.type == "ARMATURE")
    parts = {}
    for o in new:
        ending = o.name.split(".")[0].split("_")[-1] if o.type == "MESH" else None
        part = "Legs" if ending == "Pants" else ending if ending in PARTS else None
        if part:
            parts[part] = o
        elif o is not armature:
            bpy.data.objects.remove(o)  # Waffen und Ähnliches
    return armature, parts


def paint(mesh_object, colors):
    """Alle Materialien durch die Palette ersetzen: jede Fläche zeigt auf ihr Farbkästchen."""
    mesh = mesh_object.data
    names = [m.name.split(".")[0] for m in mesh.materials]
    for layer in list(mesh.uv_layers):
        mesh.uv_layers.remove(layer)
    layer = mesh.uv_layers.new(name="UVMap")
    unwanted = []
    for polygon in mesh.polygons:
        color = colors[names[polygon.material_index]]
        if color is None:
            polygon.select = True
            unwanted.append(polygon.index)
            continue
        uv = kit.uv_of(color)
        for i in polygon.loop_indices:
            layer.data[i].uv = uv
        polygon.material_index = 0
    mesh.materials.clear()
    mesh.materials.append(kit.materials()["Palette"])
    if unwanted:
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in unwanted], context="FACES")
        bm.to_mesh(mesh)
        bm.free()


def select(objects, active):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def character(source, name):
    file, overrides, swaps, hat = CHARACTERS[name]
    colors = {**DEFAULT, **overrides}
    armature, parts = load(source, file)
    for part, other in swaps.items():
        other_armature, other_parts = load(source, other)
        bpy.data.objects.remove(parts[part])
        parts[part] = other_parts.pop(part)
        for unused in other_parts.values():
            bpy.data.objects.remove(unused)
        parts[part].parent = armature
        for modifier in parts[part].modifiers:
            if modifier.type == "ARMATURE":
                modifier.object = armature
        bpy.data.objects.remove(other_armature)
    if armature.animation_data:
        armature.animation_data.action = None
    for bone in armature.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    for o in parts.values():
        paint(o, colors)
    if hat:
        parts["Hat"] = attach_hat(armature, parts["Head"], hat)
    body = parts["Body"]
    select(parts.values(), body)
    bpy.ops.object.join()
    body.name = body.data.name = file.split("/")[0]
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    armature.name = armature.data.name = "Skeleton"
    return armature, body


def attach_hat(armature, head, hat):
    """Kopfbedeckung aus dem Baukasten auf den Scheitel setzen und fest mit dem Kopf-Knochen verbinden."""
    points = [head.matrix_world @ v.co for v in head.data.vertices]
    top = max(p.z for p in points)
    upper = [p for p in points if p.z > top - 0.16]
    width = max(p.x for p in upper) - min(p.x for p in upper)
    depth = max(p.y for p in upper) - min(p.y for p in upper)
    model = kit.Model("Hat")
    hat(model)
    obj = model.build()[0]
    for modifier in list(obj.modifiers):
        obj.modifiers.remove(modifier)
    size = max(width, depth) * 1.04 / 0.47
    center = Vector(((max(p.x for p in upper) + min(p.x for p in upper)) / 2, (max(p.y for p in upper) + min(p.y for p in upper)) / 2, top - 0.105))
    obj.data.transform(Matrix.Translation(center) @ Matrix.Scale(size, 4))
    obj.data.transform(head.matrix_world.inverted())
    obj.location = (0, 0, 0)
    obj.matrix_world = head.matrix_world
    obj.vertex_groups.new(name="Head").add(range(len(obj.data.vertices)), 1.0, "REPLACE")
    return obj


# ---------- Eigene Bewegungen ----------

def turn(armature, bones, pivot_bone, angle, axis="X", offset=(0, 0, 0)):
    """Dreht Knochen (samt Kindern) um eine Achse der Figur, Drehpunkt = Anfang von pivot_bone."""
    pose = armature.pose.bones
    pivot = pose[pivot_bone].head.copy()
    motion = Matrix.Translation(Vector(offset) + pivot) @ Matrix.Rotation(math.radians(angle), 4, axis) @ Matrix.Translation(-pivot)
    targets = [(pose[b], motion @ pose[b].matrix) for b in bones]
    for bone, matrix in targets:
        bone.matrix = matrix
        bpy.context.view_layer.update()


def key_all(armature, frame):
    for bone in armature.pose.bones:
        bone.rotation_mode = "QUATERNION"
        bone.keyframe_insert("rotation_quaternion", frame=frame)
        bone.keyframe_insert("location", frame=frame)


def use(armature, action):
    armature.animation_data_create()
    armature.animation_data.action = action
    if action and action.slots:
        armature.animation_data.action_slot = action.slots[0]


def make_clip(armature, base, name, poses):
    """Neue Bewegung: Ausgangspose aus „Idle“, darauf je Bild eine Funktion, zuletzt wieder die erste (Schleife)."""
    snapshots = []
    for frame, pose in poses:
        use(armature, base)
        bpy.context.scene.frame_set(1)
        bpy.context.view_layer.update()
        kept = {b.name: b.matrix_basis.copy() for b in armature.pose.bones}
        armature.animation_data.action = None
        for b in armature.pose.bones:
            b.matrix_basis = kept[b.name]
        bpy.context.view_layer.update()
        pose(armature)
        snapshots.append((frame, {b.name: b.matrix_basis.copy() for b in armature.pose.bones}))
    action = bpy.data.actions.new(name)
    action.use_fake_user = True
    armature.animation_data.action = action
    for frame, pose in snapshots:
        for b in armature.pose.bones:
            b.matrix_basis = pose[b.name]
        key_all(armature, frame)
    armature.animation_data.action = None
    return action


def arms(armature, upper, lower, spread=0):
    for side, sign in (("L", 1), ("R", -1)):
        turn(armature, ["UpperArm." + side], "UpperArm." + side, upper)
        if spread:
            turn(armature, ["UpperArm." + side], "UpperArm." + side, spread * sign, "Y")
        turn(armature, ["LowerArm." + side], "LowerArm." + side, lower)


def sit_pose(lean):
    def pose(armature):
        bones = armature.pose.bones
        # Der ganze Körper sinkt, bis die Hüfte auf Sitzhöhe ist.
        hip = bones["UpperLeg.L"].head.z
        drop = hip - 0.6
        turn(armature, ["Body"], "Body", 0, offset=(0, 0.02, -drop))
        for side in ("L", "R"):
            thigh = bones["LowerLeg." + side].head - bones["UpperLeg." + side].head
            foot = bones["Foot." + side].matrix.copy()
            foot_from_knee = foot.translation - (bones["LowerLeg." + side].head + Vector((0, 0, 0)))
            turn(armature, ["UpperLeg." + side], "UpperLeg." + side, -math.degrees(math.atan2(-thigh.y, -thigh.z)) - 66)
            shin = bones["LowerLeg." + side].tail - bones["LowerLeg." + side].head
            turn(armature, ["LowerLeg." + side], "LowerLeg." + side, math.degrees(math.atan2(-shin.y, -shin.z)))
            # Der Fuß hängt nicht am Schienbein (eigener Knochen): ans Ende setzen, Sohle bleibt waagrecht.
            ankle = bones["LowerLeg." + side].tail.copy()
            foot.translation = ankle + Vector((0, 0, 0))
            bones["Foot." + side].matrix = foot
            bpy.context.view_layer.update()
        arms(armature, -38 + lean, -42, 0)
        turn(armature, ["Abdomen"], "Abdomen", 4 + lean)
    return pose


def carry_pose(armature):
    # Unterarme leicht auseinander: Die Hände halten den Karton an den Seiten.
    arms(armature, -8, -58)
    for side, sign in (("L", 1), ("R", -1)):
        turn(armature, ["UpperArm." + side], "UpperArm." + side, 21 * sign, "Z")


def hold_pose(armature):
    """Einzelne Ware: beide Hände dicht zusammen vor der Brust."""
    arms(armature, -8, -66)
    for side, sign in (("L", 1), ("R", -1)):
        turn(armature, ["UpperArm." + side], "UpperArm." + side, -15 * sign, "Z")


def cheer_pose(lift, bend):
    def pose(armature):
        arms(armature, -lift, -bend, 14)
        turn(armature, ["Neck"], "Neck", 10)
    return pose


def motions(source, group):
    armature, parts = load(source, {"Men": "Men/Casual_Hoodie", "Women": "Women/Casual"}[group])
    for o in parts.values():
        paint(o, DEFAULT)
    body = parts["Body"]
    select(parts.values(), body)
    bpy.ops.object.join()
    kept = {}
    for action in list(bpy.data.actions):
        clip = action.name.split("|")[-1]
        if clip in CLIPS:
            kept[CLIPS[clip]] = action
        else:
            bpy.data.actions.remove(action)
    for name, action in kept.items():
        action.name = name
        action.use_fake_user = True
    idle = kept["Idle"]
    make_clip(armature, idle, "Sit", [(1, sit_pose(0)), (30, sit_pose(3)), (60, sit_pose(0))])
    make_clip(armature, idle, "Carry", [(1, carry_pose), (30, carry_pose)])
    make_clip(armature, idle, "Hold", [(1, hold_pose), (30, hold_pose)])
    make_clip(armature, idle, "Cheer", [(1, cheer_pose(150, 12)), (8, cheer_pose(168, 34)), (16, cheer_pose(150, 12))])
    armature.name = armature.data.name = "Skeleton"
    body.name = body.data.name = group
    return armature, body


def export(objects, path, animated):
    select(objects, objects[0])
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={"ARMATURE", "MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z", axis_up="Y", mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=animated,
        bake_anim_use_all_actions=animated, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
        bake_anim_simplify_factor=0.6, path_mode="STRIP")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    source, names = os.path.abspath(args[0]), args[1:] or [*CHARACTERS, "motionsMen", "motionsWomen"]
    for name in names:
        kit.reset()
        if name.startswith("motions"):
            export(motions(source, name[7:]), os.path.join(OUT, name + ".fbx"), True)
        else:
            export(character(source, name), os.path.join(OUT, name + ".fbx"), False)
        print("fertig:", name)


if __name__ == "__main__":
    main()
