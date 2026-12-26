#!/usr/bin/env python3
"""Build the ReviveAero icon theme.

usage: icons.py MASTERS OUTDIR        write OUTDIR/ReviveAero
       icons.py --sheet OUT.png       contact sheet of the toolbar icons

Object icons (folders, apps, devices, documents) come from the 3D renders in
masters/ (made by art/blender/icons3d.py) and are resampled per size. Toolbar
icons are glossy vector drawings made here from paths and gradients only,
because KDE draws SVG icons with QtSvg. Everything else is inherited from
Breeze. Files are never symlinked: KIconLoader skips symlinked icons.
"""
import io, math, pathlib, shutil, subprocess, sys
from PIL import Image, ImageFilter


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


# ------------------------------------------------------- toolbar icons --
BLUE = ("#E6FAFF", "#5CCBF7", "#0C7FD0", "#073F75")
GREEN = ("#F1FFD0", "#A4E03A", "#4FA30C", "#285A06")
RED = ("#FFE1DA", "#FF7A62", "#CF2418", "#701009")
AMBER = ("#FFF8D6", "#FFD655", "#EE9A0B", "#8A5203")
VIOLET = ("#F3E8FF", "#C09AF5", "#7D48CF", "#42217F")
STEEL = ("#FFFFFF", "#DCE7EE", "#9FB4C3", "#3F5A6E")


def body(ic, d, pal, sw=3.0, tr=""):
    """A filled glossy shape: dark rim, hard-split gradient, inner light."""
    l, m, k, e = pal
    g = ic.lin([(0, l, 1), (0.46, m, 1), (0.52, k, 1), (1, m, 1)])
    t = f' transform="{tr}"' if tr else ""
    ic.add(f'<path d="{d}" fill="{e}" stroke="{e}" stroke-width="{sw}" stroke-linejoin="round"{t}/>'
           f'<path d="{d}" fill="{g}" stroke="#FFFFFF" stroke-opacity="0.35" stroke-width="1" stroke-linejoin="round"{t}/>')
    return ic


def line(ic, d, pal, w=9, rim=3.2):
    """A glossy stroke (check marks, bent arrows)."""
    l, m, k, e = pal
    g = ic.lin([(0, l, 1), (0.46, m, 1), (0.54, k, 1), (1, m, 1)])
    c = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    ic.add(f'<path d="{d}" {c} stroke="{e}" stroke-width="{w + rim}"/><path d="{d}" {c} stroke="{g}" stroke-width="{w}"/>')
    return ic


def ball(pal, mark, shade=True):
    """A glass ball with a white mark, like the back and forward buttons."""
    ic = Icon()
    l, m, k, e = pal
    if shade:
        shadow(ic, 32, 60, 24, 3.4, 0.45)
    ic.add(f'<circle cx="32" cy="31" r="28" fill="{e}"/>')
    g = ic.rad([(0, l, 1), (0.42, m, 1), (0.85, k, 1), (1, e, 1)], 0.5, 0.96, 0.92)
    ic.add(f'<circle cx="32" cy="31" r="26" fill="{g}"/>')
    ic.add(f'<g transform="translate(0 1.6)" opacity="0.45">{mark.replace("#FFFFFF", e)}</g>{mark}')
    h = ic.lin([(0, "#FFFFFF", 0.92), (1, "#FFFFFF", 0.12)])
    ic.add(f'<path d="M8.5 28 A23.6 23.6 0 0 1 55.5 28 C46 32.5 18 32.5 8.5 28 Z" fill="{h}"/>')
    ic.add('<circle cx="32" cy="31" r="25.4" fill="none" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="1.2"/>')
    return ic


def mk(d, w=0):
    if w:
        return f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    return f'<path d="{d}" fill="#FFFFFF" stroke="#FFFFFF" stroke-width="1.5" stroke-linejoin="round"/>'


ARROW = "M15 31 L33 15 V25 H49 V37 H33 V47 Z"


def rot(mark, a):
    return f'<g transform="rotate({a} 32 31)">{mark}</g>'


def sheet_of_paper(ic, x=12, y=4, w=36, h=52, lines=True):
    g = ic.lin([(0, "#FFFFFF", 1), (1, "#DDEBF3", 1)])
    f = 11
    ic.add(f'<path d="M{x} {y} H{x + w - f} L{x + w} {y + f} V{y + h} H{x} Z" fill="{g}" stroke="#4C6B80" stroke-width="2" stroke-linejoin="round"/>')
    ic.add(f'<path d="M{x + w - f} {y} V{y + f} H{x + w} Z" fill="#BFD6E3" stroke="#4C6B80" stroke-width="1.6" stroke-linejoin="round"/>')
    if lines:
        n = int((h - 22) // 7)
        for i in range(n):
            ic.add(f'<rect x="{x + 6}" y="{y + 17 + i * 7}" width="{w - 12 - (8 if i == n - 1 else 0)}" height="2.6" fill="#7FB4D6"/>')
    return ic


def pencil(ic, tr="translate(6 2)"):
    a = ic.lin([(0, "#FFF1A8", 1), (0.5, "#FFC83C", 1), (0.55, "#EE9A0B", 1), (1, "#C97803", 1)], 0, 0, 1, 0)
    ic.add(f'<g transform="{tr} rotate(42 32 32)"><path d="M26 6 H38 V44 L32 58 L26 44 Z" fill="{a}" stroke="#7A4802" stroke-width="2.4" stroke-linejoin="round"/>'
           '<path d="M26 44 H38 L32 58 Z" fill="#FFE3C2" stroke="#7A4802" stroke-width="2" stroke-linejoin="round"/><path d="M30 53 H34 L32 58 Z" fill="#23303A"/>'
           '<path d="M26 6 H38 V13 H26 Z" fill="#FF8F86" stroke="#7A4802" stroke-width="2"/></g>')
    return ic


def lens(mark="", pal=BLUE):
    ic = Icon()
    line(ic, "M42 42 L55 55", AMBER, 9)
    ic.add('<circle cx="27" cy="27" r="21" fill="#3F5A6E"/>')
    r = ic.lin([(0, "#FFFFFF", 1), (1, "#9FB4C3", 1)])
    ic.add(f'<circle cx="27" cy="27" r="19" fill="{r}"/>')
    g = ic.rad([(0, "#F2FDFF", 1), (0.6, "#B4E8FC", 1), (1, "#5CB8E8", 1)], 0.5, 0.85, 0.8)
    ic.add(f'<circle cx="27" cy="27" r="15" fill="{g}" stroke="#3F7FA8" stroke-width="1.4"/>{mark}')
    h = ic.lin([(0, "#FFFFFF", 0.95), (1, "#FFFFFF", 0.1)])
    ic.add(f'<ellipse cx="27" cy="19.5" rx="11" ry="6.2" fill="{h}"/>')
    return ic


def folder_small(extra=None):
    ic = Icon()
    body(ic, "M5 14 H24 L29 20 H57 V52 H5 Z", ("#FFF6CF", "#FFD96B", "#F2A71C", "#8A5203"))
    body(ic, "M9 28 H62 L55 54 H4 Z", ("#FFFBE6", "#FFE58F", "#FBC146", "#8A5203"))
    return ic


def disk():
    ic = Icon()
    body(ic, "M7 7 H51 L57 13 V57 H7 Z", BLUE)
    p = ic.lin([(0, "#FFFFFF", 1), (1, "#D5E6F0", 1)])
    ic.add(f'<rect x="15" y="31" width="34" height="25" fill="{p}" stroke="#073F75" stroke-width="1.6"/>'
           '<path d="M20 38 H44 M20 44 H44 M20 50 H36" stroke="#7FB4D6" stroke-width="2.6"/>'
           f'<rect x="19" y="8" width="26" height="15" fill="{p}" stroke="#073F75" stroke-width="1.6"/><rect x="34" y="10.5" width="6" height="10" fill="#0C5C9C"/>')
    return ic


def gearpath(cx, cy, r, n=8, depth=0.24):
    pts = []
    for k in range(n):
        a0 = k * 2 * math.pi / n
        for da, rr in ((-0.30, r * (1 - depth)), (-0.19, r), (0.19, r), (0.30, r * (1 - depth))):
            a = a0 + da * 8 / n
            pts.append(f"{cx + rr * math.cos(a):.1f} {cy + rr * math.sin(a):.1f}")
    return "M" + " L".join(pts) + " Z"


def gear(cx=32, cy=31, r=28, pal=STEEL, ic=None):
    ic = ic or Icon()
    body(ic, gearpath(cx, cy, r), pal)
    g = ic.lin([(0, "#0C7FD0", 1), (1, "#7FE0FF", 1)])
    ic.add(f'<circle cx="{cx}" cy="{cy}" r="{r * 0.36:.1f}" fill="{g}" stroke="#3F5A6E" stroke-width="2"/>')
    return ic


def star(pal=AMBER):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = 29 if k % 2 == 0 else 12.5
        pts.append(f"{32 + r * math.cos(a):.1f} {33 + r * math.sin(a):.1f}")
    return body(Icon(), "M" + " L".join(pts) + " Z", pal)


def tiles(layout):
    """View-mode icons: small blue glass tiles."""
    ic = Icon()
    for x, y, w, h, pal in layout:
        body(ic, f"M{x} {y} h{w} v{h} h{-w} Z", pal, 2.4)
    return ic


def panel_icon(side):
    ic = Icon()
    g = ic.lin([(0, "#FFFFFF", 1), (1, "#DDEBF3", 1)])
    ic.add(f'<rect x="5" y="8" width="54" height="46" rx="4" fill="{g}" stroke="#3F5A6E" stroke-width="2.4"/>')
    t = ic.lin([(0, "#E6FAFF", 1), (0.5, "#5CCBF7", 1), (0.52, "#0C7FD0", 1), (1, "#5CCBF7", 1)])
    ic.add(f'<rect x="6.5" y="9.5" width="51" height="9" fill="{t}"/>')
    box = {"left": (8, 21, 15, 30), "right": (41, 21, 15, 30), "bottom": (8, 38, 48, 13), "split": (31, 20, 2.4, 32)}.get(side)
    if box:
        ic.add('<rect x="{}" y="{}" width="{}" height="{}" fill="#8FD8F8" stroke="#0C7FD0" stroke-width="1.4"/>'.format(*box))
    return ic


def speaker(waves, mute=False):
    ic = Icon()
    body(ic, "M5 23 H17 L33 9 V53 L17 39 H5 Z", STEEL)
    for i in range(waves):
        r = 9 + i * 8
        line(ic, f"M{38 + i * 1.5} {31 - r * 0.8} A{r} {r} 0 0 1 {38 + i * 1.5} {31 + r * 0.8}", BLUE, 4, 2.4)
    if mute:
        line(ic, "M42 23 L57 39 M57 23 L42 39", RED, 6)
    return ic


def padlock():
    ic = Icon()
    line(ic, "M19 30 V20 a13 13 0 0 1 26 0 V30", STEEL, 6)
    body(ic, "M10 29 H54 V57 H10 Z", AMBER)
    ic.add('<circle cx="32" cy="40" r="4.4" fill="#5A3400"/><path d="M30 41 H34 L35.4 51 H28.6 Z" fill="#5A3400"/>')
    return ic


def person(pal=BLUE):
    ic = Icon()
    body(ic, "M8 58 C8 42 18 37 32 37 C46 37 56 42 56 58 Z", pal)
    body(ic, "M32 6 a14 15 0 1 0 0.01 0 Z", ("#FFF6EA", "#FFDDB8", "#F0B480", "#8A5A2E"))
    return ic


def with_badge(ic, badge):
    """Overlay a second icon, 55 percent size, at the lower right."""
    n = ic.n
    b = badge.svg()
    inner = b[b.index("<defs>"):b.rindex("</svg>")]
    inner = inner.replace('id="g', 'id="b').replace("url(#g", "url(#b")
    ic.add(f'<g transform="translate(29 29) scale(0.55)">{inner}</g>')
    return ic


def triangle():
    ic = body(Icon(), "M32 5 L61 56 H3 Z", AMBER)
    ic.add('<path d="M28.6 22 H35.4 L34 41 H30 Z" fill="#3A2400"/><circle cx="32" cy="48" r="3.4" fill="#3A2400"/>')
    return ic


def printer():
    ic = Icon()
    p = ic.lin([(0, "#FFFFFF", 1), (1, "#D5E6F0", 1)])
    ic.add(f'<path d="M17 5 H47 V26 H17 Z" fill="{p}" stroke="#4C6B80" stroke-width="2"/>')
    body(ic, "M6 24 H58 V47 H6 Z", STEEL)
    ic.add(f'<path d="M14 39 H50 L53 59 H11 Z" fill="{p}" stroke="#4C6B80" stroke-width="2" stroke-linejoin="round"/>'
           '<path d="M19 46 H45 M18 52 H46" stroke="#7FB4D6" stroke-width="2.6"/><circle cx="51" cy="30.5" r="2.4" fill="#58C010"/>')
    return ic


def scissors():
    ic = Icon()
    line(ic, "M20 6 L40 41 M44 6 L24 41", STEEL, 5.5)
    for cx in (17, 47):
        ic.add(f'<circle cx="{cx}" cy="48" r="8.5" fill="none" stroke="{RED[3]}" stroke-width="7.6"/>'
               f'<circle cx="{cx}" cy="48" r="8.5" fill="none" stroke="{RED[1]}" stroke-width="4.8"/>')
    return ic


def clipboard():
    ic = Icon()
    body(ic, "M8 9 H48 V59 H8 Z", ("#F6DDB8", "#D79C58", "#A9692A", "#5B3410"))
    sheet_of_paper(ic, 14, 16, 28, 38, False)
    ic.add('<path d="M19 32 H37 M19 38 H37 M19 44 H31" stroke="#7FB4D6" stroke-width="2.6"/>')
    body(ic, "M19 5 H37 V14 H19 Z", STEEL, 2.4)
    return ic


def copies():
    ic = Icon()
    sheet_of_paper(ic, 5, 3, 32, 42)
    sheet_of_paper(ic, 25, 17, 33, 43)
    return ic


def monitor(mark=""):
    ic = Icon()
    body(ic, "M25 46 H39 L42 58 H22 Z", STEEL, 2)
    body(ic, "M4 7 H60 V47 H4 Z", ("#6C8598", "#33495A", "#13212C", "#0A141C"))
    g = ic.lin([(0, "#D8F5FF", 1), (0.5, "#4FC0F2", 1), (0.52, "#0C7FD0", 1), (1, "#6FE0D8", 1)])
    ic.add(f'<rect x="8.5" y="11.5" width="47" height="31" fill="{g}"/>{mark}')
    return ic


def envelope():
    ic = Icon()
    g = ic.lin([(0, "#FFFFFF", 1), (1, "#CFE3EE", 1)])
    ic.add(f'<rect x="4" y="13" width="56" height="39" rx="2" fill="{g}" stroke="#3F5A6E" stroke-width="2.4"/>'
           '<path d="M5 51 L25 32 M59 51 L39 32" stroke="#7F9DB3" stroke-width="1.8"/>')
    body(ic, "M5 14 H59 L32 37 Z", ("#FFFFFF", "#EAF4F9", "#CFE3EE", "#3F5A6E"), 2)
    return ic


def broom_x():
    return line(Icon(), "M13 12 L51 50 M51 12 L13 50", RED, 11)


def actions():
    left, right = mk(ARROW), rot(mk(ARROW), 180)
    up, down = rot(mk(ARROW), 90), rot(mk(ARROW), 270)
    check = lambda: line(Icon(), "M10 34 L25 50 L54 13", GREEN, 11)
    plus = lambda: body(Icon(), "M24 6 H40 V24 H58 V40 H40 V58 H24 V40 H6 V24 H24 Z", GREEN)
    minus = lambda: body(Icon(), "M6 24 H58 V40 H6 Z", BLUE)
    cross = mk("M22 21 L42 41 M42 21 L22 41", 7.5)
    power = mk("M32 13 V30 M21.5 19 A17 17 0 1 0 42.5 19", 6)
    house = lambda: body(body(Icon(), "M13 30 L32 13 L51 30 V56 H38 V40 H26 V56 H13 Z", ("#FFFFFF", "#F0F6FA", "#CFE0EA", "#3F5A6E")),
                         "M32 4 L61 31 L55 37 L32 16 L9 37 L3 31 Z", RED)
    undo = lambda: body(Icon(), "M4 26 L24 7 V18 C46 17 58 29 58 46 C58 52 56 56 53 59 C52 44 43 36 24 36 V46 Z", BLUE)

    def flip(ic):
        ic.body = [f'<g transform="translate(64 0) scale(-1 1)">{"".join(ic.body)}</g>']
        return ic

    def refresh(pal=GREEN):
        ic = Icon()
        a = "M8 29 C9 14 21 6 33 6 C42 6 48 10 52 14 L58 8 V29 H37 L44 22 C41 19 37 17 33 17 C26 17 20 22 19 29 Z"
        body(ic, a, pal, 2.6)
        return body(ic, a, pal, 2.6, "rotate(180 32 32)")

    def hourglass_moon():
        return mk("M38 12 A20 20 0 1 0 49 42 A17 17 0 0 1 38 12 Z")

    def flag(ic_fn, badge_fn):
        return with_badge(ic_fn(), badge_fn())

    info = '<circle cx="32" cy="17.5" r="4" fill="#FFFFFF"/>' + mk("M32 28 V45", 7)
    quest = mk("M23 24 C23 12 41 12 41 24 C41 31 32 30 32 37", 6) + '<circle cx="32" cy="46.5" r="3.8" fill="#FFFFFF"/>'
    paper = lambda: sheet_of_paper(Icon())
    A, S = {}, {}

    def put(d, names, ic):
        for n in names.split():
            d[n] = ic.svg()

    put(A, "go-previous go-previous-view draw-arrow-back", ball(BLUE, left))
    put(A, "go-next go-next-view draw-arrow-forward", ball(BLUE, right))
    put(A, "go-up go-parent-folder", ball(BLUE, up))
    put(A, "go-down", ball(BLUE, down))
    put(A, "go-top go-first go-first-view", ball(BLUE, mk("M22 15 V47", 5) + f'<g transform="translate(8 5) scale(0.84)">{left}</g>'))
    put(A, "go-bottom go-last go-last-view", ball(BLUE, mk("M42 15 V47", 5) + f'<g transform="translate(2 5) scale(0.84)">{right}</g>'))
    put(A, "go-home", house())
    put(A, "view-refresh view-refresh-symbolic system-software-update", refresh())
    put(A, "process-stop media-playback-stop-all", ball(RED, cross))
    put(A, "dialog-cancel dialog-close edit-delete-remove edit-clear-all", broom_x())
    put(A, "dialog-ok dialog-ok-apply checkmark", check())
    put(A, "list-add", plus())
    put(A, "list-remove", minus())
    put(A, "document-new", with_badge(paper(), plus()))
    put(A, "document-open document-open-folder", folder_small())
    put(A, "document-open-recent", with_badge(folder_small(), ball(STEEL, mk("M32 16 V32 L43 38", 5).replace("#FFFFFF", "#23303A"), False)))
    put(A, "folder-new", with_badge(folder_small(), plus()))
    put(A, "document-save", disk())
    put(A, "document-save-as document-save-all", pencil(disk(), "translate(17 12) scale(0.78)"))
    put(A, "document-print document-print-direct", printer())
    put(A, "document-print-preview view-preview document-preview", with_badge(paper(), lens()))
    put(A, "document-edit edit-rename document-properties-edit", pencil(paper(), "translate(17 10) scale(0.8)"))
    put(A, "document-properties", with_badge(paper(), gear()))
    put(A, "document-close tab-close", with_badge(paper(), broom_x()))
    put(A, "document-export document-send", with_badge(paper(), ball(GREEN, right, False)))
    put(A, "document-import", with_badge(paper(), ball(GREEN, left, False)))
    put(A, "edit-undo", undo())
    put(A, "edit-redo", flip(undo()))
    put(A, "edit-cut", scissors())
    put(A, "edit-copy", copies())
    put(A, "edit-paste klipper klipper-symbolic clipboard", clipboard())
    put(A, "edit-find search system-search", lens())
    put(A, "edit-find-replace", pencil(lens(), "translate(22 18) scale(0.68)"))
    put(A, "edit-clear edit-clear-history edit-clear-locationbar-rtl edit-clear-locationbar-ltr", ball(STEEL, cross.replace("#FFFFFF", "#3F5A6E")))
    put(A, "zoom-in", lens(mk("M27 19 V35 M19 27 H35", 4.6).replace("#FFFFFF", "#0B4C86")))
    put(A, "zoom-out", lens(mk("M19 27 H35", 4.6).replace("#FFFFFF", "#0B4C86")))
    put(A, "zoom-original zoom-fit-best zoom-fit-page zoom-fit-width zoom", lens(mk("M20 27 L24 23 M34 27 L30 31 M20 27 H34", 3.6).replace("#FFFFFF", "#0B4C86")))
    put(A, "bookmark-new bookmarks bookmark favorite starred-symbolic", star())
    put(A, "bookmark-add", with_badge(star(), plus()))
    put(A, "rating", star())
    put(A, "rating-unrated", star(STEEL))
    put(A, "configure settings-configure", gear())
    put(A, "configure-toolbars configure-shortcuts", with_badge(tiles([(5, 12, 54, 16, BLUE), (5, 36, 54, 16, STEEL)]), gear()))
    put(A, "tab-new", with_badge(panel_icon(""), plus()))
    put(A, "window-new", with_badge(panel_icon(""), plus()))
    put(A, "view-split-left-right view-right-new", panel_icon("split"))
    put(A, "view-left-close view-sidetree", panel_icon("left"))
    put(A, "view-right-close", panel_icon("right"))
    put(A, "view-list-icons view-grid", tiles([(x, y, 21, 19, BLUE) for x in (7, 36) for y in (8, 36)]))
    put(A, "view-list-details view-list-text", tiles([(6, y, 11, 10, BLUE) for y in (8, 26, 44)] + [(23, y + 2, 35, 6, STEEL) for y in (8, 26, 44)]))
    put(A, "view-list-tree", tiles([(6, 8, 13, 11, AMBER), (22, 26, 13, 11, BLUE), (22, 44, 13, 11, BLUE), (24, 11, 34, 5, STEEL), (40, 29, 18, 5, STEEL), (40, 47, 18, 5, STEEL)]))
    put(A, "view-sort-ascending view-sort view-sort-descending", with_badge(tiles([(6, 8, 46, 9, BLUE), (6, 24, 34, 9, BLUE), (6, 40, 22, 9, BLUE)]), ball(GREEN, down, False)))
    put(A, "view-filter", body(Icon(), "M5 8 H59 L39 33 V57 L25 49 V33 Z", AMBER))
    put(A, "view-fullscreen", monitor(mk("M16 27 V18 H25 M39 18 H48 V27 M48 28 V36 H39 M25 36 H16 V28", 3.4)))
    put(A, "view-restore", monitor(mk("M25 17 V25 H16 M48 25 H39 V17", 3.4)))
    put(A, "view-hidden", with_badge(ball(STEEL, mk("M12 31 C20 18 44 18 52 31 C44 44 20 44 12 31 Z", 4).replace("#FFFFFF", "#33495A")), broom_x()))
    put(A, "view-visible", ball(STEEL, (mk("M12 31 C20 18 44 18 52 31 C44 44 20 44 12 31 Z", 4) + '<circle cx="32" cy="31" r="6.5" fill="#FFFFFF"/>').replace("#FFFFFF", "#0B4C86")))
    put(A, "application-menu open-menu-symbolic", tiles([(8, y, 48, 9, STEEL) for y in (10, 27, 44)]))
    put(A, "media-playback-start", ball(GREEN, mk("M24 16 L48 31 L24 46 Z")))
    put(A, "media-playback-pause", ball(BLUE, mk("M22 17 H28 V45 H22 Z M36 17 H42 V45 H36 Z")))
    put(A, "media-playback-stop", ball(BLUE, mk("M21 20 H43 V42 H21 Z")))
    put(A, "media-record", ball(RED, '<circle cx="32" cy="31" r="10" fill="#FFFFFF"/>'))
    put(A, "media-skip-forward", ball(BLUE, mk("M17 19 L30 31 L17 43 Z M31 19 L44 31 L31 43 Z M45 19 H49 V43 H45 Z")))
    put(A, "media-skip-backward", ball(BLUE, rot(mk("M17 19 L30 31 L17 43 Z M31 19 L44 31 L31 43 Z M45 19 H49 V43 H45 Z"), 180)))
    put(A, "media-seek-forward", ball(BLUE, mk("M18 18 L33 31 L18 44 Z M34 18 L49 31 L34 44 Z")))
    put(A, "media-seek-backward", ball(BLUE, rot(mk("M18 18 L33 31 L18 44 Z M34 18 L49 31 L34 44 Z"), 180)))
    put(A, "media-eject", ball(BLUE, mk("M32 15 L47 32 H17 Z M17 38 H47 V44 H17 Z")))
    for n, ic in (("high", speaker(2)), ("medium", speaker(2)), ("low", speaker(1)), ("off", speaker(0)), ("muted", speaker(0, True))):
        put(S, f"audio-volume-{n} audio-volume-{n}-symbolic", ic)
    put(S, "audio-ready audio-ready-symbolic", speaker(2))
    put(A, "player-volume", speaker(2))
    put(A, "player-volume-muted", speaker(0, True))
    put(A, "system-shutdown", ball(RED, power))
    put(A, "system-reboot", ball(GREEN, mk("M45 24 A15 15 0 1 0 47 34", 5.6) + mk("M49 13 V27 H35 Z")))
    put(A, "system-suspend system-hibernate system-suspend-hibernate", ball(BLUE, hourglass_moon()))
    put(A, "system-log-out", ball(AMBER, mk("M30 16 H18 V46 H30", 5) + mk("M27 26 H39 V18 L52 31 L39 44 V36 H27 Z")))
    put(A, "system-lock-screen object-locked lock", padlock())
    put(A, "system-switch-user", with_badge(person(), person(GREEN)))
    put(A, "system-users user-identity im-user", person())
    put(A, "help-about documentinfo", ball(BLUE, info))
    put(A, "help-contents help-contextual help-whatsthis", ball(BLUE, quest))
    put(A, "help-donate", body(Icon(), "M32 57 C10 40 4 31 4 21 C4 11 12 6 19 6 C25 6 30 9 32 14 C34 9 39 6 45 6 C52 6 60 11 60 21 C60 31 54 40 32 57 Z", RED))
    put(A, "tools-report-bug", triangle())
    put(A, "mail-message mail-send mail-message-new", envelope())
    put(A, "edit-delete trash-empty", broom_x())
    put(A, "list-add-user", with_badge(person(), plus()))
    put(A, "run-build system-run", gear(pal=BLUE))
    put(A, "download install", ball(GREEN, down))
    put(A, "update-none", check())
    put(S, "dialog-information", ball(BLUE, info))
    put(S, "dialog-question", ball(BLUE, quest))
    put(S, "dialog-warning", triangle())
    put(S, "dialog-error", ball(RED, cross))
    put(S, "dialog-positive", ball(GREEN, mk("M20 32 L29 41 L45 21", 7)))
    put(S, "dialog-password", padlock())
    put(S, "security-high", with_badge(padlock(), check()))
    return A, S


# ---------------------------------------------------------- object icons --
# master name -> context -> icon names
OBJECTS = {
    "orb": {"places": "start-here start-here-kde start-here-kde-plasma distributor-logo reviveaero", "apps": "reviveaero reviveaero-welcome start-here-kde plasma"},
    "folder": {"places": "folder inode-directory", "mimetypes": "inode-directory", "apps": "system-file-manager org.kde.dolphin"},
    "folder-open": {"places": "folder-open"},
    "folder-home": {"places": "user-home"},
    "folder-desktop": {"places": "folder-desktop"},
    "folder-documents": {"places": "folder-documents folder-text"},
    "folder-download": {"places": "folder-download folder-downloads"},
    "folder-music": {"places": "folder-music folder-sound"},
    "folder-pictures": {"places": "folder-pictures folder-images folder-image"},
    "folder-videos": {"places": "folder-videos folder-video"},
    "folder-templates": {"places": "folder-templates"},
    "folder-publicshare": {"places": "folder-publicshare"},
    "folder-network": {"places": "folder-network folder-remote folder-remote-symbolic network-workgroup"},
    "folder-cloud": {"places": "folder-cloud"},
    "folder-favorites": {"places": "folder-favorites folder-bookmark"},
    "folder-games": {"places": "folder-games", "apps": "applications-games input-gaming"},
    "folder-development": {"places": "folder-development folder-script", "apps": "applications-development"},
    "folder-search": {"places": "folder-search folder-saved-search", "apps": "kfind baloo"},
    "trash": {"places": "user-trash user-trash-symbolic trash-empty"},
    "trash-full": {"places": "user-trash-full"},
    "computer": {"devices": "computer computer-laptop", "places": "computer user-desktop desktop"},
    "monitor": {"devices": "video-display", "apps": "preferences-desktop-display preferences-desktop-display-randr utilities-system-monitor "
                "org.kde.plasma-systemmonitor hwinfo org.kde.kinfocenter preferences-system-performance"},
    "globe": {"apps": "internet-web-browser web-browser applications-internet preferences-system-network preferences-desktop-locale "
              "preferences-desktop-region applications-network", "places": "network-server"},
    "settings": {"apps": "preferences-system systemsettings org.kde.systemsettings preferences-other preferences-desktop applications-system "
                 "applications-other kmenuedit preferences-system-startup preferences-desktop-plasma", "categories": "preferences-system applications-system"},
    "editor": {"apps": "accessories-text-editor org.kde.kate kate org.kde.kwrite kwrite applications-office"},
    "terminal": {"apps": "utilities-terminal org.kde.konsole konsole"},
    "camera": {"apps": "applets-screenshooter spectacle org.kde.spectacle kde-spectacle", "devices": "camera-photo camera-web"},
    "photos": {"apps": "image-viewer gwenview org.kde.gwenview preferences-desktop-wallpaper applications-graphics preferences-desktop-theme "
               "preferences-desktop-theme-global preferences-desktop-color"},
    "archive": {"apps": "utilities-file-archiver ark org.kde.ark", "mimetypes": "package-x-generic application-x-archive application-zip "
                "application-x-compressed-tar application-x-tar application-x-xz-compressed-tar application-x-zstd-compressed-tar application-x-7z-compressed "
                "application-x-rar application-vnd.rar application-vnd.debian.binary-package application-x-deb application-x-rpm"},
    "optical": {"devices": "media-optical drive-optical media-optical-data media-optical-audio media-optical-video",
                "mimetypes": "application-x-cd-image application-vnd.efi.iso application-x-iso9660-image"},
    "installer": {"apps": "calamares system-installer install-reviveaero system-os-installer"},
    "help": {"apps": "help-browser help-contents org.kde.khelpcenter khelpcenter"},
    "store": {"apps": "system-software-install plasmadiscover org.kde.discover muondiscover synaptic system-software-update"},
    "hdd": {"devices": "drive-harddisk drive-harddisk-root drive-harddisk-solidstate drive-harddisk-ieee1394 drive-harddisk-usb drive-multidisk",
            "apps": "partitionmanager gparted disk-quota filelight"},
    "usb": {"devices": "drive-removable-media drive-removable-media-usb drive-removable-media-usb-pendrive media-flash media-flash-memory-stick media-flash-sd-mmc"},
    "calc": {"apps": "accessories-calculator kcalc org.kde.kcalc"},
    "key": {"apps": "kwalletmanager kwalletmanager2 org.kde.kwalletmanager wallet-closed wallet-open preferences-security preferences-system-login "
            "preferences-desktop-user-password seahorse kgpg system-users-security"},
    "music": {"apps": "multimedia-audio-player elisa org.kde.elisa juk preferences-desktop-sound applications-multimedia preferences-sound"},
    "play": {"apps": "multimedia-video-player dragonplayer org.kde.dragonplayer mpv vlc multimedia-player haruna"},
    "page-text": {"mimetypes": "text-plain text-x-generic text-markdown text-x-log application-x-desktop text-x-readme"},
    "page-html": {"mimetypes": "text-html application-xhtml+xml text-css application-x-mswinurl"},
    "page-script": {"mimetypes": "text-x-script application-x-shellscript text-x-python text-x-python3 text-x-csrc text-x-c++src text-x-chdr application-javascript "
                    "text-javascript application-json application-xml text-xml application-x-perl application-x-yaml"},
    "page-exe": {"mimetypes": "application-x-executable application-x-sharedlib application-x-object application-x-pie-executable application-x-ms-dos-executable"},
    "page-pdf": {"mimetypes": "application-pdf application-postscript application-epub+zip"},
    "page-image": {"mimetypes": "image-x-generic image-png image-jpeg image-gif image-svg+xml image-svg+xml-compressed image-webp image-bmp image-tiff"},
    "page-audio": {"mimetypes": "audio-x-generic audio-mpeg audio-ogg audio-x-wav audio-flac audio-x-vorbis+ogg"},
    "page-video": {"mimetypes": "video-x-generic video-mp4 video-x-matroska video-webm video-mpeg video-ogg"},
    "page-doc": {"mimetypes": "x-office-document application-msword application-vnd.openxmlformats-officedocument.wordprocessingml.document application-rtf"},
    "page-sheet": {"mimetypes": "x-office-spreadsheet application-vnd.ms-excel application-vnd.openxmlformats-officedocument.spreadsheetml.sheet text-csv"},
    "page-slides": {"mimetypes": "x-office-presentation application-vnd.ms-powerpoint application-vnd.openxmlformats-officedocument.presentationml.presentation"},
    "page-odt": {"mimetypes": "application-vnd.oasis.opendocument.text"},
    "page-ods": {"mimetypes": "application-vnd.oasis.opendocument.spreadsheet"},
    "page-odp": {"mimetypes": "application-vnd.oasis.opendocument.presentation"},
    "page-unknown": {"mimetypes": "unknown application-octet-stream none"},
    "page-viewer": {"apps": "okular org.kde.okular accessories-document-viewer graphics-viewer-document"},
}
SIZES = (256, 128, 96, 64, 48, 32, 24, 22, 16)


def resample(master, size):
    """Trim the render's margin as icons shrink, then sharpen small sizes."""
    w = master.width
    m = {256: 0.01, 128: 0.015, 96: 0.02, 64: 0.025, 48: 0.03}.get(size, 0.045)
    box = tuple(round(v) for v in (w * m, w * m, w * (1 - m), w * (1 - m)))
    pre = master.crop(box).convert("RGBa")
    im = pre.resize((size, size), Image.LANCZOS, reducing_gap=None).convert("RGBA")
    if size <= 48:
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(0.6, 70 if size > 24 else 110, 0))
        if size <= 24:    # firm up soft shadows so the silhouette reads
            a = a.point(lambda v: min(255, int(v * 1.12)))
        im = Image.merge("RGBA", (*rgb.split(), a))
    return im


def build(masters, out):
    if out.exists():
        shutil.rmtree(out)
    sections, count, missing = [], 0, []
    ctxs = sorted({c for m in OBJECTS.values() for c in m})
    for size in SIZES:
        for c in ctxs:
            (out / f"{size}x{size}" / c).mkdir(parents=True)
            sections.append((f"{size}x{size}/{c}", c, size, "Fixed" if size < 256 else "Scalable"))
    for name, places in OBJECTS.items():
        f = masters / f"{name}.png"
        if not f.exists():
            missing.append(name)
            continue
        im = Image.open(f).convert("RGBA")
        for size in SIZES:
            buf = io.BytesIO()
            resample(im, size).save(buf, "PNG")
            for c, names in places.items():
                for n in names.split():
                    (out / f"{size}x{size}" / c / f"{n}.png").write_bytes(buf.getvalue())
                    count += 1
    if missing:
        sys.exit("missing masters: " + " ".join(missing))
    A, S = actions()
    for ctx, items in (("actions", A), ("status", S)):
        d = out / "scalable" / ctx
        d.mkdir(parents=True)
        for n, svg in items.items():
            (d / f"{n}.svg").write_text(svg)
            count += 1
        sections.append((f"scalable/{ctx}", ctx, 64, "Scalable"))
    cname = {"apps": "Applications", "mimetypes": "MimeTypes"}
    text = "".join(f"\n[{d}]\nContext={cname.get(c, c.capitalize())}\nSize={s}\n" +
                   (f"MinSize={16 if s == 64 else 129}\nMaxSize=512\n" if t == "Scalable" else "") + f"Type={t}\n" for d, c, s, t in sections)
    (out / "index.theme").write_text(f"""[Icon Theme]
Name=ReviveAero
Comment=Glossy 3D icons with reflections and soft shadows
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
FollowsColorScheme=true
Directories={",".join(s[0] for s in sections)}
{text}""")
    print(f"icons: {count} files -> {out}")


def contact(path):
    A, S = actions()
    seen, uniq = set(), []
    for n, s in {**A, **S}.items():
        if s not in seen:
            seen.add(s); uniq.append((n, s))
    cols = 13
    rows = -(-len(uniq) // cols)
    im = Image.new("RGB", (cols * 92, rows * 116), (232, 243, 250))
    for i, (n, s) in enumerate(uniq):
        x, y = i % cols * 92, i // cols * 116
        for sz, dx, dy in ((64, 14, 4), (32, 14, 74), (22, 54, 79)):
            r = subprocess.run(["rsvg-convert", "-w", str(sz)], input=s.encode(), capture_output=True, check=True).stdout
            r = Image.open(io.BytesIO(r)).convert("RGBA")
            im.paste(r, (x + dx, y + dy), r)
    im.save(path)
    print(len(uniq), "drawings")


if __name__ == "__main__":
    if sys.argv[1] == "--sheet":
        contact(sys.argv[2])
    else:
        build(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]) / "ReviveAero")
