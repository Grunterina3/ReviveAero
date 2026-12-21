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
from aerolib import Atlas, glass_frame, shadow_frame, hint, streak_overlay, write_svg, SIDES, TOKENS

OUT = pathlib.Path(sys.argv[1])
A = TOKENS["color"]["aqua"]
VERSION = "0.2.0"


def ids(prefix=""):
    p = f"{prefix}-" if prefix else ""
    return {s: f"{p}{s}" for s in SIDES}


def border_ids(prefix=""):
    return {s: v for s, v in ids(prefix).items() if s != "center"}


def deep_glass(alpha, gloss=True):
    """Tinted aqua glass. gloss=True (taskbar): bright upper half ending in a
    hard horizon. gloss=False (menus, tooltips): light at the top edge,
    deepening downward. Saturated blues, never grey: the colour of the
    desktop behind should still show through."""
    if gloss:
        return [(0, "#8ED8F8", 0.52 * alpha), (0.46, "#3A9AD6", 0.50 * alpha),
                (0.5, "#0A4E86", 0.70 * alpha), (1, "#1A73B4", 0.64 * alpha)]
    return [(0, "#4DB0E6", 0.74 * alpha), (0.08, "#1E7FC0", 0.74 * alpha),
            (0.55, "#0E5C9A", 0.80 * alpha), (1, "#0A4A80", 0.86 * alpha)]


def clamp_stops(stops):
    return [(o, c, round(min(a, 1.0), 3)) for o, c, a in stops]


RIM_DARK = ("#021C33", 0.70)
RIM_LIGHT = ("#FFFFFF", 0.45)


def panel_background(alpha):
    at = Atlas()
    body = clamp_stops(deep_glass(alpha))
    glass_frame(at, ids(), B=4, r=0, rims=[("#021C33", 0.60), ("#BFEFFF", 0.60)], body=body,
                top_fill=(body[0][1], body[0][2]), bottom_fill=(body[-1][1], body[-1][2]),
                mask_ids={s: f"mask-{s}" for s in SIDES})
    shadow_frame(at, {s: f"shadow-{s}" for s in SIDES if s != "center"}, S=10, strength=0.35)
    streak_overlay(at, 0.45)
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def dialog_background(alpha, B=7, r=6, S=18):
    at = Atlas()
    body = clamp_stops(deep_glass(alpha, gloss=False))
    glass_frame(at, ids(), B=B, r=r, rims=[RIM_DARK, RIM_LIGHT], body=body,
                top_fill=("#3A93C9", min(0.86 * alpha, 1)), bottom_fill=(body[-1][1], body[-1][2]),
                mask_ids={s: f"mask-{s}" for s in SIDES})
    shadow_frame(at, {s: f"shadow-{s}" for s in SIDES if s != "center"}, S=S, strength=0.5)
    streak_overlay(at, 0.40)
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def tasks():
    """Task buttons on the taskbar: normal, hover, focus (active), minimized, attention."""
    at = Atlas()
    states = {
        "normal":    ([("#FFFFFF", 0.30), ("#FFFFFF", 0.10)],
                      [(0, "#FFFFFF", 0.20), (0.48, "#FFFFFF", 0.08), (0.5, "#FFFFFF", 0.0), (1, "#9FE3FF", 0.10)]),
        "hover":     ([("#FFFFFF", 0.65), ("#C4F3FF", 0.35)],
                      [(0, "#FFFFFF", 0.38), (0.48, "#BDEFFF", 0.18), (0.5, "#52D4FA", 0.12), (1, "#8FE6FF", 0.55)]),
        "focus":     ([("#FFFFFF", 0.75), ("#C4F3FF", 0.45)],
                      [(0, "#FFFFFF", 0.45), (0.48, "#8FE6FF", 0.30), (0.5, "#1FBDF0", 0.32), (1, "#8FE6FF", 0.80)]),
        "minimized": ([("#FFFFFF", 0.18), ("#FFFFFF", 0.0)],
                      [(0, "#FFFFFF", 0.08), (1, "#FFFFFF", 0.02)]),
        "attention": ([("#FFE9A8", 0.80), ("#FFD66B", 0.40)],
                      [(0, "#FFF4D0", 0.45), (0.48, "#FFD66B", 0.30), (0.5, "#F2B01E", 0.35), (1, "#FFD66B", 0.75)]),
    }
    for st, (rims, body) in states.items():
        glass_frame(at, ids(st), B=5, r=4, rims=rims, body=body,
                    top_fill=(body[0][1], body[0][2]), bottom_fill=(body[-1][1], body[-1][2]))
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def viewitem():
    at = Atlas()
    states = {
        "normal":        ([("#FFFFFF", 0.0)], [(0, "#FFFFFF", 0.0), (1, "#FFFFFF", 0.0)]),
        "hover":         ([("#FFFFFF", 0.45), ("#FFFFFF", 0.12)],
                          [(0, "#FFFFFF", 0.22), (0.5, "#FFFFFF", 0.10), (1, "#8FE6FF", 0.18)]),
        "selected":      ([("#C4F3FF", 0.85), ("#FFFFFF", 0.35)],
                          [(0, "#8FE6FF", 0.55), (0.48, "#1FBDF0", 0.45), (0.5, "#0A9FDB", 0.55), (1, "#52D4FA", 0.65)]),
        "selected+hover": ([("#E8FCFF", 0.95), ("#FFFFFF", 0.45)],
                          [(0, "#C4F3FF", 0.65), (0.48, "#52D4FA", 0.55), (0.5, "#1FBDF0", 0.65), (1, "#8FE6FF", 0.80)]),
    }
    for st, (rims, body) in states.items():
        glass_frame(at, ids(st), B=4, r=3, rims=rims, body=body,
                    top_fill=(body[0][1], body[0][2]), bottom_fill=(body[-1][1], body[-1][2]))
    hint(at, "hint-tile-center", 2, 2)
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def button():
    at = Atlas()
    gloss = lambda top, mid, low, bot, a: [(0, top, a), (0.48, mid, a), (0.5, low, a), (1, bot, a)]
    states = {
        "normal":  ([RIM_DARK, ("#FFFFFF", 0.55)], gloss("#FFFFFF", "#CDEFFC", "#7CCBEE", "#B5E6FA", 0.35)),
        "hover":   ([("#08466F", 0.8), ("#FFFFFF", 0.75)], gloss("#FFFFFF", "#9EE6FF", "#2FC7F7", "#8FE6FF", 0.60)),
        "pressed": ([RIM_DARK, ("#04396B", 0.45)], gloss("#5FB8E6", "#1C6EA6", "#06345C", "#0D5486", 0.85)),
        "focus":   ([("#52D4FA", 0.95), ("#FFFFFF", 0.6)], gloss("#FFFFFF", "#CDEFFC", "#7CCBEE", "#B5E6FA", 0.40)),
    }
    for st, (rims, body) in states.items():
        for tb in ("", "toolbutton-"):
            if tb and st == "normal":
                # tool buttons are flat until hovered
                body2 = [(o, c, 0.0) for o, c, a in body]
                rims2 = [(c, 0.0) for c, a in rims]
                glass_frame(at, ids(f"toolbutton-{st}"), B=5, r=4, rims=rims2, body=body2,
                            top_fill=("#FFFFFF", 0.0), bottom_fill=("#FFFFFF", 0.0))
                continue
            glass_frame(at, ids(f"{tb}{st}"), B=5, r=4, rims=rims, body=body,
                        top_fill=(body[0][1], body[0][2]), bottom_fill=(body[-1][1], body[-1][2]))
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def lineedit():
    at = Atlas()
    states = {
        "base":  [("#021C33", 0.65), ("#021C33", 0.20)],
        "hover": [("#8FE6FF", 0.80), ("#021C33", 0.20)],
        "focus": [("#52D4FA", 1.00), ("#C4F3FF", 0.55)],
    }
    body = [(0, "#021C33", 0.32), (0.25, "#0A3F66", 0.28), (1, "#0E5788", 0.24)]
    for st, rims in states.items():
        glass_frame(at, ids(st), B=4, r=3, rims=rims, body=body,
                    top_fill=("#021C33", 0.35), bottom_fill=(body[-1][1], body[-1][2]))
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def frame():
    at = Atlas()
    looks = {
        "plain":  ([("#FFFFFF", 0.22)], [(0, "#FFFFFF", 0.0), (1, "#FFFFFF", 0.0)]),
        "sunken": ([("#021C33", 0.55), ("#FFFFFF", 0.10)], [(0, "#021C33", 0.20), (1, "#021C33", 0.10)]),
        "raised": ([("#FFFFFF", 0.45), ("#FFFFFF", 0.12)], [(0, "#FFFFFF", 0.14), (1, "#FFFFFF", 0.04)]),
    }
    for st, (rims, body) in looks.items():
        glass_frame(at, ids(st), B=3, r=3, rims=rims, body=body,
                    top_fill=(body[0][1], body[0][2]), bottom_fill=(body[-1][1], body[-1][2]))
    hint(at, "hint-stretch-borders", 4, 4)
    return at.svg()


def write(rel, svg):
    write_svg(OUT / (rel + ".svgz"), svg, gz=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # base set: near-opaque, used when Background Contrast is off (reduced effects)
    write("widgets/panel-background", panel_background(1.45))
    write("dialogs/background", dialog_background(1.12))
    write("widgets/background", dialog_background(1.12))
    write("widgets/tooltip", dialog_background(1.12, B=5, r=4, S=10))
    # translucent set: blurred glass
    write("translucent/widgets/panel-background", panel_background(1.32))
    write("translucent/dialogs/background", dialog_background(1.0))
    write("translucent/widgets/background", dialog_background(1.0))
    write("translucent/widgets/tooltip", dialog_background(1.02, B=5, r=4, S=10))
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
        "[ContrastEffect]\nenabled=true\ncontrast=0.2\nintensity=1.0\nsaturation=1.6\n\n"
        "[AdaptiveTransparency]\nenabled=false\n\n"
        "[Settings]\nFallbackTheme=default\n")
    subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "gen-colors.py"),
                    "/dev/null", str(OUT / "colors")], check=True, stdout=subprocess.DEVNULL)
    print("plasma theme ->", OUT)


if __name__ == "__main__":
    main()
