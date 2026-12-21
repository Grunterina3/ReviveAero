#!/usr/bin/env python3
"""Generate the ReviveAero Aurorae window decoration.

Glass title bar with a hard gloss split, glass side borders, an aqua glow
around the active window, and rounded-rectangle caption buttons
(minimize/maximize in aqua, a wider red close button), spaced apart.

Output: <out>/ReviveAero/{decoration,minimize,maximize,restore,close}.svg,
        ReviveAerorc, metadata.desktop
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from aerolib import Atlas, write_svg, streak_png

OUTROOT = pathlib.Path(sys.argv[1])
VERSION = "0.2.0"

# ---- geometry (logical px) ----------------------------------------------
PAD_L = PAD_R = 16       # shadow/glow padding
PAD_T, PAD_B = 12, 20
BORDER = 6               # glass side/bottom border
TITLE_EDGE_T, TITLE_H, TITLE_EDGE_B = 4, 22, 4
TITLEBAR = TITLE_EDGE_T + TITLE_H + TITLE_EDGE_B     # 30
R_TOP, R_BOT = 8, 4      # frame corner radii
BTN_H, BTN_W, BTN_W_CLOSE = 22, 30, 46
BTN_INSET = 2            # transparent margin inside each button, used for its glow
BTN_SPACING = 4          # + 2*BTN_INSET = 8px visible gap between buttons

TOP_H = PAD_T + TITLEBAR          # 42
SIDE_W = PAD_L + BORDER           # 22
BOT_H = BORDER + PAD_B            # 26
MID = 128                         # middle pieces (tiled); one repeat of the streak pattern
STREAK_TILE = 2 * MID             # streak texture size: it repeats every size/2 across


# Tinted glass, not milky white: sky-blue with the desktop showing through
# (KWin blurs behind it), a brighter upper half with a crisp horizon, and
# faint diagonal streaks. Inactive windows: the same glass, greyer and paler.
STYLES = {
    "active": dict(
        title=[(0, "#A9DEF7", 0.74), (0.46, "#6CBDE9", 0.60), (0.50, "#2F92D0", 0.56), (1, "#4AA8DF", 0.64)],
        border=("#4AA8DF", 0.62), rim_out=("#06304F", 0.72), rim_in=("#FFFFFF", 0.60),
        inner=("#06304F", 0.45), glow=("#52D4FA", 0.80), shadow=("#06305E", 0.50), streaks=0.75),
    "inactive": dict(
        title=[(0, "#E4EEF4", 0.70), (0.46, "#C6D8E3", 0.56), (0.50, "#A9C1D1", 0.52), (1, "#B7CDDA", 0.58)],
        border=("#AFC6D5", 0.56), rim_out=("#3E5A70", 0.50), rim_in=("#FFFFFF", 0.55),
        inner=("#4A6478", 0.32), glow=None, shadow=("#06305E", 0.26), streaks=0.35),
}


def rr_path(x, y, w, h, rt, rb):
    """Rounded rect path with top radius rt and bottom radius rb."""
    return (f"M{x+rt} {y} H{x+w-rt} A{rt} {rt} 0 0 1 {x+w} {y+rt} V{y+h-rb} "
            f"A{rb} {rb} 0 0 1 {x+w-rb} {y+h} H{x+rb} A{rb} {rb} 0 0 1 {x} {y+h-rb} "
            f"V{y+rt} A{rt} {rt} 0 0 1 {x+rt} {y} Z")


SCALE = 2   # pieces are rasterised at 2x so they stay sharp on HiDPI screens


def lite_style(s):
    """Near-opaque copy of a style for reduced effects (no blur behind)."""
    o = dict(s)
    o["title"] = [(off, c, min(1.0, a * 1.45)) for off, c, a in s["title"]]
    o["border"] = (s["border"][0], min(1.0, s["border"][1] * 1.5))
    return o


LITE = False


def frame_svg(st):
    """Standalone SVG of one whole decoration state (frame + shadow + glow).

    QtSvg (used by KWin's Aurorae) cannot render nested <svg> or clipping, so
    the frame is drawn once here with full SVG features (masks, blur) by
    librsvg, then sliced into the nine pieces by slice_pieces().
    """
    s = lite_style(STYLES[st]) if LITE else STYLES[st]
    W, H = SIDE_W * 2 + MID, TOP_H + MID + BOT_H
    fx, fy, fw, fh = PAD_L, PAD_T, W - PAD_L - PAD_R, H - PAD_T - PAD_B
    shape = rr_path(fx, fy, fw, fh, R_TOP, R_BOT)
    rim_in = rr_path(fx + 1, fy + 1, fw - 2, fh - 2, R_TOP - 1, R_BOT - 1)
    client = f"M{fx+BORDER} {fy+TITLEBAR} H{fx+fw-BORDER} V{fy+fh-BORDER} H{fx+BORDER} Z"
    tb = (f"M{fx} {fy+R_TOP} A{R_TOP} {R_TOP} 0 0 1 {fx+R_TOP} {fy} H{fx+fw-R_TOP} "
          f"A{R_TOP} {R_TOP} 0 0 1 {fx+fw} {fy+R_TOP} V{fy+TITLEBAR} H{fx} Z")
    stops = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in s["title"])
    import base64
    streak = base64.b64encode(streak_png(STREAK_TILE, s["streaks"])).decode()
    glow = ""
    if s["glow"]:
        glow = (f'<path d="{shape}" fill="none" stroke="{s["glow"][0]}" stroke-opacity="{s["glow"][1]}" '
                f'stroke-width="6" filter="url(#glow)" mask="url(#outside)"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="title" gradientUnits="userSpaceOnUse" x1="0" y1="{fy}" x2="0" y2="{fy+TITLEBAR}">{stops}</linearGradient>
  <pattern id="streaks" patternUnits="userSpaceOnUse" x="{SIDE_W}" y="0" width="{STREAK_TILE}" height="{STREAK_TILE}">
    <image width="{STREAK_TILE}" height="{STREAK_TILE}" href="data:image/png;base64,{streak}"/></pattern>
  <filter id="shadow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5.5"/></filter>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.4"/></filter>
  <mask id="outside" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">
    <rect width="{W}" height="{H}" fill="#fff"/><path d="{shape}" fill="#000"/></mask>
</defs>
<path d="{shape}" transform="translate(0 3)" fill="{s["shadow"][0]}" fill-opacity="{s["shadow"][1]}" filter="url(#shadow)" mask="url(#outside)"/>
{glow}
<path d="{shape} {client}" fill-rule="evenodd" fill="{s["border"][0]}" fill-opacity="{s["border"][1]}"/>
<path d="{tb}" fill="url(#title)"/>
<path d="{tb}" fill="url(#streaks)"/>
<path d="{shape}" fill="none" stroke="{s["rim_out"][0]}" stroke-opacity="{s["rim_out"][1]}"/>
<path d="{rim_in}" fill="none" stroke="{s["rim_in"][0]}" stroke-opacity="{s["rim_in"][1]}"/>
<path d="{client}" fill="none" stroke="{s["inner"][0]}" stroke-opacity="{s["inner"][1]}"/>
</svg>"""


def mask_svg():
    W, H = SIDE_W * 2 + MID, TOP_H + MID + BOT_H
    fx, fy, fw, fh = PAD_L, PAD_T, W - PAD_L - PAD_R, H - PAD_T - PAD_B
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<path d="{rr_path(fx, fy, fw, fh, R_TOP, R_BOT)}" fill="#000"/></svg>')


def slice_pieces(svg_text, prefix, y0, skip_center=False):
    """Rasterise svg_text at SCALE and return <image> elements, one per piece."""
    import base64, io, subprocess
    from PIL import Image
    png = subprocess.run(["rsvg-convert", "-z", str(SCALE)], input=svg_text.encode(),
                         capture_output=True, check=True).stdout
    full = Image.open(io.BytesIO(png)).convert("RGBA")
    xs = {"left": (0, SIDE_W), "mid": (SIDE_W, MID), "right": (SIDE_W + MID, SIDE_W)}
    ys = {"top": (0, TOP_H), "mid": (TOP_H, MID), "bottom": (TOP_H + MID, BOT_H)}
    out = []
    for cy, (py, ph) in ys.items():
        for cx, (px, pw) in xs.items():
            nm = ({"top": "top", "mid": "", "bottom": "bottom"}[cy] +
                  {"left": "left", "mid": "", "right": "right"}[cx]) or "center"
            eid = f"{prefix}-{nm}"
            if nm == "center" and skip_center:
                out.append(f'<rect id="{eid}" x="{px}" y="{y0+py}" width="{pw}" height="{ph}" fill="#000" fill-opacity="0"/>')
                continue
            crop = full.crop((px * SCALE, py * SCALE, (px + pw) * SCALE, (py + ph) * SCALE))
            buf = io.BytesIO(); crop.save(buf, "PNG")
            data = base64.b64encode(buf.getvalue()).decode()
            out.append(f'<image id="{eid}" x="{px}" y="{y0+py}" width="{pw}" height="{ph}" '
                       f'preserveAspectRatio="none" xlink:href="data:image/png;base64,{data}"/>')
    return "".join(out)


def maximized(at, prefix, st, y0):
    s = lite_style(STYLES[st]) if LITE else STYLES[st]
    g = at.grad(s["title"], units="objectBoundingBox")
    at.add(f'<g id="{prefix}-center"><rect x="0" y="{y0}" width="{MID}" height="{TITLEBAR}" fill="{g}"/>'
           f'<rect x="0" y="{y0+TITLEBAR-1}" width="{MID}" height="1" fill="{s["inner"][0]}" fill-opacity="{s["inner"][1]}"/></g>')


def decoration_svg():
    at = Atlas()
    W, H = SIDE_W * 2 + MID, TOP_H + MID + BOT_H
    y = 0
    for prefix, st in (("decoration", "active"), ("decoration-inactive", "inactive")):
        at.add(slice_pieces(frame_svg(st), prefix, y, skip_center=True)); y += H + 10
    if not LITE:   # blur region; the Lite variant is meant to run without blur
        at.add(slice_pieces(mask_svg(), "mask", y)); y += H + 10
    for prefix, st in (("decoration-maximized", "active"), ("decoration-maximized-inactive", "inactive")):
        maximized(at, prefix, st, y); y += TITLEBAR + 10
    at.width, at.cursor_y = W, y
    return at.svg()


# ---- caption buttons ------------------------------------------------------
PALETTE = {
    #            top        mid        low        bottom     edge       glow
    "aqua":    ("#D8F7FF", "#3CC6F5", "#0A80C4", "#3CC6F5", "#08466F", "#52D4FA"),
    "aquaHot": ("#F0FCFF", "#7EE0FF", "#1FA8E6", "#7EE0FF", "#0A5A8A", "#8FE6FF"),
    "aquaDown":("#7CCBEE", "#1C88C8", "#06528A", "#1C88C8", "#04355C", "#1FBDF0"),
    "red":     ("#FFC2B8", "#F0605A", "#B8262B", "#F0605A", "#7A1216", "#FF6A5E"),
    "redHot":  ("#FFE0DA", "#FF8A80", "#D8383C", "#FF8A80", "#8A1A1E", "#FF9A8E"),
    "redDown": ("#E07A72", "#C23A38", "#8A1418", "#C23A38", "#5A0A0E", "#E5484D"),
    "idle":    ("#F4F9FB", "#CFE1EA", "#A9C3D1", "#C7DCE6", "#5E7A8E", None),
    "idleRed": ("#FAEDEC", "#E3B8B6", "#C58C8B", "#DDB0AE", "#7A4A4C", None),
    "ghost":   ("#FFFFFF", "#E6EEF2", "#D2DEE5", "#E0E9EE", "#9DB3C4", None),
}


def symbol(kind, cx, cy, dy=0, ink="#FFFFFF", outline="#04396B", oo=0.5):
    cy += dy
    if kind == "minimize":
        return (f'<rect x="{cx-5.5}" y="{cy+2}" width="11" height="3" rx="1" fill="{ink}" '
                f'stroke="{outline}" stroke-opacity="{oo}" stroke-width="0.6"/>')
    if kind == "maximize":
        return (f'<rect x="{cx-5.5}" y="{cy-5}" width="11" height="10" rx="1.5" fill="none" '
                f'stroke="{outline}" stroke-opacity="{oo}" stroke-width="3.6"/>'
                f'<rect x="{cx-5.5}" y="{cy-5}" width="11" height="10" rx="1.5" fill="none" stroke="{ink}" stroke-width="2.2"/>')
    if kind == "restore":
        a = (f'<rect x="{cx-2.5}" y="{cy-6}" width="9" height="8" rx="1.2" fill="none" stroke="{{c}}" stroke-width="{{w}}"/>'
             f'<rect x="{cx-6.5}" y="{cy-2}" width="9" height="8" rx="1.2" fill="{{f}}" stroke="{{c}}" stroke-width="{{w}}"/>')
        return (a.format(c=outline, w=3.4, f="none").replace('stroke="' + outline + '"', f'stroke="{outline}" stroke-opacity="{oo}"')
                + a.format(c=ink, w=2.0, f="none"))
    if kind == "close":
        d = f"M{cx-5} {cy-5} L{cx+5} {cy+5} M{cx+5} {cy-5} L{cx-5} {cy+5}"
        return (f'<path d="{d}" stroke="#5A0A0E" stroke-opacity="0.45" stroke-width="4.4" stroke-linecap="round"/>'
                f'<path d="{d}" stroke="{ink}" stroke-width="2.8" stroke-linecap="round"/>')
    raise ValueError(kind)


def button_state(at, eid, kind, w, h, pal, glow_strength, dy, ink, y0):
    top, mid, low, bot, edge, glowc = PALETTE[pal]
    x, y = 0, y0
    i = BTN_INSET
    bx, by, bw, bh = x + i, y + i, w - 2 * i, h - 2 * i
    g = at.grad([(0, top, 1), (0.48, mid, 1), (0.52, low, 1), (1, bot, 1)], units="userSpaceOnUse",
                coords=(0, by, 0, by + bh))
    refl = at.rgrad([(0, "#FFFFFF", 0.45), (1, "#FFFFFF", 0)], bx + bw / 2, by + bh - 2, bw * 0.38)
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#000" fill-opacity="0"/>']
    if glowc and glow_strength:
        for k, a in ((2, 0.18), (1.2, 0.30), (0.5, 0.45)):
            parts.append(f'<rect x="{bx-k}" y="{by-k}" width="{bw+2*k}" height="{bh+2*k}" rx="{4+k}" '
                         f'fill="{glowc}" fill-opacity="{a*glow_strength:.2f}"/>')
    parts += [
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="4" fill="{g}" stroke="{edge}" stroke-opacity="0.9" stroke-width="1"/>',
        f'<rect x="{bx+1}" y="{by+1}" width="{bw-2}" height="{bh-2}" rx="3.2" fill="none" stroke="#FFFFFF" stroke-opacity="0.55"/>',
        f'<rect x="{bx+1.5}" y="{by+1.5}" width="{bw-3}" height="{bh/2-1.5}" rx="3" fill="#FFFFFF" fill-opacity="0.38"/>',
        f'<ellipse cx="{bx+bw/2}" cy="{by+bh-2.5}" rx="{bw*0.36}" ry="3.2" fill="{refl}"/>',
        symbol(kind, bx + bw / 2, by + bh / 2, dy, ink=ink,
               outline=edge, oo=0.55),
    ]
    at.add(f'<g id="{eid}">{"".join(parts)}</g>')


def button_svg(kind):
    at = Atlas()
    w = BTN_W_CLOSE if kind == "close" else BTN_W
    red = kind == "close"
    states = [
        ("active-center",               "red" if red else "aqua",        0.6, 0, "#FFFFFF"),
        ("hover-center",                "redHot" if red else "aquaHot",  1.0, 0, "#FFFFFF"),
        ("pressed-center",              "redDown" if red else "aquaDown", 0.8, 1, "#F0F0F0"),
        ("inactive-center",             "idleRed" if red else "idle",    0,   0, "#FFFFFF"),
        ("hover-inactive-center",       "red" if red else "aqua",        0.6, 0, "#FFFFFF"),
        ("pressed-inactive-center",     "redDown" if red else "aquaDown", 0.6, 1, "#F0F0F0"),
        ("deactivated-center",          "ghost",                          0,   0, "#B8C8D3"),
        ("deactivated-inactive-center", "ghost",                          0,   0, "#C8D5DE"),
    ]
    for eid, pal, glow, dy, ink in states:
        x, y = at.reserve(w, BTN_H, 6)
        button_state(at, eid, kind, w, BTN_H, pal, glow, dy, ink, y)
    return at.svg()


def rc():
    return f"""[General]
TitleAlignment=Left
TitleVerticalAlignment=Center
Animation=160
ActiveTextColor=11,42,68,255
InactiveTextColor=85,112,134,255
UseTextShadow=true
ActiveTextShadowColor=255,255,255,210
InactiveTextShadowColor=255,255,255,150
TextShadowOffsetX=0
TextShadowOffsetY=1
HaloActive=false
HaloInactive=false
LeftButtons=M
RightButtons=IAX
Shadow=true
DecorationPosition=0

[Layout]
BorderLeft={BORDER}
BorderRight={BORDER}
BorderBottom={BORDER}
TitleEdgeTop={TITLE_EDGE_T}
TitleEdgeBottom={TITLE_EDGE_B}
TitleEdgeLeft=6
TitleEdgeRight=6
TitleEdgeTopMaximized={TITLE_EDGE_T}
TitleEdgeBottomMaximized={TITLE_EDGE_B}
TitleEdgeLeftMaximized=4
TitleEdgeRightMaximized=2
TitleBorderLeft=6
TitleBorderRight=6
TitleHeight={TITLE_H}
ButtonWidth={BTN_W}
ButtonHeight={BTN_H}
ButtonWidthMinimize={BTN_W}
ButtonWidthMaximizeRestore={BTN_W}
ButtonWidthClose={BTN_W_CLOSE}
ButtonWidthMenu=22
ButtonSpacing={BTN_SPACING}
ButtonMarginTop=0
ExplicitButtonSpacer=10
PaddingTop={PAD_T}
PaddingBottom={PAD_B}
PaddingLeft={PAD_L}
PaddingRight={PAD_R}
"""


def metadata(name):
    lite = name.endswith("Lite")
    return f"""[Desktop Entry]
Name={"ReviveAero Lite" if lite else "ReviveAero"}
Comment={"Opaque glass title bars for reduced effects" if lite else "Glass title bars with glowing rounded buttons"}
X-KDE-PluginInfo-Name={name}
X-KDE-PluginInfo-Author=ReviveAero contributors
X-KDE-PluginInfo-Email=maintainers@reviveaero.invalid
X-KDE-PluginInfo-Website=https://github.com/Grunterina3/ReviveAero
X-KDE-PluginInfo-Version={VERSION}
X-KDE-PluginInfo-License=CC-BY-SA-4.0
"""


if __name__ == "__main__":
    for name in ("ReviveAero", "ReviveAeroLite"):
        LITE = name.endswith("Lite")
        OUT = OUTROOT / name
        OUT.mkdir(parents=True, exist_ok=True)
        write_svg(OUT / "decoration.svg", decoration_svg())
        for k in ("minimize", "maximize", "restore", "close"):
            write_svg(OUT / f"{k}.svg", button_svg(k))
        (OUT / f"{name}rc").write_text(rc())
        (OUT / "metadata.desktop").write_text(metadata(name))
        print("aurorae ->", OUT)
