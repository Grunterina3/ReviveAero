#!/usr/bin/env python3
"""Render the phase-1 style board: one frame showing the intended look.

This is a direction mock, drawn in SVG, not a screenshot of the real themes.
Usage: make-styleboard.py <tokens.json> <emblem.svg> <out.svg>
"""
import base64, json, subprocess, sys, pathlib

tokens = json.loads(pathlib.Path(sys.argv[1]).read_text())
emblem_svg = pathlib.Path(sys.argv[2])
out = pathlib.Path(sys.argv[3])
C = tokens["color"]

def png_uri(svg_path, w):
    png = subprocess.run(["rsvg-convert", "-w", str(w), str(svg_path)],
                         check=True, capture_output=True).stdout
    return "data:image/png;base64," + base64.b64encode(png).decode()

EMB_BIG = png_uri(emblem_svg, 150)
EMB_SMALL = png_uri(emblem_svg, 64)
DROP_SMALL = png_uri(emblem_svg.with_name("reviveaero-droplet.svg"), 40)
W, H = 1600, 1000
FONT = 'font-family="Open Sans, Noto Sans, sans-serif"'

def grad(id_, stops, x2="0", y2="1"):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for c, o in
                (st.split() for st in stops))
    return f'<linearGradient id="{id_}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'

G = tokens["gradient"]
defs = f"""
<defs>
  {grad("sky", G["sky"])}
  {grad("glossBtn", G["gloss-button"])}
  {grad("glossAccent", G["gloss-accent"])}
  {grad("glossLime", G["gloss-lime"])}
  {grad("prog", G["progress-aqua"])}
  <linearGradient id="hill1" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#C6F26A"/><stop offset="0.5" stop-color="#7CC41A"/><stop offset="1" stop-color="#3F7410"/></linearGradient>
  <linearGradient id="hill2" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#A6E22E"/><stop offset="1" stop-color="#5A9A12"/></linearGradient>
  <radialGradient id="sun" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#FFFFFF" stop-opacity="1"/><stop offset="0.25" stop-color="#FFFFFF" stop-opacity="0.75"/>
    <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
  <radialGradient id="bokeh" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.05"/><stop offset="0.8" stop-color="#FFFFFF" stop-opacity="0.22"/>
    <stop offset="1" stop-color="#FFFFFF" stop-opacity="0.45"/></radialGradient>
  <linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.65"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.05"/></linearGradient>
  <linearGradient id="titlebar" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#E6F7FF" stop-opacity="0.75"/><stop offset="0.5" stop-color="#BFE9FB" stop-opacity="0.55"/>
    <stop offset="0.51" stop-color="#8ED6F5" stop-opacity="0.45"/><stop offset="1" stop-color="#B5E6FA" stop-opacity="0.55"/></linearGradient>
  <linearGradient id="taskbar" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0B4C78" stop-opacity="0.35"/><stop offset="0.48" stop-color="#0B3657" stop-opacity="0.45"/>
    <stop offset="0.5" stop-color="#062A47" stop-opacity="0.62"/><stop offset="1" stop-color="#0B4C78" stop-opacity="0.55"/></linearGradient>
  <radialGradient id="btnClose" cx="0.5" cy="0.75" r="0.7">
    <stop offset="0" stop-color="#FFB3A8"/><stop offset="0.5" stop-color="#E5484D"/><stop offset="1" stop-color="#9E1F24"/></radialGradient>
  <radialGradient id="btnAqua" cx="0.5" cy="0.75" r="0.7">
    <stop offset="0" stop-color="#C4F3FF"/><stop offset="0.5" stop-color="#1FBDF0"/><stop offset="1" stop-color="#08649A"/></radialGradient>
  <radialGradient id="taskGlow" cx="0.5" cy="1" r="0.8">
    <stop offset="0" stop-color="#8FE6FF" stop-opacity="0.85"/><stop offset="1" stop-color="#8FE6FF" stop-opacity="0"/></radialGradient>
  <filter id="b3" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="3"/></filter>
  <filter id="b14" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="b30" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>
  <filter id="glass" x="0" y="0" width="100%" height="100%"><feGaussianBlur stdDeviation="16"/></filter>
  <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur stdDeviation="12" result="g"/><feFlood flood-color="#52D4FA" flood-opacity="0.75"/>
    <feComposite in2="g" operator="in"/></filter>
  <filter id="tshadowDark"><feDropShadow dx="0" dy="1" stdDeviation="0.8" flood-color="#04396B" flood-opacity="0.9"/></filter>
  <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0.7"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
  <filter id="tshadow"><feDropShadow dx="0" dy="1" stdDeviation="0.6" flood-color="#FFFFFF" flood-opacity="0.9"/></filter>
  <clipPath id="win"><rect x="660" y="120" width="860" height="600" rx="12"/></clipPath>
  <clipPath id="bar"><rect x="0" y="944" width="{W}" height="56"/></clipPath>
</defs>"""

# ---------------- background scene (reused under the blurred glass) --------
WALLPAPER = pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else None
bubbles = [(160, 830, 46), (600, 600, 22), (430, 790, 30), (1480, 90, 40), (1380, 190, 18),
           (620, 880, 28), (610, 330, 14), (1220, 870, 24)]
scene = f"""
<g id="scene">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <circle cx="1240" cy="90" r="260" fill="url(#sun)"/>
  <g fill="#FFFFFF" filter="url(#b30)" opacity="0.85">
    <ellipse cx="260" cy="230" rx="260" ry="60"/><ellipse cx="420" cy="200" rx="160" ry="70"/>
    <ellipse cx="1100" cy="330" rx="300" ry="55"/><ellipse cx="900" cy="420" rx="200" ry="40"/>
  </g>
  <path d="M0 760 C 260 650 520 650 820 740 C 1100 820 1350 700 1600 690 L1600 1000 L0 1000 Z" fill="url(#hill2)"/>
  <path d="M0 830 C 300 760 640 800 900 860 C 1150 915 1400 840 1600 820 L1600 1000 L0 1000 Z" fill="url(#hill1)"/>
  <path d="M0 830 C 300 760 640 800 900 860 C 1150 915 1400 840 1600 820" fill="none" stroke="#F3FFD6" stroke-width="5" opacity="0.7" filter="url(#b3)"/>
  {''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#bokeh)" stroke="#FFFFFF" stroke-opacity="0.6" stroke-width="1.2"/><ellipse cx="{x - r*0.35}" cy="{y - r*0.45}" rx="{r*0.35}" ry="{r*0.18}" fill="#FFFFFF" fill-opacity="0.75" transform="rotate(-30 {x - r*0.35} {y - r*0.45})"/>' for x, y, r in bubbles)}
</g>"""

# ---------------- title block ----------------------------------------------
if WALLPAPER:
    wp_uri = "data:image/jpeg;base64," + base64.b64encode(WALLPAPER.read_bytes()).decode()
    scene = f'<g id="scene"><image href="{wp_uri}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/></g>'

title = f"""
<image href="{EMB_BIG}" x="70" y="70" width="150" height="150"/>
<text x="240" y="150" {FONT} font-size="76" font-weight="300" fill="#FFFFFF" filter="url(#b3)" opacity="0.8">Revive<tspan font-weight="600">Aero</tspan></text>
<text x="240" y="150" {FONT} font-size="76" font-weight="300" fill="#0B3657">Revive<tspan font-weight="600">Aero</tspan></text>
<text x="244" y="192" {FONT} font-size="22" fill="#0B4C78">Debian 13 &#183; KDE Plasma 6</text>
<text x="74" y="300" {FONT} font-size="15" font-weight="600" fill="#0B3657" letter-spacing="2">PALETTE</text>
"""
sw = [("aqua 300", C["aqua"]["300"]), ("aqua 500", C["aqua"]["500"]), ("aqua 700", C["aqua"]["700"]),
      ("sky", C["sky"]["mid"]), ("lime 300", C["lime"]["300"]), ("lime 500", C["lime"]["500"]),
      ("white", C["white"]), ("ink 900", C["ink"]["900"])]
for i, (n, c) in enumerate(sw):
    x, y = 74 + (i % 4) * 128, 316 + (i // 4) * 118
    title += f"""
<rect x="{x}" y="{y}" width="112" height="72" rx="8" fill="{c}" stroke="#0B4C78" stroke-opacity="0.35"/>
<rect x="{x+3}" y="{y+3}" width="106" height="32" rx="6" fill="url(#sheen)"/>
<text x="{x}" y="{y+92}" {FONT} font-size="14" font-weight="600" fill="#0B3657">{n}</text>
<text x="{x}" y="{y+108}" {FONT} font-size="13" fill="#2A4459">{c.upper()}</text>"""

title += f"""
<text x="74" y="580" {FONT} font-size="15" font-weight="600" fill="#0B3657" letter-spacing="2">TYPE &#8212; OPEN SANS</text>
<text x="74" y="626" {FONT} font-size="38" font-weight="300" fill="#0B3657">Clear as water.</text>
<text x="74" y="660" {FONT} font-size="20" font-weight="600" fill="#0B3657">Window titles &#183; 10pt semibold</text>
<text x="74" y="688" {FONT} font-size="17" fill="#2A4459">Body text and menus &#183; 10pt regular, 0123456789</text>
"""

# ---------------- glass window ---------------------------------------------
win = f"""
<rect x="660" y="120" width="860" height="600" rx="12" fill="#000" filter="url(#glow)"/>
<rect x="656" y="126" width="868" height="604" rx="14" fill="#06305E" opacity="0.35" filter="url(#b14)"/>
<g clip-path="url(#win)">
  <use href="#scene" filter="url(#glass)"/>
  <rect x="660" y="120" width="860" height="660" fill="#E1F5FF" fill-opacity="0.38"/>
  <rect x="660" y="120" width="860" height="44" fill="url(#titlebar)"/>
  <rect x="660" y="120" width="860" height="22" fill="#FFFFFF" fill-opacity="0.35"/>
  <rect x="676" y="164" width="828" height="540" rx="5" fill="#F7FCFF" fill-opacity="0.94" stroke="#0B4C78" stroke-opacity="0.3"/>
</g>
<rect x="660.5" y="120.5" width="859" height="599" rx="12" fill="none" stroke="#0B3657" stroke-opacity="0.55"/>
<rect x="661.5" y="121.5" width="857" height="597" rx="11" fill="none" stroke="#FFFFFF" stroke-opacity="0.7"/>
<image href="{DROP_SMALL}" x="672" y="124" width="34" height="34"/>
<text x="712" y="149" {FONT} font-size="15" font-weight="600" fill="#0B2A44" filter="url(#tshadow)">Welcome to ReviveAero</text>
"""
# Caption buttons: rounded rectangles, wider close button, glassy two-tone fill.
CAPTION = [("min", 1376, 32), ("max", 1416, 32), ("close", 1456, 50)]
BTN_Y, BTN_H = 130, 24
for sym, x, w in CAPTION:
    close = sym == "close"
    cx, cy = x + w / 2, BTN_Y + BTN_H / 2
    top, mid, low, edge, glowc = (("#FFC2B8", "#F0605A", "#B8262B", "#7A1216", "#FF6A5E") if close else
                                  ("#D8F7FF", "#3CC6F5", "#0A80C4", "#08466F", "#52D4FA"))
    win += f"""
<linearGradient id="cap{sym}" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{top}"/><stop offset="0.48" stop-color="{mid}"/>
  <stop offset="0.52" stop-color="{low}"/><stop offset="1" stop-color="{mid}"/></linearGradient>
<rect x="{x-3}" y="{BTN_Y-3}" width="{w+6}" height="{BTN_H+6}" rx="7" fill="{glowc}" opacity="0.5" filter="url(#b3)"/>
<rect x="{x}" y="{BTN_Y}" width="{w}" height="{BTN_H}" rx="5" fill="url(#cap{sym})" stroke="{edge}" stroke-opacity="0.85"/>
<rect x="{x+1.5}" y="{BTN_Y+1.5}" width="{w-3}" height="{BTN_H-3}" rx="4" fill="none" stroke="#FFFFFF" stroke-opacity="0.55"/>
<rect x="{x+2}" y="{BTN_Y+2}" width="{w-4}" height="{BTN_H/2-2}" rx="3.5" fill="#FFFFFF" fill-opacity="0.4"/>
<ellipse cx="{cx}" cy="{BTN_Y+BTN_H-3}" rx="{w*0.32}" ry="3" fill="#FFFFFF" fill-opacity="0.35" filter="url(#b3)"/>"""
    if sym == "min":
        win += f'<rect x="{cx-5.5}" y="{cy+2}" width="11" height="3" rx="1" fill="#FFFFFF" stroke="#04396B" stroke-opacity="0.5" stroke-width="0.6"/>'
    elif sym == "max":
        win += f'<rect x="{cx-5.5}" y="{cy-5}" width="11" height="10" rx="1.5" fill="none" stroke="#FFFFFF" stroke-width="2.4"/>'
    else:
        win += (f'<path d="M{cx-5} {cy-5} L{cx+5} {cy+5} M{cx+5} {cy-5} L{cx-5} {cy+5}" '
                f'stroke="#5A0A0E" stroke-opacity="0.45" stroke-width="4.4" stroke-linecap="round"/>'
                f'<path d="M{cx-5} {cy-5} L{cx+5} {cy+5} M{cx+5} {cy-5} L{cx-5} {cy+5}" '
                f'stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round"/>')

# window content
def gloss_button(x, y, w, h, fill, label, color="#0B2A44"):
    return f"""
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="url(#{fill})" stroke="#0B4C78" stroke-opacity="0.55"/>
<rect x="{x+1.5}" y="{y+1.5}" width="{w-3}" height="{h/2-2}" rx="6" fill="#FFFFFF" fill-opacity="0.45"/>
<text x="{x+w/2}" y="{y+h/2+6}" {FONT} font-size="16" font-weight="600" fill="{color}" text-anchor="middle"{' filter="url(#tshadowDark)"' if color == "#FFFFFF" else ""}>{label}</text>"""

win += f"""
<text x="712" y="214" {FONT} font-size="26" font-weight="300" fill="#0B3657">Let&#8217;s get you set up.</text>
<text x="712" y="244" {FONT} font-size="15" fill="#2A4459">Pick a wallpaper, turn effects up or down, and you&#8217;re done.</text>
"""
win += gloss_button(712, 280, 170, 40, "glossAccent", "Get started", "#03294A")
win += gloss_button(898, 280, 140, 40, "glossBtn", "Later")
win += gloss_button(1054, 280, 170, 40, "glossLime", "Install", "#1F3D08")

# progress bar with shine
win += f"""
<text x="712" y="368" {FONT} font-size="14" fill="#2A4459">Installing system&#8230;  64%</text>
<rect x="712" y="380" width="520" height="22" rx="11" fill="#DCEFF8" stroke="#0B4C78" stroke-opacity="0.45"/>
<rect x="714" y="382" width="{516*0.64:.0f}" height="18" rx="9" fill="url(#prog)"/>
<rect x="714" y="382" width="{516*0.64:.0f}" height="8" rx="4" fill="#FFFFFF" fill-opacity="0.5"/>
<rect x="{714+516*0.64-150:.0f}" y="382" width="110" height="18" rx="9" fill="url(#shine)"/>
"""
# toggle + checkbox + slider row
win += f"""
<text x="712" y="448" {FONT} font-size="15" fill="#0B2A44">Glass effects</text>
<rect x="840" y="430" width="56" height="26" rx="13" fill="url(#glossAccent)" stroke="#0B4C78" stroke-opacity="0.55"/>
<circle cx="883" cy="443" r="11" fill="url(#glossBtn)" stroke="#0B4C78" stroke-opacity="0.45"/>
<text x="930" y="448" {FONT} font-size="15" fill="#0B2A44">Reduced effects</text>
<rect x="1060" y="430" width="56" height="26" rx="13" fill="#DCEFF8" stroke="#0B4C78" stroke-opacity="0.45"/>
<circle cx="1073" cy="443" r="11" fill="url(#glossBtn)" stroke="#0B4C78" stroke-opacity="0.45"/>
<rect x="712" y="478" width="20" height="20" rx="4" fill="url(#glossAccent)" stroke="#0B4C78" stroke-opacity="0.6"/>
<path d="M716 488 L721 493 L729 482" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
<text x="742" y="494" {FONT} font-size="15" fill="#0B2A44">Play startup chime</text>
<rect x="930" y="486" width="300" height="6" rx="3" fill="#C4E4F2" stroke="#0B4C78" stroke-opacity="0.35"/>
<rect x="930" y="486" width="190" height="6" rx="3" fill="url(#prog)"/>
<circle cx="1120" cy="489" r="10" fill="url(#glossBtn)" stroke="#0B4C78" stroke-opacity="0.5"/>
"""
# wallpaper thumbnails (tiny renders of the scene)
for i in range(4):
    x = 712 + i * 196
    win += f"""
<g transform="translate({x} 530)">
  <clipPath id="th{i}"><rect width="180" height="112" rx="6"/></clipPath>
  <g clip-path="url(#th{i})"><g transform="scale(0.2) translate({-(0, 240, 470, 700)[i]} {-(180, 300, 380, 440)[i]})"><use href="#scene"/></g></g>
  <rect width="180" height="112" rx="6" fill="none" stroke="{'#1FBDF0' if i == 0 else '#0B4C78'}" stroke-width="{3 if i == 0 else 1}" stroke-opacity="{1 if i == 0 else 0.4}"/>
</g>"""
win += f'<text x="712" y="682" {FONT} font-size="13" fill="#557086">Wallpaper thumbnails here are crops of this mock; the real set comes in phase 3.</text>'

# ---------------- taskbar ---------------------------------------------------
bar = f"""
<g clip-path="url(#bar)"><use href="#scene" filter="url(#glass)"/></g>
<rect x="0" y="944" width="{W}" height="56" fill="url(#taskbar)"/>
<rect x="0" y="944" width="{W}" height="1" fill="#FFFFFF" fill-opacity="0.6"/>
<rect x="0" y="945" width="{W}" height="26" fill="#FFFFFF" fill-opacity="0.12"/>
<circle cx="38" cy="969" r="30" fill="#8FE6FF" opacity="0.55" filter="url(#b3)"/>
<image href="{EMB_SMALL}" x="8" y="934" width="62" height="62"/>
"""
for i, lab in enumerate(["Files", "Firefox", "Welcome"]):
    x = 96 + i * 170
    active = lab == "Welcome"
    bar += f"""
<rect x="{x}" y="952" width="160" height="40" rx="6" fill="#FFFFFF" fill-opacity="{0.28 if active else 0.12}" stroke="#FFFFFF" stroke-opacity="{0.7 if active else 0.35}"/>
{'<rect x="%d" y="952" width="160" height="40" rx="6" fill="url(#taskGlow)"/>' % x if active else ''}
<rect x="{x+1}" y="953" width="158" height="18" rx="5" fill="#FFFFFF" fill-opacity="0.18"/>
<text x="{x+80}" y="978" {FONT} font-size="15" fill="#FFFFFF" text-anchor="middle">{lab}</text>"""
bar += f"""
<text x="{W-24}" y="966" {FONT} font-size="15" font-weight="600" fill="#FFFFFF" text-anchor="end">4:36 PM</text>
<text x="{W-24}" y="986" {FONT} font-size="12" fill="#E8FCFF" text-anchor="end">Sun, Dec 20</text>
<text x="{W-24}" y="928" {FONT} font-size="12" fill="#0B3657" fill-opacity="0.7" text-anchor="end">Direction mock, phase 1 &#8212; not a screenshot</text>
"""

svg = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{defs}{scene}{title}{win}{bar}</svg>'
out.write_text(svg)
print("wrote", out)
