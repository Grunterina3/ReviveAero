#!/usr/bin/env python3
"""Generate the ReviveAero Plasma desktop theme (Plasma 6 / KSvg).

Layout written to <out>/ (normally packages/reviveaero-plasma-theme/desktoptheme/ReviveAero):
  metadata.json, plasmarc, colors
  widgets/   base set: used when KWin's Background Contrast effect is OFF
             (that is what "reduced effects" turns off), so it is near-opaque glass
  translucent/widgets, translucent/dialogs
             used when Background Contrast is ON: see-through blurred glass
Missing files fall back to Breeze, so only what we restyle is generated.
"""
import json, sys, pathlib, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from aerolib import glass_svg, raster_frame, Atlas, glass_frame, shadow_frame, hint, write_svg, SIDES, TOKENS

OUT = pathlib.Path(sys.argv[1])
A = TOKENS["color"]["aqua"]
VERSION = "0.6.0"


def ids(prefix=""):
    p = f"{prefix}-" if prefix else ""
    return {s: f"{p}{s}" for s in SIDES}


def border_ids(prefix=""):
    return {s: v for s, v in ids(prefix).items() if s != "center"}


DARK, LIGHT = "#021C33", "#FFFFFF"


def masks(at, B, r, W, H, corners=(1, 1, 1, 1)):
    raster_frame(at, {k: f"mask-{k}" for k in SIDES}, glass_svg(W, H, r, [(0, "#000", 1), (1, "#000", 1)], [], corners=corners), B, W, H)


def panel_background(solid):
    """The taskbar: clear tinted glass, a bright upper half with a hard
    horizon, deep below it, light welling up from the bottom."""
    at = Atlas(); B, W, H = 4, 104, 56
    body = [(0, "#EAF8FF", .66), (.45, "#4FA6DC", .60), (.47, "#04335E", .74), (.80, "#0A5590", .68), (1, "#2F9FE0", .70)]
    svg = glass_svg(W, H, 0, body, [(DARK, .62), (LIGHT, .72)], under=("#2B7FBC", .97) if solid else None)
    raster_frame(at, ids(), svg, B, W, H); masks(at, B, 0, W, H)
    shadow_frame(at, {s: f"shadow-{s}" for s in SIDES if s != "center"}, S=12, strength=.42)
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def dialog_background(solid, B=8, r=7, S=20):
    """Menus and popups: the same glass with light falling from the top left."""
    at = Atlas(); W = H = 16 * B
    body = [(0, "#D3F0FF", .66), (.16, "#5FB4E6", .62), (.30, "#1F7FC0", .66), (.72, "#0B568F", .72), (1, "#1C7DBC", .72)]
    svg = glass_svg(W, H, r, body, [(DARK, .78), (LIGHT, .62)], under=("#2A78B2", .97) if solid else None, inner=(LIGHT, .22))
    raster_frame(at, ids(), svg, B, W, H); masks(at, B, r, W, H)
    shadow_frame(at, {s: f"shadow-{s}" for s in SIDES if s != "center"}, S=S, strength=.55)
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def tasks():
    """Taskbar buttons: glass keys lit from below."""
    at = Atlas(); B, r, W, H = 6, 4, 96, 48
    G = lambda a, b, c, d: [(0, LIGHT, a), (.46, "#DFF5FF", b), (.48, "#5FB6E6", c), (1, "#9EE4FF", d)]
    st = {"normal": (G(.40, .14, .04, .10), [(DARK, .50), (LIGHT, .42)], None),
          "hover": (G(.62, .28, .16, .30), [(DARK, .60), (LIGHT, .72)], ("#B8F4FF", .95, W * .62, H * .78)),
          "focus": (G(.58, .32, .20, .40), [(DARK, .72), (LIGHT, .88)], ("#7FE6FF", .85, W * .72, H * .66)),
          "minimized": (G(.18, .06, .0, .04), [(DARK, .28), (LIGHT, .20)], None),
          "attention": ([(0, "#FFF6DC", .85), (.46, "#FFD873", .60), (.48, "#F0A41C", .60), (1, "#FFC845", .75)], [("#5A3400", .75), ("#FFF2C8", .85)], ("#FFF3B8", .95, W * .66, H * .7))}
    for k, (body, rims, glow) in st.items():
        raster_frame(at, ids(k), glass_svg(W, H, r, body, rims, glow), B, W, H)
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def viewitem():
    at = Atlas(); B, r, W, H = 5, 4, 80, 40
    G = lambda k: [(0, LIGHT, .46 * k), (.48, "#D8F4FF", .20 * k), (.5, "#5CC8F5", .18 * k), (1, "#8FE8FF", .50 * k)]
    for k, (body, rims) in {"normal": (G(0), [(LIGHT, 0), (LIGHT, 0)]), "hover": (G(.72), [(DARK, .38), (LIGHT, .50)]),
                            "selected": (G(1.15), [(DARK, .55), (LIGHT, .72)]), "selected+hover": (G(1.45), [(DARK, .62), (LIGHT, .85)])}.items():
        raster_frame(at, ids(k), glass_svg(W, H, r, body, rims), B, W, H)
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def button():
    at = Atlas(); B, r, W, H = 6, 5, 80, 44
    G = lambda t, m, l, b, a: [(0, t, a), (.48, m, a), (.5, l, a), (1, b, a)]
    st = {"normal": (G("#FFFFFF", "#CDEFFC", "#6CC2EA", "#C2EFFF", .42), [(DARK, .62), (LIGHT, .62)], None),
          "hover": (G("#FFFFFF", "#A6E6FF", "#2BB4EC", "#A6F0FF", .72), [("#06406C", .85), (LIGHT, .85)], ("#D6FBFF", .85, W * .6, H * .7)),
          "pressed": (G("#3F94C8", "#17639C", "#052F56", "#0E5A90", .88), [(DARK, .85), ("#04294A", .55)], None),
          "focus": (G("#FFFFFF", "#CDEFFC", "#6CC2EA", "#C2EFFF", .50), [("#2FC0F5", 1), (LIGHT, .75)], None)}
    for k, (body, rims, glow) in st.items():
        raster_frame(at, ids(k), glass_svg(W, H, r, body, rims, glow), B, W, H)
        flat = k == "normal"      # tool buttons are flat until hovered
        raster_frame(at, ids(f"toolbutton-{k}"), glass_svg(W, H, r, [(o, c, 0 if flat else a) for o, c, a in body], [(c, 0 if flat else a) for c, a in rims], None if flat else glow), B, W, H)
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def lineedit():
    at = Atlas(); B, r, W, H = 5, 4, 80, 36
    for k, rims in {"base": [(DARK, .70), ("#9CC6DE", .60)], "hover": [("#0A5A94", .85), ("#8FDFFF", .80)], "focus": [("#0878BC", 1), ("#5FD6FF", .95)]}.items():
        raster_frame(at, ids(k), glass_svg(W, H, r, [(0, "#C9DEEA", .96), (.16, "#F4FAFD", .96), (1, "#FFFFFF", .96)], rims), B, W, H)
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def frame():
    at = Atlas(); B, r, W, H = 4, 4, 64, 64
    for k, (body, rims) in {"plain": ([(0, LIGHT, 0), (1, LIGHT, 0)], [(LIGHT, .25)]), "sunken": ([(0, DARK, .24), (1, DARK, .10)], [(DARK, .55), (LIGHT, .14)]),
                            "raised": ([(0, LIGHT, .22), (1, LIGHT, .05)], [(DARK, .30), (LIGHT, .45)])}.items():
        raster_frame(at, ids(k), glass_svg(W, H, r, body, rims), B, W, H)
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def write(rel, svg):
    write_svg(OUT / (rel + ".svgz"), svg, gz=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # base set: near-opaque, used when Background Contrast is off (reduced effects)
    write("widgets/panel-background", panel_background(True))
    write("dialogs/background", dialog_background(True))
    write("widgets/background", dialog_background(True))
    write("widgets/tooltip", dialog_background(True, B=5, r=4, S=10))
    # translucent set: blurred glass
    write("translucent/widgets/panel-background", panel_background(False))
    write("translucent/dialogs/background", dialog_background(False))
    write("translucent/widgets/background", dialog_background(False))
    write("translucent/widgets/tooltip", dialog_background(False, B=5, r=4, S=10))
    write("widgets/tasks", tasks())
    write("widgets/viewitem", viewitem())
    write("widgets/button", button())
    write("widgets/lineedit", lineedit())
    write("widgets/frame", frame())

    (OUT / "metadata.json").write_text(json.dumps({
        "KPlugin": {
            "Id": "ReviveAero",
            "Name": "ReviveAero",
            "Description": "Glass panels over sky and water",
            "Authors": [{"Name": "ReviveAero contributors"}],
            "License": "CC-BY-SA-4.0",
            "Version": VERSION,
            "Website": "https://github.com/Grunterina3/ReviveAero",
        },
        "X-Plasma-API-Minimum-Version": "6.0",
    }, indent=2) + "\n")
    (OUT / "plasmarc").write_text(
        "[ContrastEffect]\nenabled=true\ncontrast=0.35\nintensity=1.15\nsaturation=1.7\n\n"
        "[AdaptiveTransparency]\nenabled=false\n\n"
        "[Settings]\nFallbackTheme=default\n")
    subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "gen-colors.py"),
                    "/dev/null", str(OUT / "colors")], check=True, stdout=subprocess.DEVNULL)
    print("plasma theme ->", OUT)


if __name__ == "__main__":
    main()
