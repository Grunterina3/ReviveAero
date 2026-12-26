#!/usr/bin/python3.12
"""Compose a desktop preview from the real theme files.

Paints the Plasma theme (panel, tasks, popup, tooltip), the Aurorae decoration
and caption buttons with QtSvg (the renderer Plasma and KWin use), over the
style-board scene, emulating KWin's blur + background-contrast behind glass.
Window contents come from a separately rendered Kvantum/GTK screenshot.

usage: preview-desktop.py REPO OUT.png [client.png] [--reduced]
"""
import io, re, subprocess, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from PIL import Image, ImageFilter, ImageEnhance
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QImage, QPainter, QColor, QFont, QPainterPath, QPen, QFontMetrics
from PyQt5.QtCore import Qt, QRectF, QPointF
from qtframe import load, Frame

REPO = pathlib.Path(sys.argv[1])
OUT = pathlib.Path(sys.argv[2])
CLIENT = next((a for a in sys.argv[3:] if not a.startswith("--")), None)
REDUCED = "--reduced" in sys.argv
W, H = 1600, 1000
app = QApplication(["preview"])

PT = REPO / "packages/reviveaero-plasma-theme/desktoptheme/ReviveAero"
AUR_NAME = "ReviveAeroLite" if REDUCED else "ReviveAero"
AUR = REPO / "packages/reviveaero-window-decoration/aurorae/themes" / AUR_NAME
LOGO = REPO / "design/logo"
sys.path.insert(0, str(REPO / "packages/reviveaero-icon-theme"))
from icons import OBJECTS, resample                                        # noqa: E402
MASTERS = REPO / "packages/reviveaero-icon-theme/masters"


def app_icon(name):
    for m, places in OBJECTS.items():
        if any(name in n.split() for n in places.values()) and (MASTERS / f"{m}.png").exists():
            return MASTERS / f"{m}.png"
    return REPO / "design/art/orb.png"


def theme(rel):
    """Plasma lookup: translucent/ first when contrast is on, else base."""
    t = PT / "translucent" / rel
    return load(t) if (not REDUCED and t.exists()) else load(PT / rel)


def scene_png():
    wp = pathlib.Path(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--wallpaper=")), REPO / "art/masters/hills.jpg"))
    im = Image.open(wp).convert("RGB")
    k = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    b = io.BytesIO(); im.crop((x, y, x + W, y + H)).save(b, "PNG")
    return b.getvalue()


def vector_scene_png():
    sb = (REPO / "design/styleboard/styleboard.svg").read_text()
    head = sb[:sb.index("</defs>") + len("</defs>")]
    start = sb.index('<g id="scene">')
    end = sb.index("\n</g>", start) + len("\n</g>")
    svg = head + sb[start:end] + "</svg>"
    return subprocess.run(["rsvg-convert"], input=svg.encode(), capture_output=True, check=True).stdout


def pil_to_qimage(im):
    buf = io.BytesIO(); im.save(buf, "PNG")
    q = QImage(); q.loadFromData(buf.getvalue(), "PNG")
    return q.convertToFormat(QImage.Format_ARGB32_Premultiplied)


bg_pil = Image.open(io.BytesIO(scene_png())).convert("RGB")
blur_pil = ImageEnhance.Color(bg_pil.filter(ImageFilter.GaussianBlur(14))).enhance(1.3)
BG, BLUR = pil_to_qimage(bg_pil), pil_to_qimage(blur_pil)

img = QImage(W, H, QImage.Format_ARGB32_Premultiplied)
p = QPainter(img)
p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform | QPainter.TextAntialiasing)
p.drawImage(0, 0, BG)


def glass_backdrop(path):
    """KWin blur: draw the blurred wallpaper inside `path` (skipped when reduced)."""
    if REDUCED:
        return
    p.save(); p.setClipPath(path); p.drawImage(0, 0, BLUR); p.restore()


def rounded(rect, r):
    path = QPainterPath(); path.addRoundedRect(rect, r, r); return path


def text(x, y, s, size=10, weight=QFont.Normal, color="#FFFFFF", shadow="#02223D", align=Qt.AlignLeft | Qt.AlignVCenter, w=400, h=20):
    f = QFont("Open Sans"); f.setPixelSize(int(size * 1.4)); f.setWeight(weight); p.setFont(f)
    if shadow:
        p.setPen(QColor(shadow)); c = QColor(shadow); c.setAlphaF(0.55); p.setPen(c)
        p.drawText(QRectF(x, y + 1, w, h), align, s)
    p.setPen(QColor(color)); p.drawText(QRectF(x, y, w, h), align, s)


def icon(path, x, y, size):
    if str(path).endswith(".png"):
        size = int(size)
        p.drawImage(QPointF(x, y), pil_to_qimage(resample(Image.open(path).convert("RGBA"), size)))
        return
    r = load(path); r.render(p, QRectF(x, y, size, size))


# ---------------------------------------------------------------- windows ---
DECO = load(AUR / "decoration.svg")
rc = dict(l.split("=", 1) for l in (AUR / f"{AUR_NAME}rc").read_text().splitlines() if "=" in l)
PADL, PADT, PADR, PADB = (int(rc[k]) for k in ("PaddingLeft", "PaddingTop", "PaddingRight", "PaddingBottom"))
BL, BR, BB = int(rc["BorderLeft"]), int(rc["BorderRight"]), int(rc["BorderBottom"])
TE_T, TH, TE_B = int(rc["TitleEdgeTop"]), int(rc["TitleHeight"]), int(rc["TitleEdgeBottom"])
TITLEBAR = TE_T + TH + TE_B


def window(cx, cy, cw, ch, title, active=True, client=None):
    """cx,cy,cw,ch = client rect. Returns nothing; paints decoration around it."""
    fx, fy = cx - BL, cy - TITLEBAR                # frame rect
    fw, fh = cw + BL + BR, ch + TITLEBAR + BB
    outer = QRectF(fx - PADL, fy - PADT, fw + PADL + PADR, fh + PADT + PADB)
    glass_backdrop(rounded(QRectF(fx, fy, fw, fh), 8))
    Frame(DECO, "decoration" if active else "decoration-inactive").paint(p, outer)
    if client:
        p.drawImage(QRectF(cx, cy, cw, ch), client)
    else:
        p.fillRect(QRectF(cx, cy, cw, ch), QColor("#EEF7FC"))
    # caption buttons, right to left: close, maximize, minimize
    x = fx + fw - int(rc["TitleEdgeRight"])
    for kind, bw in (("close", int(rc["ButtonWidthClose"])), ("maximize", int(rc["ButtonWidthMaximizeRestore"])),
                     ("minimize", int(rc["ButtonWidthMinimize"]))):
        x -= bw
        state = ("hover-center" if (active and kind == "close" and HOVER_CLOSE) else
                 "active-center" if active else "inactive-center")
        load(AUR / f"{kind}.svg").render(p, state, QRectF(x, fy + TE_T, bw, int(rc["ButtonHeight"])))
        x -= int(rc["ButtonSpacing"])
    # window icon + title (Aurorae draws the text with a 1px white shadow)
    icon(app_icon("systemsettings" if active else "folder"), fx + int(rc["TitleEdgeLeft"]) + 2, fy + TE_T + 2, 18)
    tc = rc["ActiveTextColor" if active else "InactiveTextColor"].split(",")
    text(fx + 34, fy + TE_T, title, size=10, weight=QFont.DemiBold,
         color=QColor(int(tc[0]), int(tc[1]), int(tc[2])).name(), shadow="#FFFFFF", h=TH)


for i, (label, ic) in enumerate((("Home", "user-home"), ("Computer", "computer"), ("Pictures", "folder-pictures"), ("Trash", "user-trash-full"))):
    ix, iy = 28, 28 + i * 104
    icon(app_icon(ic), ix + 12, iy, 56)
    text(ix - 8, iy + 60, label, size=9.5, w=96, h=20, align=Qt.AlignHCenter | Qt.AlignVCenter)

HOVER_CLOSE = False
window(220, 170, 520, 320, "Files — Home", active=False)
client = QImage(CLIENT).convertToFormat(QImage.Format_ARGB32_Premultiplied) if CLIENT else None
cw, ch = (client.width(), client.height()) if client else (700, 480)
HOVER_CLOSE = True
window(W - cw - 120, 130, cw, ch, "ReviveAero widget gallery", active=True, client=client)

# ------------------------------------------------------------------ panel ---
PANEL_H = 48
panel = QRectF(0, H - PANEL_H, W, PANEL_H)
glass_backdrop(rounded(panel, 0))
pb = theme("widgets/panel-background.svgz")
Frame(pb, "shadow").paint(p, QRectF(-10, H - PANEL_H - Frame(pb, "shadow").top, W + 20, PANEL_H + 20), borders=("top",))
Frame(pb).paint(p, panel, borders=("top",))
# orb launcher (Kickoff with the emblem icon), hovered
p.drawImage(QRectF(4, H - PANEL_H - 5, 56, 56), QImage(str(REPO / "packages/reviveaero-plasma-widgets/plasmoids/org.reviveaero.startmenu/contents/images/orb-hover.png")))

TASKS = load(PT / "widgets/tasks.svgz")
tasks = [("focus", "ReviveAero widget gallery", "preferences-system"), ("normal", "Files — Home", "system-file-manager"), ("hover", "Web Browser", "internet-web-browser"), ("minimized", "Konsole", "utilities-terminal"), ("attention", "Updates", "system-software-install")]
x = 68
for state, label, ic in tasks:
    r = QRectF(x, H - PANEL_H + 3, 196, PANEL_H - 6)
    Frame(TASKS, state).paint(p, r)
    icon(app_icon(ic), x + 8, H - PANEL_H + 8, 32)
    text(x + 46, H - PANEL_H + 3, label, size=9.5, w=142, h=PANEL_H - 6)
    if state == "hover":
        hover_task = r
    x += 200

# system tray glyphs + clock
tx = W - 210
p.setPen(QPen(QColor(255, 255, 255, 230), 2))
for i in range(4):
    cx = tx + i * 28
    p.drawEllipse(QPointF(cx, H - PANEL_H / 2), 6, 6)
text(W - 104, H - PANEL_H + 4, "4:36 PM", size=10, weight=QFont.DemiBold, w=90, h=18, align=Qt.AlignRight | Qt.AlignVCenter)
text(W - 104, H - PANEL_H + 21, "Sun, Dec 20", size=8.5, w=90, h=18, align=Qt.AlignRight | Qt.AlignVCenter)

# ----------------------------------------------------------------- popup ----
DLG = theme("dialogs/background.svgz")
pop = QRectF(8, H - PANEL_H - 8 - 430, 400, 430)
sh = Frame(DLG, "shadow")
Frame(DLG, "shadow").paint(p, pop.adjusted(-sh.left, -sh.top, sh.right, sh.bottom))
glass_backdrop(rounded(pop, 6))
Frame(DLG).paint(p, pop)
text(pop.x() + 20, pop.y() + 16, "ReviveAero", size=12, weight=QFont.DemiBold, h=26)
LE = load(PT / "widgets/lineedit.svgz")
Frame(LE, "focus").paint(p, QRectF(pop.x() + 16, pop.y() + 52, pop.width() - 32, 34))
text(pop.x() + 28, pop.y() + 52, "Search…", size=10, color="#C4F3FF", h=34)
VI = load(PT / "widgets/viewitem.svgz")
items = [("Web Browser", "internet-web-browser"), ("Files", "system-file-manager"), ("Konsole", "utilities-terminal"), ("System Settings", "preferences-system"), ("Welcome", "distributor-logo"), ("Discover", "system-software-install"), ("Kate", "accessories-text-editor"), ("Spectacle", "applets-screenshooter")]
for i, (name, ic) in enumerate(items):
    r = QRectF(pop.x() + 12, pop.y() + 100 + i * 38, pop.width() - 24, 36)
    st = {1: "hover", 3: "selected"}.get(i, "normal")
    Frame(VI, st).paint(p, r)
    icon(app_icon(ic), r.x() + 8, r.y() + 3, 30)
    text(r.x() + 46, r.y(), name, size=10, h=36)

# --------------------------------------------------------------- tooltip ----
TT = theme("widgets/tooltip.svgz")
tt = QRectF(hover_task.x() + 10, hover_task.y() - 58, 210, 46)
st_ = Frame(TT, "shadow"); st_.paint(p, tt.adjusted(-st_.left, -st_.top, st_.right, st_.bottom))
glass_backdrop(rounded(tt, 4))
Frame(TT).paint(p, tt)
text(tt.x() + 14, tt.y() + 4, "Web Browser", size=10, weight=QFont.DemiBold, h=20)
text(tt.x() + 14, tt.y() + 22, "Web browser · 2 windows", size=8.5, color="#C4F3FF", h=18)

label = "reduced effects (no blur, opaque set)" if REDUCED else "full effects (blur + contrast)"
text(W - 520, 20, f"Preview rendered from theme files with QtSvg — {label}", size=8.5, color="#FFFFFF", shadow="#0B3657", w=500, align=Qt.AlignRight | Qt.AlignVCenter)
p.end()
img.save(str(OUT))
print("wrote", OUT)
