#!/usr/bin/env python3
"""Build the ReviveAero GRUB theme.

usage: grubtheme.py DESIGN_DIR OUTDIR
  DESIGN_DIR  the repository's design/ folder (scenes + logo)
  OUTDIR      receives reviveaero/{theme.txt, *.png, *.pf2, icons/}

Needs: a C compiler, rsvg-convert, python3-pil, grub-mkfont, fonts-open-sans.
"""
import io, os, pathlib, shutil, subprocess, sys, tempfile
from PIL import Image, ImageFilter

DESIGN, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]) / "reviveaero"
FONT_DIRS = ["/usr/share/fonts/truetype/open-sans", "/usr/share/fonts/truetype/google-fonts/ofl/opensans"]


def svg_png(svg_text, w, h=None):
    args = ["rsvg-convert", "-w", str(w)] + (["-h", str(h)] if h else [])
    return Image.open(io.BytesIO(subprocess.run(args, input=svg_text.encode(), capture_output=True, check=True).stdout)).convert("RGBA")


def nine(prefix, svg_text, size, border):
    """Render a glass box and slice it into GRUB's 9 pixmap pieces."""
    im = svg_png(svg_text, size, size)
    b = border
    boxes = {"nw": (0, 0, b, b), "n": (b, 0, size - b, b), "ne": (size - b, 0, size, b),
             "w": (0, b, b, size - b), "c": (b, b, size - b, size - b), "e": (size - b, b, size, size - b),
             "sw": (0, size - b, b, size), "s": (b, size - b, size - b, size), "se": (size - b, size - b, size, size)}
    for k, box in boxes.items():
        im.crop(box).save(OUT / f"{prefix}_{k}.png")


def glass_svg(size, r, fill_stops, rim_dark, rim_light, glow=None, gloss=True):
    stops = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in fill_stops)
    i = 4 if glow else 1
    g = ""
    if glow:
        g = (f'<rect x="1" y="1" width="{size - 2}" height="{size - 2}" rx="{r + 3}" fill="none" stroke="{glow}" '
             f'stroke-opacity="0.55" stroke-width="3" filter="url(#b)"/>')
    gl = (f'<rect x="{i + 2}" y="{i + 2}" width="{size - 2 * i - 4}" height="{(size - 2 * i) * 0.45}" rx="{r - 1}" '
          f'fill="#FFFFFF" fill-opacity="0.18"/>') if gloss else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'<defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'
            f'<filter id="b"><feGaussianBlur stdDeviation="1.6"/></filter></defs>{g}'
            f'<rect x="{i}" y="{i}" width="{size - 2 * i}" height="{size - 2 * i}" rx="{r}" fill="url(#f)" '
            f'stroke="{rim_dark}" stroke-opacity="0.8"/>'
            f'<rect x="{i + 1}" y="{i + 1}" width="{size - 2 * i - 2}" height="{size - 2 * i - 2}" rx="{r - 1}" fill="none" '
            f'stroke="{rim_light}" stroke-opacity="0.6"/>{gl}</svg>')


def icon_svg(kind):
    """Small glossy menu icons drawn here (GRUB can't use the SVG icon theme)."""
    orb = ('<circle cx="16" cy="16" r="14" fill="url(#o)" stroke="#06305E"/>'
           '<ellipse cx="16" cy="9" rx="10" ry="5.5" fill="#FFFFFF" fill-opacity="0.55"/>')
    glyph = {
        "gear": '<circle cx="16" cy="17" r="4.2" fill="none" stroke="#FFFFFF" stroke-width="2.4"/>'
                '<path d="M16 9 V11.5 M16 22.5 V25 M8 17 H10.5 M21.5 17 H24 M10.3 11.3 L12.1 13.1 M19.9 20.9 L21.7 22.7 '
                'M10.3 22.7 L12.1 20.9 M19.9 13.1 L21.7 11.3" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round"/>',
        "chip": '<rect x="10" y="11" width="12" height="12" rx="1.5" fill="none" stroke="#FFFFFF" stroke-width="2"/>'
                '<path d="M13 9 V11 M16 9 V11 M19 9 V11 M13 23 V25 M16 23 V25 M19 23 V25 M8 14 H10 M8 17 H10 M8 20 H10 '
                'M22 14 H24 M22 17 H24 M22 20 H24" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round"/>',
        "screen": '<rect x="8.5" y="10" width="15" height="10.5" rx="1.5" fill="none" stroke="#FFFFFF" stroke-width="2"/>'
                  '<path d="M13 24 H19 M16 20.5 V24" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"/>',
        "wrench": '<path d="M20.5 9.5 a4.5 4.5 0 0 0 -5.6 5.6 L9.6 20.4 a1.8 1.8 0 0 0 2.6 2.6 L17.5 17.7 a4.5 4.5 0 0 0 5.6 -5.6 '
                  'L20.6 14.6 L18.4 13.6 L17.4 11.4 Z" fill="#FFFFFF"/>',
        "power": '<path d="M12 11.6 a6.5 6.5 0 1 0 8 0 M16 8.5 V16" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round"/>',
    }
    colors = {"gear": ("#E6EEF2", "#8FAABD", "#4E7590"), "chip": ("#EAFFC0", "#7CC41A", "#3F7410"),
              "screen": ("#C4F3FF", "#1FA8E6", "#0A5E9E"), "wrench": ("#FFF1C4", "#E8A11A", "#9A6408"),
              "power": ("#FFD2CC", "#E5484D", "#8A1418")}
    a, b, c = colors[kind]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><defs>'
            f'<radialGradient id="o" cx="0.5" cy="0.75" r="0.75"><stop offset="0" stop-color="{a}"/>'
            f'<stop offset="0.5" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></radialGradient></defs>'
            f'{orb}{glyph[kind]}</svg>')


def find_font(name):
    for d in FONT_DIRS:
        p = pathlib.Path(d) / name
        if p.exists():
            return p
    raise SystemExit(f"font not found: {name}")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "icons").mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        exe = tmp / "boot"
        subprocess.run([os.environ.get("CC", "cc"), "-O2", "-ffast-math", "-o", str(exe), str(DESIGN / "scenes/boot.c"), "-lm"], check=True)
        subprocess.run([str(exe), "1920", "1080", "7", str(tmp / "bg.ppm")], check=True)
        Image.open(tmp / "bg.ppm").convert("RGB").save(OUT / "background.png", optimize=False)

    # glowing orb: the emblem over a soft aqua halo
    emblem = svg_png((DESIGN / "logo/reviveaero-emblem.svg").read_text(), 132)
    halo = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    disc = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    from PIL import ImageDraw
    ImageDraw.Draw(disc).ellipse((36, 36, 164, 164), fill=(82, 212, 250, 200))
    halo = Image.alpha_composite(halo, disc.filter(ImageFilter.GaussianBlur(18)))
    halo.alpha_composite(emblem, (34, 32))
    halo.save(OUT / "orb.png")

    # glass menu panel, selection highlight, countdown bar, scrollbar
    nine("menu", glass_svg(64, 10, [(0, "#0E5788", 0.55), (1, "#06305E", 0.72)], "#021C33", "#8FE6FF"), 64, 16)
    nine("select", glass_svg(48, 6, [(0, "#C4F3FF", 0.85), (0.48, "#52D4FA", 0.80), (0.52, "#0A90D0", 0.85), (1, "#3CC6F5", 0.85)],
                             "#04396B", "#FFFFFF", glow="#8FE6FF"), 48, 8)
    nine("progress_frame", glass_svg(24, 6, [(0, "#021C33", 0.55), (1, "#0B4C78", 0.55)], "#021C33", "#52D4FA", gloss=False), 24, 7)
    nine("progress_hl", glass_svg(24, 6, [(0, "#A6EEFF", 1), (0.48, "#1FBDF0", 1), (0.52, "#0681BC", 1), (1, "#2FC7F7", 1)],
                                  "#04396B", "#FFFFFF"), 24, 7)
    nine("scrollbar_frame", glass_svg(16, 4, [(0, "#021C33", 0.5), (1, "#021C33", 0.5)], "#021C33", "#52D4FA", gloss=False), 16, 5)
    nine("scrollbar_thumb", glass_svg(16, 4, [(0, "#C4F3FF", 1), (1, "#1FA8E6", 1)], "#04396B", "#FFFFFF"), 16, 5)

    # menu entry icons, by GRUB --class
    emblem32 = svg_png((DESIGN / "logo/reviveaero-droplet.svg").read_text(), 32)
    for cls in ("reviveaero", "debian", "gnu-linux", "linux", "gnu", "os"):
        emblem32.save(OUT / "icons" / f"{cls}.png")
    for cls, kind in (("recovery", "wrench"), ("memtest", "chip"), ("uefi-firmware", "gear"), ("efi", "gear"),
                      ("settings", "gear"), ("windows", "screen"), ("macosx", "screen"), ("shutdown", "power"),
                      ("restart", "power")):
        svg_png(icon_svg(kind), 32).save(OUT / "icons" / f"{cls}.png")

    # fonts: GRUB's own PF2 format
    for ttf, name, size in (("OpenSans-Regular.ttf", "Regular", 14), ("OpenSans-Regular.ttf", "Regular", 16),
                            ("OpenSans-Regular.ttf", "Regular", 20), ("OpenSans-Light.ttf", "Light", 36),
                            ("OpenSans-Semibold.ttf", "Semibold", 20)):
        out = OUT / f"opensans-{name.lower()}-{size}.pf2"
        subprocess.run(["grub-mkfont", "-s", str(size), "-n", "Open Sans" if name == "Regular" else f"Open Sans {name}", "-o", str(out), str(find_font(ttf))], check=True)

    (OUT / "theme.txt").write_text(THEME)
    print("grub theme ->", OUT)


THEME = """# ReviveAero GRUB theme. Artwork CC-BY-SA-4.0.
title-text: ""
desktop-image: "background.png"
desktop-image-scale-method: "crop"
desktop-color: "#06305E"
terminal-font: "Open Sans Regular 16"
terminal-box: "menu_*.png"
terminal-left: "15%"
terminal-top: "20%"
terminal-width: "70%"
terminal-height: "60%"
message-font: "Open Sans Regular 16"
message-color: "#E8FCFF"

+ image {
    left = 50%-100
    top = 4%
    width = 200
    height = 200
    file = "orb.png"
}

+ label {
    left = 0
    top = 4%+190
    width = 100%
    align = "center"
    text = "ReviveAero"
    font = "Open Sans Light Regular 36"
    color = "#E8FCFF"
}

+ boot_menu {
    left = 50%-330
    top = 44%
    width = 660
    height = 41%
    menu_pixmap_style = "menu_*.png"
    item_font = "Open Sans Regular 20"
    selected_item_font = "Open Sans Semibold Regular 20"
    item_color = "#CFEFFF"
    selected_item_color = "#03294A"
    selected_item_pixmap_style = "select_*.png"
    item_height = 40
    item_padding = 8
    item_spacing = 6
    icon_width = 32
    icon_height = 32
    item_icon_space = 14
    scrollbar = true
    scrollbar_width = 10
    scrollbar_frame = "scrollbar_frame_*.png"
    scrollbar_thumb = "scrollbar_thumb_*.png"
}

+ progress_bar {
    id = "__timeout__"
    left = 50%-220
    top = 87%
    width = 440
    height = 26
    font = "Open Sans Regular 14"
    text_color = "#E8FCFF"
    text = "@TIMEOUT_NOTIFICATION_MIDDLE@"
    bar_style = "progress_frame_*.png"
    highlight_style = "progress_hl_*.png"
}

+ label {
    left = 0
    top = 93%
    width = 100%
    align = "center"
    text = "Enter: boot    E: edit entry    C: command line"
    font = "Open Sans Regular 14"
    color = "#8FD3F0"
}
"""

if __name__ == "__main__":
    main()
