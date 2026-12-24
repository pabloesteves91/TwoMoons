"""Macht aus „Cute Little Kitty“ (diskette96, CC BY 4.0) die Ladenkatze: cat.fbx mit Walk, Sitting und Sleeping plus catFur.png.

    python -I Vorlagen/blender/cat.py
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "..", "kitty", "kitty.blend")
OUT = os.path.join(HERE, "..", "..", "Assets", "Art", "Models", "Resources", "Models")
CLIPS = ("Walk", "Sitting", "Sleeping")


def positions(mesh):
    evaluated = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [mesh.matrix_world @ v.co for v in evaluated.data.vertices]


def play(arm, name):
    action = next(a for a in bpy.data.actions if name in a.name.split("|"))
    arm.animation_data.action = action
    arm.animation_data.action_slot = action.slots[0]
    return action


def sample(arm, mesh):
    result = {}
    for name in CLIPS:
        start, end = play(arm, name).frame_range
        for t in (0, 0.2, 0.4, 0.7):
            bpy.context.scene.frame_set(round(start + (end - start) * t))
            result[name, t] = positions(mesh)
    return result


def main():
    bpy.ops.wm.open_mainfile(filepath=SOURCE, use_scripts=False, load_ui=False)
    arm, mesh = bpy.data.objects["Kitty_Bones"], bpy.data.objects["Kitty_Poly"]
    for track in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(track)
    for action in list(bpy.data.actions):
        if action.name not in CLIPS:
            bpy.data.actions.remove(action)
    mesh.data.materials[0].name = "Fur"

    fur = next(i for i in bpy.data.images if i.packed_file)
    fur.scale(512, 512)
    fur.filepath_raw = os.path.join(OUT, "catFur.png")
    fur.file_format = "PNG"
    fur.save()

    before = sample(arm, mesh)
    # Eine Spur je Bewegung: Mit „alle Aktionen“ schreibt Blender hier nur die zuletzt benutzte.
    arm.animation_data.action = None
    for name in CLIPS:
        action = bpy.data.actions[name]
        track = arm.animation_data.nla_tracks.new()
        track.name = name
        track.strips.new(name, round(action.frame_range[0]), action).action_slot = action.slots[0]
    for o in bpy.context.scene.objects:
        o.select_set(o in (arm, mesh))
    path = os.path.join(OUT, "cat.fbx")
    bpy.ops.export_scene.fbx(
        filepath=path, use_selection=True, object_types={"ARMATURE", "MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z", axis_up="Y", mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=False,
        bake_anim_use_nla_strips=True, bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0, path_mode="STRIP")

    # Gegenprobe: wieder einlesen, jede Haltung muss dieselbe geblieben sein.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    print([a.name for a in bpy.data.actions])
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    mesh = next(o for o in bpy.data.objects if o.type == "MESH")
    after = sample(arm, mesh)
    for key in before:
        gaps = sorted((a - b).length for a, b in zip(before[key], after[key]))
        off = gaps[-1]
        print("Abweichung", key, "Mitte", round(gaps[len(gaps) // 2], 4), "höchstens", round(off, 4))
        if len(before[key]) != len(after[key]) or off > 0.08:
            sys.exit("Der Export hat die Haltung verändert.")


main()
