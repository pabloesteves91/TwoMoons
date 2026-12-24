"""Rendert die 3D-Figuren als Bilder für Figurenauswahl, Spielstände und Zwischenszenen.

    blender --background --python Vorlagen/blender/portraits.py -- <quelle> [name ...]

<quelle> wie bei characters.py. Ergebnis je Figur: <name>.png (steht) und für alle in WALKERS <name>_walk.png:
ein Streifen mit STEPS Bildern einer Gehschleife. Alle schauen nach rechts, die Füße sind unten, 1 Bild = 2 Meter.
"""
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
import bpy  # noqa: E402
import characters  # noqa: E402

OUT = os.path.join(HERE, "..", "..", "Assets", "Art", "Figures", "Resources", "Figures")
SIZE = 256
STEPS = 8
WALKERS = ["player1", "player2", "player3", "papa", "guest01", "guest04", "guest05", "guest07"]
STANDING = ["guest03", "guest09", "guest10", "guest12", "employee"]


def stage():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    scene.view_settings.view_transform = "Standard"
    scene.world = bpy.data.worlds.new("Welt")
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"].inputs
    background[0].default_value, background[1].default_value = (0.8, 0.82, 1, 1), 0.8
    sun = bpy.data.lights.new("Sonne", "SUN")
    sun.energy, sun.color = 2.6, (1, 0.94, 0.84)
    lamp = bpy.data.objects.new("Sonne", sun)
    lamp.rotation_euler = (math.radians(50), math.radians(28), 0)
    camera = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera"))
    camera.data.type, camera.data.ortho_scale = "ORTHO", 2.0
    camera.location, camera.rotation_euler = (0, -8, 0.97), (math.radians(90), 0, 0)
    for o in (lamp, camera):
        scene.collection.objects.link(o)
    scene.camera = camera

    material = kit.materials()["Palette"].node_tree
    texture = material.nodes.new("ShaderNodeTexImage")
    texture.image = kit.write_palette(os.path.join(tempfile.mkdtemp(), "palette.png"))
    texture.interpolation = "Closest"
    shader = material.nodes["Principled BSDF"].inputs
    material.links.new(texture.outputs[0], shader["Base Color"])
    shader["Roughness"].default_value = 0.8
    return scene


def shoot(scene, armature, action, frame, turn):
    characters.use(armature, action)
    scene.frame_set(frame)
    armature.parent.rotation_euler[2] = math.radians(turn)
    path = os.path.join(tempfile.gettempdir(), f"figur_{os.getpid()}.png")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(path)
    pixels = list(image.pixels)
    bpy.data.images.remove(image)
    return pixels


def save(cells, path):
    """Mehrere Bilder nebeneinander speichern."""
    row = SIZE * 4
    image = bpy.data.images.new("Streifen", SIZE * len(cells), SIZE, alpha=True)
    image.pixels = [v for y in range(SIZE) for cell in cells for v in cell[y * row:(y + 1) * row]]
    image.filepath_raw, image.file_format = path, "PNG"
    image.save()


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    source = os.path.abspath(args[0])
    os.makedirs(OUT, exist_ok=True)
    for name in args[1:] or WALKERS + STANDING:
        kit.reset()
        armature, _ = characters.character(source, name)
        clips = {a.name.split("|")[-1]: a for a in reversed(bpy.data.actions)}
        holder = bpy.data.objects.new("Halter", None)
        bpy.context.scene.collection.objects.link(holder)
        armature.parent = holder
        scene = stage()
        save([shoot(scene, armature, clips["Idle_Neutral"], 5, 28)], os.path.join(OUT, name + ".png"))
        if name in WALKERS:
            length = clips["Walk"].frame_range[1] - 1
            cells = [shoot(scene, armature, clips["Walk"], 1 + round(i * length / STEPS), 65) for i in range(STEPS)]
            save(cells, os.path.join(OUT, name + "_walk.png"))
        print("fertig:", name)


if __name__ == "__main__":
    main()
