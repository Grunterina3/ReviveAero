#!/usr/bin/env python3
"""Derive the raster brand art from the rendered orb and wallpaper masters.

usage: make-emblem.py            (run from anywhere; writes design/art/ and the
                                  start button states of the start menu)
Inputs: design/art/orb.png (art/blender/icons3d.py design/art 640 48 orb) and
the "ribbons" wallpaper master. Outputs are committed; rerun by hand when the
masters change (JPEG and PNG encoders differ, so CI does not compare them).
"""
import io, pathlib, subprocess
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
ART = ROOT / "design/art"
MENU = ROOT / "packages/reviveaero-plasma-widgets/plasmoids/org.reviveaero.startmenu/contents/images"


def lit(im, strength, bright, sat):
    alpha = im.getchannel("A")
    rgb = ImageEnhance.Color(ImageEnhance.Brightness(im.convert("RGB")).enhance(bright)).enhance(sat)
    g = Image.new("L", im.size, 0)
    ImageDraw.Draw(g).ellipse((38, 110, 218, 290), fill=int(255 * strength))
    g = g.filter(ImageFilter.GaussianBlur(26))
    rgb = ImageChops.screen(rgb, Image.composite(Image.new("RGB", im.size, (170, 250, 255)), Image.new("RGB", im.size), g))
    rgb.putalpha(alpha)
    return rgb


def svg(text):
    return Image.open(io.BytesIO(subprocess.run(["rsvg-convert"], input=text.encode(), capture_output=True, check=True).stdout)).convert("RGBA")


orb = Image.open(ART / "orb.png").convert("RGBA")
emblem = orb.crop((28, 36, 612, 620)).resize((512, 512), Image.LANCZOS)
emblem.save(ART / "emblem.png")

# start button: resting, hovered (glows from below), pressed
MENU.mkdir(parents=True, exist_ok=True)
c = orb.crop((40, 40, 600, 600)).resize((256, 256), Image.LANCZOS)
c.save(MENU / "orb.png")
halo = Image.new("RGBA", c.size, (120, 235, 255, 0))
m = Image.new("L", c.size, 0)
ImageDraw.Draw(m).ellipse((8, 8, 247, 247), fill=215)
halo.putalpha(m.filter(ImageFilter.GaussianBlur(5)))
Image.alpha_composite(halo, lit(c, .75, 1.13, 1.08)).save(MENU / "orb-hover.png")
lit(c, .35, .82, 1.1).save(MENU / "orb-pressed.png")

# wordmark: the orb beside glossy lettering, for light and for dark backgrounds
for name, top, bottom, glow in (("wordmark", "#0B4C78", "#0A9FDB", "#FFFFFF"), ("wordmark-light", "#FFFFFF", "#CFF2FF", "#04294A")):
    t = svg(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="256"><defs>
<linearGradient id="t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
<filter id="b" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="5"/></filter></defs>
<g font-family="Open Sans" font-weight="300" font-size="112" letter-spacing="-1">
<text x="280" y="168" fill="{glow}" fill-opacity=".75" filter="url(#b)">Revive<tspan font-weight="600">Aero</tspan></text>
<text x="280" y="168" fill="url(#t)">Revive<tspan font-weight="600">Aero</tspan></text></g></svg>''')
    t.alpha_composite(emblem.resize((248, 248), Image.LANCZOS), (6, 4))
    t.save(ART / f"{name}.png")

# boot background (GRUB menu and Plymouth): the light ribbons in deep blue
b = Image.open(ROOT / "packages/reviveaero-wallpapers/masters/ribbons.jpg").convert("RGB").resize((1920, 1080), Image.LANCZOS)
b = ImageChops.multiply(b, Image.new("RGB", b.size, (95, 140, 190)))
edge = Image.new("L", (480, 270), 255)
ImageDraw.Draw(edge).ellipse((-40, -60, 520, 300), fill=0)
edge = edge.filter(ImageFilter.GaussianBlur(45)).resize(b.size, Image.BICUBIC)
b = Image.composite(ImageChops.multiply(b, Image.new("RGB", b.size, (70, 105, 150))), b, edge)
b.save(ART / "boot.jpg", quality=93, subsampling=0)
print("brand art -> design/art")
