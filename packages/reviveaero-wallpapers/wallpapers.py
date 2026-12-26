#!/usr/bin/env python3
"""Package the rendered 4K masters as KDE wallpapers.

usage: wallpapers.py MASTERS OUTDIR
Writes OUTDIR/ReviveAero-<Id>/{metadata.json,contents/images/WxH.jpg,
contents/screenshot.jpg}. The masters are 3D renders made by
art/blender/*.py (Blender Cycles) and art/sky/*.c. Needs python3-pil.
"""
import json, pathlib, shutil, sys
from PIL import Image

WALLPAPERS = [  # (id, display name, master)
    ("MorningHills", "Morning Hills", "hills"),
    ("GardenSkyline", "Garden Skyline", "city"),
    ("CoralLagoon", "Coral Lagoon", "lagoon"),
    ("OceanHorizon", "Ocean Horizon", "ocean"),
    ("RisingBubbles", "Rising Bubbles", "bubbles"),
    ("Dewdrops", "Dewdrops", "dew"),
    ("AboveTheClouds", "Above the Clouds", "clouds"),
    ("Aurora", "Aurora", "aurora"),
    ("AquaBokeh", "Aqua Ribbons", "ribbons"),
]


def main():
    src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    for wid, name, master in WALLPAPERS:
        pkg = out / f"ReviveAero-{wid}"
        if pkg.exists():
            shutil.rmtree(pkg)
        images = pkg / "contents/images"
        images.mkdir(parents=True)
        f = src / f"{master}.jpg"
        im = Image.open(f).convert("RGB")
        assert im.size == (3840, 2160), (f, im.size)
        shutil.copyfile(f, images / "3840x2160.jpg")
        im.resize((1920, 1080), Image.LANCZOS).save(images / "1920x1080.jpg", quality=92, subsampling=0)
        im.crop((192, 0, 3648, 2160)).resize((1920, 1200), Image.LANCZOS).save(images / "1920x1200.jpg", quality=92, subsampling=0)
        im.resize((400, 225), Image.LANCZOS).save(pkg / "contents/screenshot.jpg", quality=88)
        (pkg / "metadata.json").write_text(json.dumps({"KPlugin": {
            "Authors": [{"Name": "ReviveAero contributors"}],
            "Id": f"ReviveAero-{wid}", "License": "CC-BY-SA-4.0", "Name": f"ReviveAero {name}"}}, indent=2) + "\n")
        print("wallpaper", wid)


if __name__ == "__main__":
    main()
