#!/usr/bin/env python3
"""Render the installer's branding images from the rendered brand art.

usage: brandimg.py DESIGN_DIR OUTDIR
Writes sidebar.jpg, logo.png (sidebar), icon.png (window icon) and welcome.png (welcome
page: the wordmark). Needs python3-pil.
"""
import pathlib, sys
from PIL import Image

design, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)


art = design / "art"
emblem = Image.open(art / "emblem.png")
emblem.resize((160, 160), Image.LANCZOS).save(out / "logo.png")
emblem.resize((128, 128), Image.LANCZOS).save(out / "icon.png")
word = Image.open(art / "wordmark.png")
word = word.crop(word.getbbox())
word.resize((560, round(word.height * 560 / word.width)), Image.LANCZOS).save(out / "welcome.png")
# sidebar: a tall slice of the light-ribbon background
side = Image.open(art / "boot.jpg").convert("RGB").crop((1080, 0, 1540, 1080))
side.save(out / "sidebar.jpg", quality=92)
print("branding images ->", out)
