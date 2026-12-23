"""Erzeugt alle 3D-Modelle und die Palette für das Spiel.

    blender --background --python Vorlagen/blender/build.py            # alle
    blender --background --python Vorlagen/blender/build.py -- shelf    # nur einzelne

Ohne Blender geht es auch mit „pip install bpy“ und „python Vorlagen/blender/build.py shelf“.
Eigene Modelle: einfach als <name>.fbx in denselben Ordner legen (Vorderseite nach -Y, 1 Feld = 1 Meter).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit  # noqa: E402
import models  # noqa: E402

OUT = os.path.join(HERE, "..", "..", "Assets", "Art", "Models", "Resources", "Models")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [a for a in sys.argv[1:] if not a.startswith("-") and not a.endswith(".py")]
    os.makedirs(OUT, exist_ok=True)
    total = 0
    for name in args or models.MODELS:
        kit.reset()
        objects = models.MODELS[name]().build()
        total += sum(len(p.vertices) - 2 for o in objects for p in o.data.polygons)
        kit.export_fbx(objects, os.path.join(OUT, name + ".fbx"))
    if not args:
        kit.reset()
        kit.write_palette(os.path.join(OUT, "palette.png"))
    print(f"{len(args or models.MODELS)} Modelle, {total} Dreiecke -> {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main()
