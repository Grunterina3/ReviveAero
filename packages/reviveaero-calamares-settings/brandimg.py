#!/usr/bin/env python3
"""Render the installer's branding images from the ReviveAero logo sources.

usage: brandimg.py DESIGN_DIR OUTDIR
Writes logo.png (sidebar), icon.png (window icon) and welcome.png (welcome
page: the wordmark). Needs rsvg-convert and python3-pil.
"""
import io, pathlib, subprocess, sys
from PIL import Image

design, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)


def svg(path, w):
    data = subprocess.run(["rsvg-convert", "-w", str(w), str(path)], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(data)).convert("RGBA")


logo = design / "logo"
svg(logo / "reviveaero-emblem.svg", 160).save(out / "logo.png")
svg(logo / "reviveaero-emblem.svg", 128).save(out / "icon.png")

# The wordmark already pairs the emblem with the lettering.
word = svg(logo / "reviveaero-wordmark.svg", 560)
word.crop(word.getbbox()).save(out / "welcome.png")
print("branding images ->", out)
