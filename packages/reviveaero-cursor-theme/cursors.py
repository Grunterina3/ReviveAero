#!/usr/bin/env python3
"""ReviveAero glass cursor theme: sources and build.

  cursors.py gen   SRCDIR          write SVG sources + manifest.json
  cursors.py build SRCDIR OUTDIR   render PNGs (rsvg-convert) and assemble
                                       an XCursor theme (xcursorgen) in OUTDIR

Cursors are rasterised at build time, so the SVGs may use blur filters for
the soft shadow. Each cursor is drawn on a 32-unit grid; hotspots are given
in that grid and scaled per size.
"""
import json, math, os, pathlib, shutil, subprocess, sys, tempfile

SIZES = (24, 32, 48, 64)
SPIN_FRAMES, SPIN_MS = 18, 45

OUTLINE_DARK = "#06305E"


def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
            f'<defs><filter id="sh" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="0.9"/></filter>'
            f'<linearGradient id="glass" x1="0" y1="0" x2="0.4" y2="1">'
            f'<stop offset="0" stop-color="#C9F6FF"/><stop offset="0.45" stop-color="#52D4FA"/>'
            f'<stop offset="0.55" stop-color="#1FA8E6"/><stop offset="1" stop-color="#0A70B4"/></linearGradient>'
            f'<linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.85"/>'
            f'<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFC2B8"/>'
            f'<stop offset="0.48" stop-color="#F0605A"/><stop offset="0.52" stop-color="#B8262B"/><stop offset="1" stop-color="#E5484D"/></linearGradient>'
            f'<linearGradient id="lime" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F3FFD6"/>'
            f'<stop offset="0.48" stop-color="#A6E22E"/><stop offset="0.52" stop-color="#6BB516"/><stop offset="1" stop-color="#A6E22E"/></linearGradient>'
            f'{defs}</defs>{body}</svg>\n')


def glass(d, fill="url(#glass)", w_out=2.8, w_in=1.5, gloss_d=None, shadow=True):
    """A glass shape: soft shadow, dark outline, white rim, aqua body, gloss."""
    s = ""
    if shadow:
        s += f'<path d="{d}" transform="translate(0.9 1.4)" fill="#021C33" fill-opacity="0.45" stroke="#021C33" stroke-opacity="0.45" stroke-width="{w_out}" stroke-linejoin="round" filter="url(#sh)"/>'
    s += f'<path d="{d}" fill="none" stroke="{OUTLINE_DARK}" stroke-width="{w_out}" stroke-linejoin="round" stroke-linecap="round"/>'
    s += f'<path d="{d}" fill="{fill}" stroke="#FFFFFF" stroke-width="{w_in}" stroke-linejoin="round" stroke-linecap="round"/>'
    if gloss_d:
        s += f'<path d="{gloss_d}" fill="url(#gloss)"/>'
    return s


ARROW = "M4 3 L4 24.5 L9.3 19.6 L13 28 L16.8 26.3 L13.1 18 L20.4 17.8 Z"
ARROW_GLOSS = "M5.4 6.2 L5.4 16.5 C8 14.5 11 13.5 14.5 13.2 Z"
HOT_ARROW = (4, 3)


def arrow():
    return glass(ARROW, gloss_d=ARROW_GLOSS)


def badge(kind, cx=24, cy=24, r=6.4):
    """Small round glass badge at the lower right (help, forbidden, copy...)."""
    fill = {"help": "url(#glass)", "forbidden": "url(#red)", "copy": "url(#lime)", "link": "url(#glass)",
            "menu": "url(#glass)"}[kind]
    s = glass(f"M{cx - r} {cy} a{r} {r} 0 1 0 {2 * r} 0 a{r} {r} 0 1 0 {-2 * r} 0 Z", fill=fill, w_out=2.2, w_in=1.2)
    s += f'<ellipse cx="{cx}" cy="{cy - r * 0.45}" rx="{r * 0.65}" ry="{r * 0.38}" fill="url(#gloss)"/>'
    ink = 'fill="none" stroke="#FFFFFF" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "help":
        s += f'<path d="M{cx - 2} {cy - 2} C{cx - 2} {cy - 4.6} {cx + 2.4} {cy - 4.6} {cx + 2.4} {cy - 2} C{cx + 2.4} {cy} {cx} {cy} {cx} {cy + 1.6}" {ink}/>'
        s += f'<circle cx="{cx}" cy="{cy + 3.6}" r="0.95" fill="#FFFFFF"/>'
    elif kind == "forbidden":
        s += f'<circle cx="{cx}" cy="{cy}" r="3.4" {ink}/><path d="M{cx - 2.4} {cy + 2.4} L{cx + 2.4} {cy - 2.4}" {ink}/>'
    elif kind == "copy":
        s += f'<path d="M{cx} {cy - 3.2} V{cy + 3.2} M{cx - 3.2} {cy} H{cx + 3.2}" {ink}/>'
    elif kind == "link":
        s += f'<path d="M{cx - 3} {cy + 2.6} C{cx - 3} {cy - 1.5} {cx - 1} {cy - 2.4} {cx + 2.8} {cy - 2.4} M{cx + 0.6} {cy - 4.4} L{cx + 2.8} {cy - 2.4} L{cx + 0.6} {cy - 0.4}" {ink}/>'
    elif kind == "menu":
        s += f'<path d="M{cx - 3} {cy - 2.2} H{cx + 3} M{cx - 3} {cy} H{cx + 3} M{cx - 3} {cy + 2.2} H{cx + 3}" {ink}/>'
    return s


def double_arrow(angle):
    """Two-headed arrow centred at 16,16 rotated by angle degrees."""
    d = "M3 16 L9 10 L9 13.6 L23 13.6 L23 10 L29 16 L23 22 L23 18.4 L9 18.4 L9 22 Z"
    return f'<g transform="rotate({angle} 16 16)">{glass(d, gloss_d="M10 14.4 H22 V16 H10 Z")}</g>'


def split(vertical):
    d = ("M14.2 3 H17.8 V29 H14.2 Z M3 16 L8.5 11 V14.4 H12.6 V17.6 H8.5 V21 Z M29 16 L23.5 11 V14.4 H19.4 V17.6 H23.5 V21 Z")
    return f'<g transform="rotate({90 if vertical else 0} 16 16)">{glass(d)}</g>'


def move4():
    d = ("M16 2 L21 7.5 H17.6 V14.4 H24.5 V11 L30 16 L24.5 21 V17.6 H17.6 V24.5 H21 L16 30 L11 24.5 H14.4 V17.6 "
         "H7.5 V21 L2 16 L7.5 11 V14.4 H14.4 V7.5 H11 Z")
    return glass(d, w_out=2.6, w_in=1.4)


def ibeam(vertical=False):
    d = "M11 4 C13.5 4 15 5 16 6.5 C17 5 18.5 4 21 4 M16 6.5 V25.5 M11 28 C13.5 28 15 27 16 25.5 C17 27 18.5 28 21 28 M12.5 16 H19.5"
    g = (f'<path d="{d}" fill="none" stroke="{OUTLINE_DARK}" stroke-width="3.6" stroke-linecap="round"/>'
         f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round"/>')
    return f'<g transform="rotate({90 if vertical else 0} 16 16)">{g}</g>'


def crosshair(cell=False):
    if cell:
        d = "M13 4 H19 V13 H28 V19 H19 V28 H13 V19 H4 V13 H13 Z"
        return glass(d, gloss_d="M14 5 H18 V12 H14 Z")
    d = "M16 3 V12 M16 20 V29 M3 16 H12 M20 16 H29"
    return (f'<circle cx="16" cy="16" r="6.5" fill="none" stroke="{OUTLINE_DARK}" stroke-width="3"/>'
            f'<circle cx="16" cy="16" r="6.5" fill="none" stroke="#52D4FA" stroke-width="1.4"/>'
            f'<path d="{d}" stroke="{OUTLINE_DARK}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/>'
            f'<circle cx="16" cy="16" r="1.3" fill="#FFFFFF" stroke="{OUTLINE_DARK}" stroke-width="0.8"/>')


HAND = ("M12.5 4.2 C12.5 2.6 15.5 2.6 15.5 4.2 L15.5 13 C15.5 11.4 18.5 11.4 18.5 13 L18.5 14 C18.5 12.4 21.5 12.4 21.5 14 "
        "L21.5 15.2 C21.5 13.6 24.5 13.6 24.5 15.2 L24.5 22 C24.5 26 22 29 18 29 L15.5 29 C12.5 29 11 27.5 9.5 25.5 "
        "L5.6 19.8 C4.6 18.3 6.6 16.6 8 17.8 L12.5 21.5 Z")
HAND_GLOSS = "M13.4 4.6 C13.4 3.8 14.6 3.8 14.6 4.6 L14.6 12 L13.4 12 Z"
FIST = ("M8 14 C8 11 10.5 10.5 12 11.6 C12.5 9.8 15.5 9.6 16 11.4 C16.6 9.8 19.6 9.8 20 11.6 C20.8 10.2 24 10.6 24 13 "
        "L24.5 22 C24.5 26 22 29 18 29 L15.5 29 C12.5 29 11 27.5 9.5 25.5 L7.2 21 C6.4 19.3 8 18 9 18.6 L8 14 Z")


def hand(kind="point"):
    if kind == "point":
        s = glass(HAND, gloss_d=HAND_GLOSS)
        s += '<path d="M15.5 13 V18 M18.5 14 V18.6 M21.5 15.2 V19" stroke="#0A70B4" stroke-opacity="0.6" stroke-width="0.9" stroke-linecap="round"/>'
        return s
    if kind == "open":
        d = ("M9 8 C9 6.4 12 6.4 12 8 L12 15 L12 5 C12 3.4 15 3.4 15 5 L15 14.5 L15 4.4 C15 2.8 18 2.8 18 4.4 L18 14.5 "
             "L18 6.2 C18 4.6 21 4.6 21 6.2 L21 16 L22.4 13.4 C23.4 11.8 26 12.6 25.2 14.6 L22.5 23 C21.5 26.8 19.4 29 16 29 "
             "L14.6 29 C11 29 9 26.5 9 22 Z")
        return glass(d, gloss_d="M12.8 5.4 C12.8 4.6 14.2 4.6 14.2 5.4 V13 H12.8 Z")
    s = glass(FIST, gloss_d="M9.5 13 C10 12 11.5 12 12 13 L12 15 L9.5 15 Z")
    s += '<path d="M12 11.6 V15.5 M16 11.4 V15.5 M20 11.6 V15.5" stroke="#0A70B4" stroke-opacity="0.6" stroke-width="0.9" stroke-linecap="round"/>'
    return s


def pencil():
    d = "M23.5 3.5 L28.5 8.5 L11 26 L4 28 L6 21 Z"
    s = glass(d, fill="url(#lime)")
    s += '<path d="M6 21 L11 26 M20.5 6.5 L25.5 11.5" stroke="#3F7410" stroke-width="0.9"/>'
    s += '<path d="M4 28 L5.2 23.8 L8.2 26.8 Z" fill="#2A4459"/>'
    return s


def magnifier(sign):
    s = glass("M13 3.5 a9.5 9.5 0 1 0 0.01 0 Z M19.8 19.8 L28 28", w_out=3.2, w_in=1.6)
    s += '<circle cx="13" cy="13" r="7.6" fill="url(#glass)" fill-opacity="0.55"/>'
    s += '<path d="M20.4 20.4 L27.6 27.6" stroke="#06305E" stroke-width="4.6" stroke-linecap="round"/>'
    s += '<path d="M20.4 20.4 L27.6 27.6" stroke="#A9BFCC" stroke-width="2.6" stroke-linecap="round"/>'
    s += '<ellipse cx="11.5" cy="9.5" rx="4.5" ry="2.6" fill="url(#gloss)"/>'
    ink = 'stroke="#FFFFFF" stroke-width="2" stroke-linecap="round"'
    s += f'<path d="M9.5 13 H16.5" {ink}/>'
    if sign == "+":
        s += f'<path d="M13 9.5 V16.5" {ink}/>'
    return s


def spinner(frame, cx=16, cy=16, r=11.5, small=False):
    """Glass orb with a rotating aqua comet of beads."""
    s = ""
    if not small:
        s += f'<circle cx="{cx + 0.8}" cy="{cy + 1.3}" r="{r + 1.2}" fill="#021C33" fill-opacity="0.35" filter="url(#sh)"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="{r + 1}" fill="#E8FCFF" fill-opacity="0.92" stroke="{OUTLINE_DARK}" stroke-width="1.3"/>'
    n = 12
    rot = frame / SPIN_FRAMES * 2 * math.pi
    for k in range(n):
        a = rot + k * 2 * math.pi / n
        t = k / (n - 1)
        x, y = cx + (r - 3.2) * math.cos(a), cy + (r - 3.2) * math.sin(a)
        rr = (1.1 + 1.5 * t) * (r / 11.5)
        s += (f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rr:.2f}" fill="#1FA8E6" fill-opacity="{0.12 + 0.88 * t:.2f}"/>')
    s += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.34:.2f}" fill="url(#lime)" stroke="#3F7410" stroke-width="0.6"/>'
    s += f'<ellipse cx="{cx}" cy="{cy - r * 0.5:.2f}" rx="{r * 0.68:.2f}" ry="{r * 0.36:.2f}" fill="url(#gloss)"/>'
    return s


# name: (svg body or list of frame bodies, hotspot)
def cursors():
    c = {
        "left_ptr": (svg(arrow()), HOT_ARROW),
        "pointer": (svg(hand("point")), (14, 3)),
        "text": (svg(ibeam()), (16, 16)),
        "vertical-text": (svg(ibeam(True)), (16, 16)),
        "crosshair": (svg(crosshair()), (16, 16)),
        "cell": (svg(crosshair(cell=True)), (16, 16)),
        "move": (svg(move4()), (16, 16)),
        "size_hor": (svg(double_arrow(0)), (16, 16)),
        "size_ver": (svg(double_arrow(90)), (16, 16)),
        "size_fdiag": (svg(double_arrow(45)), (16, 16)),
        "size_bdiag": (svg(double_arrow(-45)), (16, 16)),
        "col-resize": (svg(split(False)), (16, 16)),
        "row-resize": (svg(split(True)), (16, 16)),
        "not-allowed": (svg(arrow() + badge("forbidden")), HOT_ARROW),
        "help": (svg(arrow() + badge("help")), HOT_ARROW),
        "copy": (svg(arrow() + badge("copy")), HOT_ARROW),
        "alias": (svg(arrow() + badge("link")), HOT_ARROW),
        "context-menu": (svg(arrow() + badge("menu")), HOT_ARROW),
        "openhand": (svg(hand("open")), (16, 16)),
        "closedhand": (svg(hand("fist")), (16, 16)),
        "pencil": (svg(pencil()), (4, 28)),
        "zoom-in": (svg(magnifier("+")), (13, 13)),
        "zoom-out": (svg(magnifier("-")), (13, 13)),
        "wait": ([svg(spinner(f)) for f in range(SPIN_FRAMES)], (16, 16)),
        "progress": ([svg(arrow() + spinner(f, 23.5, 23.5, 6.6, small=True)) for f in range(SPIN_FRAMES)], HOT_ARROW),
    }
    return c


ALIASES = {
    "left_ptr": ["default", "arrow", "top_left_arrow", "left_arrow", "right_ptr", "draft_large", "draft_small"],
    "pointer": ["hand", "hand1", "hand2", "pointing_hand", "e29285e634086352946a0e7090d73106", "9d800788f1b08800ae810202380a0822"],
    "text": ["xterm", "ibeam"],
    "crosshair": ["cross", "tcross", "cross_reverse", "diamond_cross"],
    "cell": ["plus"],
    "move": ["fleur", "all-scroll", "size_all", "4498f0e0c1937ffe01fd06f973665830", "9081237383d90e509aa00f00170e968f", "grabbing-move"],
    "size_hor": ["ew-resize", "h_double_arrow", "sb_h_double_arrow", "e-resize", "w-resize", "left_side", "right_side",
                 "028006030e0e7ebffc7f7070c0600140", "14fef782d02440884392942c1120523"],
    "size_ver": ["ns-resize", "v_double_arrow", "sb_v_double_arrow", "n-resize", "s-resize", "top_side", "bottom_side",
                 "00008160000006810000408080010102", "2870a09082c103050810ffdffffe0204"],
    "size_fdiag": ["nwse-resize", "nw-resize", "se-resize", "top_left_corner", "bottom_right_corner", "c7088f0f3e6c8088236ef8e1e3e70000"],
    "size_bdiag": ["nesw-resize", "ne-resize", "sw-resize", "top_right_corner", "bottom_left_corner", "fcf1c3c7cd4491d801f1e1c78f100000"],
    "col-resize": ["split_h", "sb_h_double_arrow_split", "14fef782d02440884392942c11205230"],
    "row-resize": ["split_v", "2870a09082c103050810ffdffffe0205"],
    "not-allowed": ["forbidden", "crossed_circle", "no-drop", "dnd-no-drop", "circle", "03b6e0fcb3499374a867c041f52298f0"],
    "help": ["question_arrow", "whats_this", "left_ptr_help", "d9ce0ab605698f320427677b458ad60b", "5c6cd98b3f3ebcb1f9c7f1c204630408"],
    "copy": ["dnd-copy", "1081e37283d90000800003c07f3ef6bf", "6407b0e94181790501fd1e167b474872", "b66166c04f8c3109214a4fbd64a50fc8"],
    "alias": ["link", "dnd-link", "3085a0e285430894940527032f8b26df", "640fb0e74195791501fd1ed57b41487f", "a2a266d0498c3104214a47bd64ab0fc8"],
    "openhand": ["grab", "fd_double_arrow", "9141b49c8149039304290b508d208c40", "5aca4d189052212118709018842178c0"],
    "closedhand": ["grabbing", "dnd-move", "dnd-none", "208530c400c041818281048008011002", "fcf21c00b30f7e3f83fe0dfd12e71cff"],
    "pencil": ["draft", "draw"],
    "wait": ["watch", "clock"],
    "progress": ["left_ptr_watch", "half-busy", "00000000000000020006000e7e9ffc3f", "08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599"],
    "zoom-in": ["zoom_in"],
    "zoom-out": ["zoom_out"],
}


def gen(src):
    src = pathlib.Path(src)
    src.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, (body, hot) in cursors().items():
        if isinstance(body, list):
            files = []
            for i, b in enumerate(body):
                f = f"{name}-{i:02d}.svg"; (src / f).write_text(b); files.append(f)
            manifest[name] = {"frames": files, "hotspot": hot, "ms": SPIN_MS}
        else:
            f = f"{name}.svg"; (src / f).write_text(body)
            manifest[name] = {"frames": [f], "hotspot": hot}
    (src / "manifest.json").write_text(json.dumps({"sizes": SIZES, "cursors": manifest, "aliases": ALIASES}, indent=1))
    print(f"cursor sources: {len(manifest)} cursors -> {src}")


def build(src, out):
    src, out = pathlib.Path(src), pathlib.Path(out)
    m = json.loads((src / "manifest.json").read_text())
    cur = out / "cursors"
    if out.exists():
        shutil.rmtree(out)
    cur.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        for name, spec in m["cursors"].items():
            lines = []
            for size in m["sizes"]:
                hx = round(spec["hotspot"][0] * size / 32)
                hy = round(spec["hotspot"][1] * size / 32)
                for f in spec["frames"]:
                    png = tmp / f"{f[:-4]}-{size}.png"
                    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), str(src / f), "-o", str(png)], check=True)
                    line = f"{size} {hx} {hy} {png}"
                    if "ms" in spec:
                        line += f" {spec['ms']}"
                    lines.append(line)
            cfg = tmp / f"{name}.cfg"
            cfg.write_text("\n".join(lines) + "\n")
            subprocess.run(["xcursorgen", str(cfg), str(cur / name)], check=True)
    for target, names in m["aliases"].items():
        for a in names:
            if not (cur / a).exists():
                os.symlink(target, cur / a)
    (out / "index.theme").write_text("[Icon Theme]\nName=ReviveAero Cursors\nComment=Glassy aqua pointers with an animated busy orb\n")
    (out / "cursor.theme").write_text("[Icon Theme]\nInherits=ReviveAero-Cursors\n")
    print(f"xcursor theme -> {out} ({len(list(cur.iterdir()))} entries)")


if __name__ == "__main__":
    if sys.argv[1] == "gen":
        gen(sys.argv[2])
    else:
        build(sys.argv[2], sys.argv[3])
