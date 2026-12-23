"""Macht aus den Bildern von film.py die Videos für Assets/StreamingAssets/Film.

    python film_video.py <ordner mit den bildern> <zielordner> [einstellung_figur ...]

Je Einstellung: Bewegung (24 Bilder/s) + Ruheschleife (gerendert mit 12 Bildern/s, Zwischenbilder von ffmpeg), wiederholt
bis SECONDS. Bei Figur 2 und 3 ist nur der Ausschnitt um die Figur gerendert, der Rest kommt von Figur 1.
"""
import os
import re
import subprocess
import sys
import tempfile

import numpy
from PIL import Image

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "film.py"), encoding="utf-8") as script:
    PER_PLAYER = set(re.findall(r"^@shot\(.*player=True.*\)\ndef (\w+)", script.read(), re.M))
SECONDS, LOOP, FEATHER = 30, 50, 14


def patch(base, crop):
    """Setzt den gerenderten Ausschnitt (außen schwarz) mit weichem Rand in das Bild von Figur 1."""
    base, crop = (numpy.asarray(Image.open(p).convert("RGB"), numpy.float32) for p in (base, crop))
    used = crop.max(axis=2) > 12  # Blender rauscht auch im leeren Rand um 1–2 Stufen

    def ramp(line):
        inside = numpy.flatnonzero(line)
        first, last, size = inside[0], inside[-1], len(line)
        at = numpy.arange(size)
        low = 1 if first <= 1 else numpy.clip((at - first) / FEATHER, 0, 1)
        high = 1 if last >= size - 2 else numpy.clip((last - at) / FEATHER, 0, 1)
        return numpy.minimum(low, high) * ((at >= first) & (at <= last))

    mask = (ramp(used.any(axis=1))[:, None] * ramp(used.any(axis=0))[None, :])[..., None]
    return Image.fromarray((base * (1 - mask) + crop * mask + 0.5).astype("uint8"))


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def video(source, target, name):
    shot, player = name.rsplit("_", 1)
    frames = sorted(f for f in os.listdir(os.path.join(source, name)) if f[0].isdigit())
    numbers = [int(f[:4]) for f in frames]
    entry = numbers[-1] + 2 - LOOP
    assert numbers == list(range(entry)) + list(range(entry, entry + LOOP, 2)), f"{name}: Bilder fehlen"
    with tempfile.TemporaryDirectory() as work:
        def put(number, to):
            path = os.path.join(source, name, f"{number:04d}.png")
            if player == "1":
                os.symlink(os.path.abspath(path), os.path.join(work, to))
            else:
                patch(os.path.join(source, f"{shot}_1", f"{number:04d}.png"), path).save(os.path.join(work, to), compress_level=1)

        for i in range(entry):
            put(i, f"all{i:04d}.png")
        # Zwei Bilder Überhang an beiden Enden, damit auch der Übergang der Schleife weich wird.
        for i in range(-2, LOOP // 2 + 2):
            put(entry + i * 2 % LOOP, f"rest{i + 2:04d}.png")
        ffmpeg("-framerate", "12", "-i", f"{work}/rest%04d.png", "-vf",
               f"minterpolate=fps=24:mi_mode=mci:me_mode=bidir:mc_mode=aobmc,trim=start_frame=4:end_frame={4 + LOOP}",
               "-fps_mode", "passthrough", f"{work}/loop%04d.png")
        loop = sorted(f for f in os.listdir(work) if f.startswith("loop"))
        assert len(loop) == LOOP, f"{name}: Schleife hat {len(loop)} Bilder"
        for i in range(entry, SECONDS * 24):
            os.symlink(os.path.join(work, loop[(i - entry) % LOOP]), os.path.join(work, f"all{i:04d}.png"))
        # Nur Einstellungen, die es für alle drei Figuren gibt, tragen die Nummer im Namen.
        file = name if shot in PER_PLAYER else shot
        ffmpeg("-framerate", "24", "-i", f"{work}/all%04d.png", "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p",
               "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
               "-movflags", "+faststart", os.path.join(target, f"{file}.mp4"))


if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    for each in sys.argv[3:] or sorted(os.listdir(sys.argv[1])):
        video(sys.argv[1], sys.argv[2], each)
        print(each)
