#!/usr/bin/env python3
"""Render every ReviveAero wallpaper into KDE wallpaper packages.

usage: wallpapers.py SRCDIR OUTDIR [--sizes 1920x1080,...] [--only NAME]
Compiles each src/<file>.c with the system C compiler, renders each size,
and writes OUTDIR/ReviveAero-<Id>/{metadata.json,contents/images/WxH.jpg,
contents/screenshot.jpg}. Needs a C compiler and python3-pil.
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
from PIL import Image

WALLPAPERS = [  # (id, display name, source, seed)
    ("MorningHills", "Morning Hills", "hills", 7),
    ("Dewdrops", "Dewdrops", "droplets", 7),
    ("RisingBubbles", "Rising Bubbles", "rising", 7),
    ("AquaBokeh", "Aqua Bokeh", "bokeh", 7),
    ("AboveTheClouds", "Above the Clouds", "cloudsea", 7),
    ("CoralLagoon", "Coral Lagoon", "lagoon", 7),
    ("Aurora", "Aurora", "aurora", 7),
    ("OceanHorizon", "Ocean Horizon", "ocean", 7),
    ("GardenSkyline", "Garden Skyline", "skyline", 7),
]
SIZES = ["1920x1080", "1920x1200", "3840x2160"]


def main():
    src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    sizes = SIZES
    only = None
    args = sys.argv[3:]
    if "--sizes" in args:
        sizes = args[args.index("--sizes") + 1].split(",")
    if "--only" in args:
        only = args[args.index("--only") + 1]
    cc = os.environ.get("CC", "cc")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        for wid, name, cfile, seed in WALLPAPERS:
            if only and only not in (wid, cfile):
                continue
            exe = tmp / cfile
            subprocess.run([cc, "-O2", "-ffast-math", "-o", str(exe), str(src / f"{cfile}.c"), "-lm"], check=True)
            pkg = out / f"ReviveAero-{wid}"
            if pkg.exists():
                shutil.rmtree(pkg)
            (pkg / "contents/images").mkdir(parents=True)
            for sz in sizes:
                w, h = sz.split("x")
                ppm = tmp / f"{cfile}-{sz}.ppm"
                subprocess.run([str(exe), w, h, str(seed), str(ppm)], check=True)
                im = Image.open(ppm).convert("RGB")
                im.save(pkg / f"contents/images/{sz}.jpg", quality=90, optimize=False, subsampling=0)
                if sz == sizes[0]:
                    im.resize((400, 225), Image.LANCZOS).save(pkg / "contents/screenshot.jpg", quality=88)
                ppm.unlink()
            (pkg / "metadata.json").write_text(json.dumps({"KPlugin": {
                "Authors": [{"Name": "ReviveAero contributors"}],
                "Id": f"ReviveAero-{wid}", "License": "CC-BY-SA-4.0", "Name": f"ReviveAero {name}"}}, indent=2) + "\n")
            print("wallpaper", wid, sizes)


if __name__ == "__main__":
    main()
