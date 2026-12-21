"""Minimal re-implementation of KSvg FrameSvg / Aurorae painting with QtSvg,
used only to preview theme files without a running Plasma session.

Run under a Python that has PyQt5 (on Ubuntu: /usr/bin/python3.12).
"""
import gzip, io
from PyQt5.QtSvg import QSvgRenderer
from PyQt5.QtCore import QRectF, QByteArray

SIDES = ("topleft", "top", "topright", "left", "center", "right",
         "bottomleft", "bottom", "bottomright")


def load(path):
    data = open(path, "rb").read()
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    r = QSvgRenderer(QByteArray(data))
    if not r.isValid():
        raise RuntimeError(f"invalid svg: {path}")
    return r


class Frame:
    def __init__(self, renderer, prefix=""):
        self.r = renderer
        self.p = f"{prefix}-" if prefix else ""
        b = lambda s: self.r.boundsOnElement(self.p + s)
        self.left = b("left").width() if self.has("left") else 0
        self.right = b("right").width() if self.has("right") else 0
        self.top = b("top").height() if self.has("top") else 0
        self.bottom = b("bottom").height() if self.has("bottom") else 0

    def has(self, side):
        return self.r.elementExists(self.p + side)

    def paint(self, painter, rect, borders=("top", "bottom", "left", "right")):
        x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
        L = self.left if "left" in borders else 0
        R = self.right if "right" in borders else 0
        T = self.top if "top" in borders else 0
        B = self.bottom if "bottom" in borders else 0
        cells = {
            "topleft": (x, y, L, T), "top": (x + L, y, w - L - R, T), "topright": (x + w - R, y, R, T),
            "left": (x, y + T, L, h - T - B), "center": (x + L, y + T, w - L - R, h - T - B),
            "right": (x + w - R, y + T, R, h - T - B),
            "bottomleft": (x, y + h - B, L, B), "bottom": (x + L, y + h - B, w - L - R, B),
            "bottomright": (x + w - R, y + h - B, R, B),
        }
        for side, (cx, cy, cw, ch) in cells.items():
            if cw <= 0 or ch <= 0 or not self.has(side):
                continue
            self.r.render(painter, self.p + side, QRectF(cx, cy, cw, ch))
