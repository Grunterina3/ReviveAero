#!/usr/bin/env python3
"""Generate the ReviveAero glossy icon theme.

Skeuomorphic, saturated, glossy icons with reflections and soft shadows.
KDE renders icons with QtSvg, so everything is built from paths and
gradients only (no filters, masks or clipping). Shadows are radial gradients.
Icons not drawn here are inherited from Breeze.

usage: gen-icons.py OUTDIR   (writes OUTDIR/ReviveAero/{index.theme,scalable/...})
"""
import os, pathlib, sys

OUT = pathlib.Path(sys.argv[1]) / "ReviveAero"


class Icon:
    """64x64 SVG builder with per-icon gradient ids."""

    def __init__(self):
        self.defs, self.body, self.n = [], [], 0

    def _id(self):
        self.n += 1
        return f"g{self.n}"

    def lin(self, stops, x1=0, y1=0, x2=0, y2=1, units="objectBoundingBox"):
        i = self._id()
        st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<linearGradient id="{i}" gradientUnits="{units}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>')
        return f"url(#{i})"

    def rad(self, stops, cx=0.5, cy=0.5, r=0.5, fx=None, fy=None):
        i = self._id()
        st = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}" fx="{fx if fx is not None else cx}" '
                         f'fy="{fy if fy is not None else cy}">{st}</radialGradient>')
        return f"url(#{i})"

    def add(self, s):
        self.body.append(s)
        return self

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
                f'<defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>\n')


def gloss3(light, mid, dark):
    """Vertical glossy body: light top, hard split, saturated bottom."""
    return [(0, light, 1), (0.48, mid, 1), (0.52, dark, 1), (1, mid, 1)]


def shadow(ic, cx=32, cy=58, rx=24, ry=4, a=0.38):
    g = ic.rad([(0, "#06243F", a), (1, "#06243F", 0)])
    ic.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{g}"/>')


def gloss_ellipse(ic, cx, cy, rx, ry, a=0.75):
    g = ic.lin([(0, "#FFFFFF", a), (1, "#FFFFFF", 0)])
    ic.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{g}"/>')


# ---------------------------------------------------------------- glyphs --
# Each glyph: list of (path-in-24-box, mode) with mode "fill" or "stroke".
GLYPHS = {
    "home": [("M3 12 L12 4 L21 12 M6 10 V20 H10 V14 H14 V20 H18 V10", "stroke")],
    "doc": [("M6 5 H18 M6 9.5 H18 M6 14 H18 M6 18.5 H14", "stroke")],
    "down": [("M12 3 V15 M6.5 10 L12 15.5 L17.5 10 M5 20 H19", "stroke")],
    "music": [("M9 18 V5 L19 3 V16", "stroke"), ("M9 18 m-3.2 0 a3.2 2.6 0 1 0 6.4 0 a3.2 2.6 0 1 0 -6.4 0 Z "
                                                   "M19 16 m-3.2 0 a3.2 2.6 0 1 0 6.4 0 a3.2 2.6 0 1 0 -6.4 0 Z", "fill")],
    "picture": [("M3 5 H21 V19 H3 Z", "stroke"), ("M4 18 L10 11 L14 15 L16.5 12.5 L20 18 Z M16 8 m-2 0 a2 2 0 1 0 4 0 a2 2 0 1 0 -4 0", "fill")],
    "film": [("M4 4 H20 V20 H4 Z M8 4 V20 M16 4 V20 M4 9 H8 M4 15 H8 M16 9 H20 M16 15 H20", "stroke")],
    "desktop": [("M3 4 H21 V16 H3 Z M9 20 H15 M12 16 V20", "stroke")],
    "globe": [("M12 3 a9 9 0 1 0 0.01 0 Z M3 12 H21 M12 3 C7 8 7 16 12 21 M12 3 C17 8 17 16 12 21", "stroke")],
    "gear": [("M12 8 a4 4 0 1 0 0.01 0 Z M12 2 V5 M12 19 V22 M2 12 H5 M19 12 H22 M4.9 4.9 L7 7 M17 17 L19.1 19.1 "
              "M4.9 19.1 L7 17 M17 7 L19.1 4.9", "stroke")],
    "magnifier": [("M10 3 a7 7 0 1 0 0.01 0 Z M15 15 L21 21", "stroke")],
    "star": [("M12 2.5 L14.8 8.6 L21.4 9.3 L16.4 13.7 L17.9 20.2 L12 16.8 L6.1 20.2 L7.6 13.7 L2.6 9.3 L9.2 8.6 Z", "fill")],
    "play": [("M8 5 L19 12 L8 19 Z", "fill")],
    "zip": [("M12 2 V22 M10 4 H14 M10 8 H14 M10 12 H14", "stroke"), ("M9.5 15 H14.5 V20 H9.5 Z", "fill")],
    "code": [("M8 6 L3 12 L8 18 M16 6 L21 12 L16 18 M14 4 L10 20", "stroke")],
    "question": [("M8.5 8.5 C8.5 4 15.5 4 15.5 8.5 C15.5 11.5 12 11.5 12 15", "stroke"), ("M12 19.5 m-1.6 0 a1.6 1.6 0 1 0 3.2 0 a1.6 1.6 0 1 0 -3.2 0", "fill")],
    "cloud": [("M7 18 H17.5 a4 4 0 0 0 0 -8 a6 6 0 0 0 -11.3 1.6 A3.3 3.3 0 0 0 7 18 Z", "fill")],
    "share": [("M6 12 a2.6 2.6 0 1 0 0.01 0 M18 5 a2.6 2.6 0 1 0 0.01 0 M18 19 a2.6 2.6 0 1 0 0.01 0 M8.3 11 L15.7 6.2 M8.3 13 L15.7 17.8", "stroke")],
    "template": [("M5 4 H19 V20 H5 Z M5 9 H19 M10 9 V20", "stroke")],
    "gamepad": [("M6 8 H18 a4 4 0 0 1 4 4 V14 a3 3 0 0 1 -5.2 2 L15 14 H9 L7.2 16 A3 3 0 0 1 2 14 V12 a4 4 0 0 1 4 -4 Z", "stroke"),
                ("M7 11 V14 M5.5 12.5 H8.5", "stroke")],
}


def glyph(ic, name, x, y, size, color="#FFFFFF", width=2.2, emboss=True, opacity=0.95):
    s = size / 24.0
    parts = []
    for d, mode in GLYPHS[name]:
        if mode == "fill":
            parts.append((d, f'fill="{{c}}" fill-opacity="{{o}}" stroke="none"'))
        else:
            parts.append((d, f'fill="none" stroke="{{c}}" stroke-opacity="{{o}}" stroke-width="{width / s:.2f}" '
                             f'stroke-linecap="round" stroke-linejoin="round"'))
    if emboss:   # dark offset copy below gives an engraved look
        ic.add(f'<g transform="translate({x} {y + 0.9}) scale({s})">' +
               "".join(f'<path d="{d}" {a.format(c="#04396B", o=0.35)}/>' for d, a in parts) + "</g>")
    ic.add(f'<g transform="translate({x} {y}) scale({s})">' +
           "".join(f'<path d="{d}" {a.format(c=color, o=opacity)}/>' for d, a in parts) + "</g>")


# --------------------------------------------------------------- folders --
FOLDER_COLORS = {
    "aqua": ("#BDF0FF", "#3CC6F5", "#0A90D0", "#065A8C"),
    "lime": ("#EAFFC0", "#A6E22E", "#6BB516", "#3F7410"),
    "amber": ("#FFF1C4", "#FFC94A", "#E8A11A", "#9A6408"),
    "violet": ("#EBDDFF", "#B48CF2", "#8A5AD6", "#55308F"),
    "rose": ("#FFE0E6", "#FF8FA8", "#E2557A", "#8E2443"),
    "teal": ("#C9FFF4", "#3FD9C1", "#12A894", "#0A6658"),
}


def folder(color="aqua", emblem=None, open_=False):
    l, m, d, edge = FOLDER_COLORS[color]
    ic = Icon()
    shadow(ic, 32, 57.5, 27, 4.2)
    back = ic.lin([(0, m, 1), (1, d, 1)])
    ic.add(f'<path d="M6 13 a3 3 0 0 1 3 -3 H22 l4 4 H55 a3 3 0 0 1 3 3 V52 a3 3 0 0 1 -3 3 H9 a3 3 0 0 1 -3 -3 Z" '
           f'fill="{back}" stroke="{edge}" stroke-opacity="0.7"/>')
    paper = ic.lin([(0, "#FFFFFF", 1), (1, "#E3F2FA", 1)])
    ic.add(f'<path d="M11 17 H53 V40 H11 Z" fill="{paper}" stroke="#7F9DB3" stroke-opacity="0.6" transform="rotate(-2 32 28)"/>')
    ic.add(f'<path d="M13 19 H51 V40 H13 Z" fill="{paper}" stroke="#7F9DB3" stroke-opacity="0.5" transform="rotate(2.5 32 28)"/>')
    front = ic.lin(gloss3(l, m, d))
    tilt = 4 if open_ else 0
    ic.add(f'<path d="M{4 - tilt} 24 a3 3 0 0 1 3 -3 H57 a3 3 0 0 1 3 3 L{58 - tilt / 2} 52 a3 3 0 0 1 -3 3 H9 a3 3 0 0 1 -3 -3 Z" '
           f'fill="{front}" stroke="{edge}" stroke-opacity="0.85"/>')
    hl = ic.lin([(0, "#FFFFFF", 0.65), (1, "#FFFFFF", 0.05)])
    ic.add(f'<path d="M6 25 a2 2 0 0 1 2 -2 H56 a2 2 0 0 1 2 2 V37 C40 33 24 33 6 39 Z" fill="{hl}"/>')
    ic.add(f'<path d="M7.5 22.5 H56.5" stroke="#FFFFFF" stroke-opacity="0.9" stroke-linecap="round"/>')
    if emblem:
        glyph(ic, emblem, 22, 30, 20)
    return ic.svg()


# ----------------------------------------------------------------- pages --
def page(accent=("#52D4FA", "#0A90D0"), label=None, emblem=None, body="lines"):
    ic = Icon()
    shadow(ic, 33, 59.5, 20, 3.4)
    paper = ic.lin([(0, "#FFFFFF", 1), (1, "#E6F2F8", 1)])
    ic.add(f'<path d="M13 4 H41 L52 15 V58 a2 2 0 0 1 -2 2 H15 a2 2 0 0 1 -2 -2 Z" fill="{paper}" stroke="#6E8FA6" stroke-opacity="0.8"/>')
    fold = ic.lin([(0, "#FFFFFF", 1), (1, "#C9DCE6", 1)], 0, 0, 1, 1)
    ic.add(f'<path d="M41 4 V13 a2 2 0 0 0 2 2 H52 Z" fill="{fold}" stroke="#6E8FA6" stroke-opacity="0.8" stroke-linejoin="round"/>')
    if body == "lines":
        for i, w in enumerate((24, 30, 27, 30, 18)):
            ic.add(f'<rect x="18" y="{19 + i * 5}" width="{w}" height="2" rx="1" fill="#9DB3C4" fill-opacity="0.8"/>')
    elif body == "grid":
        for r in range(5):
            for c in range(3):
                ic.add(f'<rect x="{18 + c * 10}" y="{18 + r * 5.5}" width="9" height="4.5" fill="{"#C6F26A" if r == 0 else "#EAF7D4"}" '
                       f'stroke="#7CC41A" stroke-opacity="0.7" stroke-width="0.6"/>')
    elif body == "slide":
        sl = ic.lin([(0, "#FFF1C4", 1), (1, "#FFD47A", 1)])
        ic.add(f'<rect x="17" y="18" width="31" height="22" rx="2" fill="{sl}" stroke="#E8A11A" stroke-width="0.8"/>')
        ic.add('<path d="M21 36 V30 M26 36 V26 M31 36 V28 M36 36 V23 M41 36 V27" stroke="#E2557A" stroke-width="3" stroke-linecap="round"/>')
    elif body == "picture":
        sky = ic.lin([(0, "#3FAEF0", 1), (1, "#D2F1FF", 1)])
        ic.add(f'<rect x="17" y="17" width="31" height="25" rx="2" fill="{sky}" stroke="#6E8FA6" stroke-width="0.8"/>')
        grass = ic.lin([(0, "#C6F26A", 1), (1, "#5A9A12", 1)])
        ic.add(f'<path d="M17.4 36 C24 30 30 32 36 35 C40 33 44 32 47.6 33 V41.6 H17.4 Z" fill="{grass}"/>')
        ic.add('<circle cx="41" cy="23" r="3" fill="#FFFFFF" fill-opacity="0.95"/>')
    # coloured badge along the bottom with gloss
    if label or emblem:
        a1, a2 = accent
        badge = ic.lin(gloss3("#FFFFFF", a1, a2))
        ic.add(f'<rect x="10" y="44" width="38" height="13" rx="3" fill="{badge}" stroke="{a2}" stroke-opacity="0.9"/>')
        ic.add(f'<rect x="11" y="45" width="36" height="5.5" rx="2.4" fill="#FFFFFF" fill-opacity="0.45"/>')
        if label:
            ic.add(f'<text x="29" y="54.2" text-anchor="middle" font-family="Open Sans, Noto Sans, sans-serif" '
                   f'font-weight="700" font-size="8.5" fill="#FFFFFF">{label}</text>')
        if emblem:
            glyph(ic, emblem, 23, 44.6, 11.5, width=2.6, emboss=False)
    return ic.svg()


# ---------------------------------------------------------- app objects --
def orb_base(ic, colors=("#C9FAFF", "#47CCF5", "#0B74C8", "#06305E"), cx=32, cy=31, r=26):
    g = ic.rad([(0, colors[0], 1), (0.35, colors[1], 1), (0.75, colors[2], 1), (1, colors[3], 1)], 0.5, 0.78, 0.8)
    ic.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{g}" stroke="{colors[3]}" stroke-opacity="0.8"/>')


def orb_gloss(ic, cx=32, cy=31, r=26):
    gloss_ellipse(ic, cx, cy - r * 0.48, r * 0.72, r * 0.42, 0.85)


def app_terminal():
    ic = Icon()
    shadow(ic, 32, 58, 26, 3.6)
    frame = ic.lin([(0, "#F4F8FA", 1), (1, "#B8C8D3", 1)])
    ic.add(f'<rect x="5" y="8" width="54" height="44" rx="5" fill="{frame}" stroke="#4E7590"/>')
    scr = ic.lin([(0, "#0B3657", 1), (1, "#021C33", 1)])
    ic.add(f'<rect x="9" y="12" width="46" height="34" rx="2.5" fill="{scr}"/>')
    ic.add('<path d="M15 22 L21 27 L15 32" fill="none" stroke="#7CF0A0" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
           '<rect x="24" y="31" width="12" height="3" rx="1" fill="#7CF0A0"/>')
    gloss_ellipse(ic, 32, 17, 22, 6, 0.30)
    return ic.svg()


def app_settings():
    ic = Icon()
    shadow(ic)
    teeth = []
    import math
    for k in range(10):
        a0 = k * math.pi / 5
        for da, rr in ((-0.16, 27), (0.16, 27), (0.32, 22), (0.66, 22)):
            a = a0 + da
            teeth.append(f"{32 + rr * math.cos(a):.2f} {31 + rr * math.sin(a):.2f}")
    metal = ic.lin([(0, "#FFFFFF", 1), (0.48, "#D7E3EA", 1), (0.52, "#9DB3C4", 1), (1, "#C9D8E1", 1)])
    ic.add(f'<path d="M{" L".join(teeth)} Z" fill="{metal}" stroke="#4E7590" stroke-linejoin="round"/>')
    orb_base(ic, cy=31, r=12)
    orb_gloss(ic, cy=31, r=12)
    return ic.svg()


def app_editor():
    ic = Icon()
    shadow(ic, 30, 59, 20, 3.4)
    pad = ic.lin([(0, "#FFFDF2", 1), (1, "#F2EBC9", 1)])
    ic.add(f'<rect x="11" y="7" width="38" height="50" rx="3" fill="{pad}" stroke="#9A8F60"/>')
    top = ic.lin(gloss3("#DFF6FF", "#3CC6F5", "#0A90D0"))
    ic.add(f'<rect x="11" y="5" width="38" height="8" rx="2.5" fill="{top}" stroke="#08649A"/>')
    for i in range(6):
        ic.add(f'<rect x="16" y="{19 + i * 6}" width="{26 if i % 3 != 2 else 16}" height="1.6" fill="#8FC6E6"/>')
    pen = ic.lin([(0, "#FFE38A", 1), (1, "#E8A11A", 1)], 0, 0, 1, 0)
    ic.add(f'<g transform="rotate(40 44 40)"><rect x="40" y="18" width="8" height="30" rx="1.5" fill="{pen}" stroke="#9A6408"/>'
           f'<path d="M40 48 H48 L44 56 Z" fill="#FCE3C4" stroke="#9A6408" stroke-linejoin="round"/>'
           f'<path d="M42.6 53 L44 56 L45.4 53 Z" fill="#2A4459"/><rect x="40" y="14" width="8" height="5" rx="1.5" fill="#FF8FA8" stroke="#8E2443"/></g>')
    return ic.svg()


def app_store():
    ic = Icon()
    shadow(ic, 32, 58, 24, 3.6)
    bag = ic.lin(gloss3("#EAFFC0", "#A6E22E", "#6BB516"))
    ic.add('<path d="M23 20 V15 a9 9 0 0 1 18 0 V20" fill="none" stroke="#3F7410" stroke-width="3.2" stroke-linecap="round"/>')
    ic.add(f'<path d="M12 20 H52 L49 54 a3 3 0 0 1 -3 3 H18 a3 3 0 0 1 -3 -3 Z" fill="{bag}" stroke="#3F7410"/>')
    ic.add('<path d="M23 20 V24 M41 20 V24" stroke="#3F7410" stroke-width="3.2" stroke-linecap="round"/>')
    gloss_ellipse(ic, 32, 27, 17, 6, 0.6)
    glyph(ic, "down", 22, 30, 20, emboss=True)
    return ic.svg()


def app_camera():
    ic = Icon()
    shadow(ic, 32, 57, 26, 3.6)
    body = ic.lin([(0, "#F4F8FA", 1), (0.48, "#D7E3EA", 1), (0.52, "#9DB3C4", 1), (1, "#C9D8E1", 1)])
    ic.add(f'<path d="M6 20 a4 4 0 0 1 4 -4 H20 l3 -5 H41 l3 5 H54 a4 4 0 0 1 4 4 V48 a4 4 0 0 1 -4 4 H10 a4 4 0 0 1 -4 -4 Z" fill="{body}" stroke="#4E7590"/>')
    ring = ic.lin([(0, "#2A4459", 1), (1, "#0B2A44", 1)])
    ic.add(f'<circle cx="32" cy="33" r="15" fill="{ring}"/>')
    orb_base(ic, cx=32, cy=33, r=11)
    ic.add('<circle cx="28" cy="29" r="3.5" fill="#FFFFFF" fill-opacity="0.85"/>')
    ic.add('<rect x="47" y="20" width="6" height="3.5" rx="1.2" fill="#FFB3A8" stroke="#9E1F24" stroke-width="0.6"/>')
    return ic.svg()


def app_photos():
    ic = Icon()
    shadow(ic, 33, 58, 25, 3.6)
    ic.add('<g transform="rotate(-6 32 32)"><rect x="9" y="10" width="44" height="38" rx="2" fill="#FFFFFF" stroke="#6E8FA6"/></g>')
    frame = ic.lin([(0, "#FFFFFF", 1), (1, "#E3EEF4", 1)])
    ic.add(f'<rect x="8" y="12" width="48" height="40" rx="2.5" fill="{frame}" stroke="#4E7590"/>')
    sky = ic.lin([(0, "#3FAEF0", 1), (1, "#D2F1FF", 1)])
    ic.add(f'<rect x="12" y="16" width="40" height="32" fill="{sky}"/>')
    grass = ic.lin([(0, "#C6F26A", 1), (1, "#5A9A12", 1)])
    ic.add(f'<path d="M12 40 C20 33 28 35 34 38 C40 35 46 34 52 36 V48 H12 Z" fill="{grass}"/>')
    ic.add('<circle cx="44" cy="23" r="3.5" fill="#FFFFFF"/>')
    ic.add('<ellipse cx="22" cy="23" rx="6" ry="2.5" fill="#FFFFFF" fill-opacity="0.9"/>')
    gloss_ellipse(ic, 32, 20, 20, 5, 0.35)
    return ic.svg()


def app_archive():
    ic = Icon()
    shadow(ic, 32, 58, 25, 3.6)
    box = ic.lin(gloss3("#EAFFC0", "#A6E22E", "#6BB516"))
    lid = ic.lin(gloss3("#F3FFD6", "#C6F26A", "#7CC41A"))
    ic.add(f'<path d="M9 22 H55 V52 a3 3 0 0 1 -3 3 H12 a3 3 0 0 1 -3 -3 Z" fill="{box}" stroke="#3F7410"/>')
    ic.add(f'<rect x="6" y="13" width="52" height="11" rx="2.5" fill="{lid}" stroke="#3F7410"/>')
    ic.add('<rect x="29" y="13" width="6" height="42" fill="#FFFFFF" fill-opacity="0.85"/>')
    for i in range(6):
        ic.add(f'<rect x="{29 if i % 2 else 31}" y="{16 + i * 6}" width="4" height="2.4" rx="0.8" fill="#5E7A8E"/>')
    gloss_ellipse(ic, 32, 30, 20, 4, 0.45)
    return ic.svg()


def app_installer():
    ic = Icon()
    shadow(ic, 32, 58, 24, 3.6)
    disc = ic.rad([(0, "#FFFFFF", 1), (0.25, "#E8FCFF", 1), (0.5, "#C4F3FF", 1), (0.7, "#F3FFD6", 1), (0.85, "#EBDDFF", 1), (1, "#9DB3C4", 1)])
    ic.add(f'<circle cx="32" cy="31" r="25" fill="{disc}" stroke="#6E8FA6"/>')
    ic.add('<circle cx="32" cy="31" r="7" fill="#FFFFFF" stroke="#6E8FA6"/><circle cx="32" cy="31" r="2.5" fill="#B8C8D3"/>')
    gloss_ellipse(ic, 28, 18, 16, 7, 0.6)
    # aqua arrow orb at the lower right
    orb_base(ic, cx=46, cy=45, r=12)
    glyph(ic, "down", 38.5, 37.5, 15, width=3.0, emboss=False)
    orb_gloss(ic, cx=46, cy=45, r=12)
    return ic.svg()


def app_help():
    ic = Icon()
    shadow(ic)
    import math
    ic.add('<circle cx="32" cy="31" r="25" fill="#FFFFFF" stroke="#8E2443"/>')
    for k in range(4):
        a0 = k * math.pi / 2 + math.pi / 4
        p = []
        for a, r in ((a0 - 0.42, 25), (a0 + 0.42, 25), (a0 + 0.42, 13), (a0 - 0.42, 13)):
            p.append(f"{32 + r * math.cos(a):.2f} {31 + r * math.sin(a):.2f}")
        red = ic.lin(gloss3("#FFD2CC", "#F0605A", "#B8262B"))
        ic.add(f'<path d="M{p[0]} A25 25 0 0 1 {p[1]} L{p[2]} A13 13 0 0 0 {p[3]} Z" fill="{red}"/>')
    ic.add('<circle cx="32" cy="31" r="13" fill="none" stroke="#8E2443" stroke-opacity="0.7"/>')
    orb_gloss(ic)
    return ic.svg()


def app_browser():
    ic = Icon()
    shadow(ic)
    orb_base(ic)
    land = ic.lin([(0, "#E2FBA8", 1), (1, "#5A9A12", 1)])
    ic.add(f'<path d="M14 22 C18 16 26 14 30 17 C33 20 28 24 30 28 C32 32 26 36 22 35 C18 34 18 29 14 28 Z '
           f'M36 12 C42 12 50 18 52 26 C49 27 46 24 42 26 C38 28 41 33 44 36 C46 40 42 46 37 48 C35 43 36 38 33 35 '
           f'C31 31 36 27 36 22 C36 18 33 15 36 12 Z" fill="{land}" fill-opacity="0.95"/>')
    orb_gloss(ic)
    ic.add('<ellipse cx="44" cy="45" rx="5" ry="2.4" fill="#FFFFFF" fill-opacity="0.35" transform="rotate(-35 44 45)"/>')
    return ic.svg()


def logo_orb():
    """start-here / distributor-logo: the ReviveAero emblem itself."""
    p = pathlib.Path(__file__).resolve().parent.parent / "design/logo/reviveaero-emblem.svg"
    return p.read_text()


# ---------------------------------------------------------------- devices --
def dev_computer():
    ic = Icon()
    shadow(ic, 32, 59, 22, 3)
    stand = ic.lin([(0, "#D7E3EA", 1), (1, "#7F9DB3", 1)])
    ic.add(f'<path d="M26 46 H38 L40 56 H24 Z" fill="{stand}" stroke="#4E7590"/>')
    bezel = ic.lin([(0, "#3A5A73", 1), (1, "#0B2A44", 1)])
    ic.add(f'<rect x="4" y="7" width="56" height="41" rx="4" fill="{bezel}" stroke="#021C33"/>')
    sky = ic.lin([(0, "#3FAEF0", 1), (1, "#D2F1FF", 1)])
    ic.add(f'<rect x="8" y="11" width="48" height="31" rx="1" fill="{sky}"/>')
    grass = ic.lin([(0, "#C6F26A", 1), (1, "#5A9A12", 1)])
    ic.add(f'<path d="M8 34 C18 28 28 30 34 33 C42 30 50 30 56 31 V42 H8 Z" fill="{grass}"/>')
    gloss_ellipse(ic, 26, 13, 26, 7, 0.45)
    ic.add('<circle cx="32" cy="45.2" r="1" fill="#52D4FA"/>')
    return ic.svg()


def dev_harddisk():
    ic = Icon()
    shadow(ic, 32, 54, 26, 3.6)
    body = ic.lin([(0, "#FFFFFF", 1), (0.48, "#D7E3EA", 1), (0.52, "#A9BFCC", 1), (1, "#C9D8E1", 1)])
    ic.add(f'<rect x="5" y="18" width="54" height="32" rx="5" fill="{body}" stroke="#4E7590"/>')
    ic.add('<rect x="10" y="38" width="30" height="5" rx="2" fill="#5E7A8E" fill-opacity="0.6"/>')
    led = ic.rad([(0, "#E8FCFF", 1), (0.5, "#52D4FA", 1), (1, "#0A80C4", 1)])
    ic.add(f'<circle cx="50" cy="40.5" r="3.2" fill="{led}" stroke="#08466F" stroke-width="0.6"/>')
    gloss_ellipse(ic, 32, 23, 24, 4, 0.7)
    return ic.svg()


def dev_usb():
    ic = Icon()
    shadow(ic, 32, 58, 16, 3)
    metal = ic.lin([(0, "#FFFFFF", 1), (1, "#9DB3C4", 1)], 0, 0, 1, 0)
    ic.add(f'<rect x="24" y="5" width="16" height="15" rx="1.5" fill="{metal}" stroke="#4E7590"/>')
    ic.add('<rect x="28" y="9" width="3" height="3" fill="#4E7590"/><rect x="33" y="9" width="3" height="3" fill="#4E7590"/>')
    body = ic.lin(gloss3("#C4F3FF", "#3CC6F5", "#0A90D0"), 0, 0, 1, 0)
    ic.add(f'<rect x="19" y="18" width="26" height="38" rx="6" fill="{body}" stroke="#08466F"/>')
    ic.add('<rect x="21" y="20" width="10" height="34" rx="4.5" fill="#FFFFFF" fill-opacity="0.35"/>')
    return ic.svg()


def dev_optical():
    ic = Icon()
    shadow(ic, 32, 58, 22, 3)
    disc = ic.rad([(0, "#FFFFFF", 1), (0.3, "#FFE0E6", 1), (0.45, "#C4F3FF", 1), (0.6, "#F3FFD6", 1), (0.75, "#EBDDFF", 1), (0.9, "#C4F3FF", 1), (1, "#9DB3C4", 1)])
    ic.add(f'<circle cx="32" cy="31" r="26" fill="{disc}" stroke="#6E8FA6"/>')
    ic.add('<circle cx="32" cy="31" r="7.5" fill="#F4F8FA" stroke="#6E8FA6"/><circle cx="32" cy="31" r="3" fill="#FFFFFF" stroke="#9DB3C4"/>')
    ic.add('<path d="M32 31 L58 22 A26 26 0 0 1 58 40 Z" fill="#FFFFFF" fill-opacity="0.35"/>')
    return ic.svg()


def trash(full=False):
    ic = Icon()
    shadow(ic, 32, 59, 20, 3.2)
    glass = ic.lin([(0, "#E8FCFF", 0.75), (0.5, "#8FE6FF", 0.55), (1, "#3CC6F5", 0.7)], 0, 0, 1, 0)
    if full:
        ic.add('<path d="M20 14 C16 8 24 4 28 8 C30 3 38 4 38 9 C43 5 49 10 45 15 Z" fill="#FFFFFF" stroke="#9DB3C4"/>')
        ic.add('<path d="M24 12 L30 9 M34 11 L40 8" stroke="#B8C8D3"/>')
    ic.add(f'<path d="M14 16 H50 L46 56 a3 3 0 0 1 -3 3 H21 a3 3 0 0 1 -3 -3 Z" fill="{glass}" stroke="#08649A"/>')
    for x in (24, 32, 40):
        ic.add(f'<path d="M{x} 22 L{x - (32 - x) * 0.1:.1f} 54" stroke="#FFFFFF" stroke-opacity="0.7" stroke-width="2.2" stroke-linecap="round"/>')
    rim = ic.lin(gloss3("#FFFFFF", "#C9ECFC", "#7CCBEE"))
    ic.add(f'<rect x="11" y="12" width="42" height="7" rx="3" fill="{rim}" stroke="#08649A"/>')
    ic.add('<path d="M17 22 L20 52" stroke="#FFFFFF" stroke-opacity="0.8" stroke-width="3" stroke-linecap="round"/>')
    return ic.svg()


def generic_unknown():
    return page(accent=("#B3C8D6", "#5E7A8E"), emblem="question")


# ------------------------------------------------------------- the theme --
def build():
    icons = {
        "places": {
            "folder": folder("aqua"),
            "folder-open": folder("aqua", open_=True),
            "user-home": folder("aqua", "home"),
            "user-desktop": folder("teal", "desktop"),
            "folder-documents": folder("aqua", "doc"),
            "folder-download": folder("lime", "down"),
            "folder-music": folder("violet", "music"),
            "folder-pictures": folder("amber", "picture"),
            "folder-videos": folder("rose", "film"),
            "folder-templates": folder("aqua", "template"),
            "folder-publicshare": folder("teal", "share"),
            "folder-network": folder("aqua", "globe"),
            "folder-cloud": folder("aqua", "cloud"),
            "folder-favorites": folder("amber", "star"),
            "folder-games": folder("lime", "gamepad"),
            "folder-development": folder("violet", "code"),
            "user-trash": trash(False),
            "user-trash-full": trash(True),
            "network-workgroup": app_browser(),
            "start-here": logo_orb(),
            "start-here-kde": logo_orb(),
            "start-here-kde-plasma": logo_orb(),
            "distributor-logo": logo_orb(),
        },
        "mimetypes": {
            "text-plain": page(emblem=None, label="TXT", accent=("#8FAABD", "#4E7590")),
            "text-x-generic": page(label="TXT", accent=("#8FAABD", "#4E7590")),
            "text-html": page(emblem="globe", accent=("#52D4FA", "#0A90D0")),
            "text-x-script": page(emblem="code", accent=("#B48CF2", "#8A5AD6")),
            "application-x-shellscript": page(emblem="code", accent=("#B48CF2", "#8A5AD6")),
            "application-x-executable": page(emblem="gear", accent=("#8FAABD", "#4E7590")),
            "application-pdf": page(label="PDF", accent=("#F0605A", "#B8262B")),
            "image-x-generic": page(body="picture", emblem="picture", accent=("#FFC94A", "#E8A11A")),
            "audio-x-generic": page(emblem="music", accent=("#B48CF2", "#8A5AD6")),
            "video-x-generic": page(emblem="play", accent=("#FF8FA8", "#E2557A")),
            "package-x-generic": app_archive(),
            "application-x-archive": app_archive(),
            "application-zip": app_archive(),
            "x-office-document": page(body="lines", label="DOC", accent=("#52D4FA", "#0A90D0")),
            "x-office-spreadsheet": page(body="grid", label="XLS", accent=("#A6E22E", "#6BB516")),
            "x-office-presentation": page(body="slide", label="PPT", accent=("#FFC94A", "#E8A11A")),
            "application-vnd.oasis.opendocument.text": page(body="lines", label="ODT", accent=("#52D4FA", "#0A90D0")),
            "application-vnd.oasis.opendocument.spreadsheet": page(body="grid", label="ODS", accent=("#A6E22E", "#6BB516")),
            "application-vnd.oasis.opendocument.presentation": page(body="slide", label="ODP", accent=("#FFC94A", "#E8A11A")),
            "inode-directory": folder("aqua"),
            "unknown": generic_unknown(),
            "application-octet-stream": generic_unknown(),
        },
        "apps": {
            "system-file-manager": folder("aqua", "magnifier"),
            "org.kde.dolphin": folder("aqua", "magnifier"),
            "utilities-terminal": app_terminal(),
            "org.kde.konsole": app_terminal(),
            "preferences-system": app_settings(),
            "systemsettings": app_settings(),
            "org.kde.systemsettings": app_settings(),
            "accessories-text-editor": app_editor(),
            "org.kde.kate": app_editor(),
            "kate": app_editor(),
            "system-software-install": app_store(),
            "org.kde.discover": app_store(),
            "plasmadiscover": app_store(),
            "applets-screenshooter": app_camera(),
            "org.kde.spectacle": app_camera(),
            "image-viewer": app_photos(),
            "org.kde.gwenview": app_photos(),
            "utilities-file-archiver": app_archive(),
            "org.kde.ark": app_archive(),
            "calamares": app_installer(),
            "system-installer": app_installer(),
            "help-browser": app_help(),
            "help-contents": app_help(),
            "org.kde.khelpcenter": app_help(),
            "internet-web-browser": app_browser(),
            "org.kde.okular": page(emblem="magnifier", accent=("#F0605A", "#B8262B")),
        },
        "devices": {
            "computer": dev_computer(),
            "video-display": dev_computer(),
            "drive-harddisk": dev_harddisk(),
            "drive-removable-media": dev_usb(),
            "drive-removable-media-usb": dev_usb(),
            "media-flash": dev_usb(),
            "media-optical": dev_optical(),
            "drive-optical": dev_optical(),
        },
    }
    import shutil
    if (OUT / "scalable").exists():
        shutil.rmtree(OUT / "scalable")
    count, written = 0, {}
    for ctx, items in icons.items():
        d = OUT / "scalable" / ctx
        d.mkdir(parents=True, exist_ok=True)
        for name, svg in items.items():
            f = d / f"{name}.svg"
            if svg in written:   # identical artwork under another name: relative symlink
                f.symlink_to(os.path.relpath(written[svg], d))
            else:
                f.write_text(svg)
                written[svg] = f
            count += 1
    dirs = ",".join(f"scalable/{c}" for c in icons)
    sections = "".join(f"\n[scalable/{c}]\nContext={c.capitalize()}\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\n"
                       for c in icons)
    (OUT / "index.theme").write_text(f"""[Icon Theme]
Name=ReviveAero
Comment=Glossy, skeuomorphic icons with reflections and soft shadows
Inherits=breeze,hicolor
Example=folder
DisplayDepth=32
LinkOverlay=link
LockOverlay=lockoverlay
ZipOverlay=zip
DesktopDefault=48
ToolbarDefault=22
MainToolbarDefault=22
SmallDefault=16
PanelDefault=48
DialogDefault=32
FollowsColorScheme=false
Directories={dirs}
{sections}""")
    print(f"icons: {count} -> {OUT}")


if __name__ == "__main__":
    build()
