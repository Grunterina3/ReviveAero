#!/usr/bin/env python3
"""Render the glass streak texture: soft diagonal light bands like the
reflections on a sheet of glass. Seamless in both directions.

usage: make-streaks.py OUT.png [SIZE]
White with varying alpha; overlay it on glass at 10-25 % opacity.
The bands run at about 63 degrees (level sets of 2x + y), so the texture
repeats every SIZE/2 px horizontally and every SIZE px vertically.
"""
import sys
import numpy as np
from PIL import Image

out = sys.argv[1]
T = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
y, x = np.mgrid[0:T, 0:T].astype(np.float64)
s = ((2 * x + y) / T) % 1.0            # position across the bands, 0..1 per period
t = (-x + 2 * y) / T                   # position along the bands (for fading)


def band(center, width, strength, soft=1.0):
    d = np.abs(((s - center + 0.5) % 1.0) - 0.5)          # wrapped distance
    core = np.clip(1 - d / width, 0, 1)
    return strength * core ** (1.6 * soft)


# A broad soft sheen with thin bright edges, then a pair of narrow streaks,
# irregularly spaced so the repetition is hard to spot.
a = (band(0.14, 0.100, 0.55, 0.55) + band(0.27, 0.030, 0.35, 0.6) + band(0.62, 0.055, 0.28, 0.6))
# Fade the bands in and out along their length (still seamless: integer frequencies).
fade = 0.55 + 0.30 * np.sin(2 * np.pi * t + 0.7) + 0.15 * np.sin(2 * np.pi * 2 * t + 2.1)
a = np.clip(a * np.clip(fade, 0.15, 1.0), 0, 1)
img = np.zeros((T, T, 4), np.uint8)
img[..., :3] = 255
img[..., 3] = (a * 255).round().astype(np.uint8)
Image.fromarray(img, "RGBA").save(out)
print("streaks ->", out)
