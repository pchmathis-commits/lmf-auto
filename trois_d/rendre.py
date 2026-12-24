"""Calcul des images : python -m trois_d.rendre <scene> <timing.json> <sortie> [--morceau i/n] [--images 10,200] [--pct 100] [--ech 16]
Écrit le morceau en MP4 quasi sans perte + les positions des étiquettes (JSON). Tourne sans carte graphique (Cycles)."""
import argparse
import importlib
import json
import os
import subprocess
import warnings

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from PIL import Image

from .base import Base

warnings.filterwarnings("ignore", category=DeprecationWarning)


def fond(w, h):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / h
        g.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip((9, 17, 38), (24, 38, 72))))
    return g.resize((w, h)).convert("RGBA")


def reglages(B, pct, ech):
    r, c = B.S.render, B.S.cycles
    r.engine = "CYCLES"
    c.samples, c.use_denoising, c.max_bounces = ech, True, 4
    c.use_adaptive_sampling, c.adaptive_threshold = True, .04
    c.caustics_reflective = c.caustics_refractive = False
    r.use_persistent_data = True
    r.film_transparent = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct
    B.S.view_settings.view_transform = "AgX"
    B.S.view_settings.look = "AgX - Medium High Contrast"
    B.S.view_settings.exposure = .35


def main():
    p = argparse.ArgumentParser()
    p.add_argument("scene")
    p.add_argument("timing")
    p.add_argument("sortie")
    p.add_argument("--morceau", default="1/1")
    p.add_argument("--images")
    p.add_argument("--pct", type=int, default=100)
    p.add_argument("--ech", type=int, default=16)
    a = p.parse_args()
    T = json.load(open(a.timing, encoding="utf-8"))
    os.makedirs(a.sortie, exist_ok=True)
    mod = importlib.import_module(f"trois_d.scenes.{a.scene}")
    B = Base()
    mod.construire(B)
    reglages(B, a.pct, a.ech)
    total = round(T["duree"] * T["fps"])
    if a.images:
        liste = [min(total - 1, int(x)) for x in a.images.split(",")]
        i = 0
    else:
        i, n = map(int, a.morceau.split("/"))
        liste = list(range(total * (i - 1) // n, total * i // n))
    w, h = 1080 * a.pct // 100, 1920 * a.pct // 100
    bg, tmp, etiquettes = fond(w, h), os.path.abspath(os.path.join(a.sortie, f"_t{i}.png")), {}
    enc = None
    if not a.images:
        import imageio_ffmpeg
        enc = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                "-s", f"{w}x{h}", "-r", str(T["fps"]), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "10",
                                "-pix_fmt", "yuv420p", os.path.join(a.sortie, f"morceau_{i:02d}.mp4")], stdin=subprocess.PIPE)
    for f in liste:
        t = f / T["fps"]
        pl = next((x for x in T["plans"] if x["t0"] <= t < x["t1"]), T["plans"][-1])
        e = mod.etat(B, pl["plan"], (t - pl["t0"]) / (pl["t1"] - pl["t0"])) or []
        bpy.context.view_layer.update()
        pos = []
        for texte, point, cote in e:
            v = world_to_camera_view(B.S, B.cam, Vector(point))
            pos.append([texte, round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), cote])
        etiquettes[f] = pos
        B.S.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bg.copy()
        im.alpha_composite(Image.open(tmp).convert("RGBA"))
        im = im.convert("RGB")
        if enc:
            enc.stdin.write(im.tobytes())
        else:
            im.save(os.path.join(a.sortie, f"image_{f:04d}.png"))
        print(f"IMAGE {f} plan {pl['plan']}", flush=True)
    os.remove(tmp)
    if enc:
        enc.stdin.close()
        if enc.wait():
            raise SystemExit("encodage du morceau raté")
    json.dump(etiquettes, open(os.path.join(a.sortie, f"etiquettes_{i:02d}.json"), "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
