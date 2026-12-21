#!/usr/bin/env python3
"""Generate KDE color schemes from design/tokens.json.

  ReviveAero.colors      light app scheme (windows, views, buttons): white glass with aqua
  ReviveAero Lite        same colours; the "Lite" difference lives in Kvantum/Plasma, not here
  plasma 'colors'        the Plasma theme's own scheme: white text on deep-aqua glass

Usage: gen-colors.py <app-scheme-out> <plasma-colors-out>
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from aerolib import TOKENS, hex_to_rgb, mix

C = TOKENS["color"]
A, L, I, S = C["aqua"], C["lime"], C["ink"], C["status"]


def rgb(h):
    return ",".join(str(v) for v in hex_to_rgb(h))


def group(name, bg, bg_alt, fg, fg_inactive, deco_focus=A["500"], deco_hover=A["300"]):
    return f"""[{name}]
BackgroundAlternate={rgb(bg_alt)}
BackgroundNormal={rgb(bg)}
DecorationFocus={rgb(deco_focus)}
DecorationHover={rgb(deco_hover)}
ForegroundActive={rgb(A['500'])}
ForegroundInactive={rgb(fg_inactive)}
ForegroundLink={rgb(A['700'])}
ForegroundNegative={rgb(S['negative'])}
ForegroundNeutral={rgb('#C7860C')}
ForegroundNormal={rgb(fg)}
ForegroundPositive={rgb(L['600'])}
ForegroundVisited={rgb('#6A4FB3')}

"""


def app_scheme():
    window, view = "#EEF7FC", "#FFFFFF"
    out = "[ColorEffects:Disabled]\nColor=238,247,252\nColorAmount=0\nColorEffect=0\nContrastAmount=0.65\nContrastEffect=1\nIntensityAmount=0.1\nIntensityEffect=2\n\n"
    out += "[ColorEffects:Inactive]\nChangeSelectionColor=true\nColor=112,111,110\nColorAmount=0.025\nColorEffect=2\nContrastAmount=0.1\nContrastEffect=2\nEnable=false\nIntensityAmount=0\nIntensityEffect=0\n\n"
    out += group("Colors:Button", "#F4FBFF", "#E2F3FC", I["900"], I["500"])
    out += group("Colors:Complementary", A["900"], A["800"], "#FFFFFF", A["200"])
    out += group("Colors:Header", "#DDF1FB", "#CFEAF8", I["900"], I["500"])
    out += group("Colors:Header[Inactive]", "#E8F4FA", "#DDEEF7", I["700"], I["300"])
    out += group("Colors:Selection", A["500"], A["400"], "#FFFFFF", A["100"], A["700"], A["300"])
    out += group("Colors:Tooltip", "#F7FDFF", "#E8F7FE", I["900"], I["500"])
    out += group("Colors:View", view, "#F2FAFE", I["900"], I["500"])
    out += group("Colors:Window", window, "#E3F1F9", I["900"], I["500"])
    out += f"""[General]
ColorScheme=ReviveAero
Name=ReviveAero
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={rgb('#BFE8FA')}
activeBlend={rgb('#FFFFFF')}
activeForeground={rgb('#0B2A44')}
inactiveBackground={rgb('#E1EEF5')}
inactiveBlend={rgb('#FFFFFF')}
inactiveForeground={rgb(I['500'])}
"""
    return out


def plasma_scheme():
    """Plasma panels and popups are deep-aqua glass with white text."""
    deep, deep_alt = "#0B4C78", "#0A3F66"
    out = group("Colors:Window", deep, deep_alt, "#FFFFFF", A["100"])
    out += group("Colors:View", "#0E5788", deep_alt, "#FFFFFF", A["100"])
    out += group("Colors:Button", "#1A6A9E", "#135E91", "#FFFFFF", A["100"])
    out += group("Colors:Selection", A["400"], A["300"], "#FFFFFF", A["50"], A["300"], A["200"])
    out += group("Colors:Tooltip", "#0E5788", deep_alt, "#FFFFFF", A["100"])
    out += group("Colors:Complementary", "#06305E", "#0B3657", "#FFFFFF", A["100"])
    out += group("Colors:Header", "#126096", "#0E5788", "#FFFFFF", A["100"])
    return out.replace(f"ForegroundLink={rgb(A['700'])}", f"ForegroundLink={rgb(A['200'])}") \
              .replace(f"ForegroundActive={rgb(A['500'])}", f"ForegroundActive={rgb(A['200'])}") \
              .replace(f"ForegroundPositive={rgb(L['600'])}", f"ForegroundPositive={rgb(L['300'])}")


if __name__ == "__main__":
    a, p = map(pathlib.Path, sys.argv[1:3])
    a.parent.mkdir(parents=True, exist_ok=True); p.parent.mkdir(parents=True, exist_ok=True)
    a.write_text(app_scheme()); p.write_text(plasma_scheme())
    print("wrote", a, p)
