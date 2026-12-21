#!/usr/bin/python3.12
"""Contact sheet of an icon theme rendered with QtSvg (as KDE does).
usage: icon-sheet.py THEME_DIR OUT.png"""
import sys, pathlib
from PyQt5.QtWidgets import QApplication
from PyQt5.QtSvg import QSvgRenderer
from PyQt5.QtGui import QImage, QPainter, QColor, QFont, QLinearGradient
from PyQt5.QtCore import QRectF, Qt
app = QApplication(["x"])
root = pathlib.Path(sys.argv[1])
files = []
for ctx in ("places", "mimetypes", "apps", "devices"):
    files += sorted((root / "scalable" / ctx).glob("*.svg"))
seen, uniq = set(), []
for f in files:
    k = f.read_bytes()
    if k in seen: continue
    seen.add(k); uniq.append(f)
cols, cw, ch = 8, 150, 128
rows = (len(uniq) + cols - 1) // cols
img = QImage(cols * cw, rows * ch, QImage.Format_ARGB32)
p = QPainter(img); p.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform | QPainter.TextAntialiasing)
g = QLinearGradient(0, 0, 0, img.height()); g.setColorAt(0, QColor("#EEF7FC")); g.setColorAt(1, QColor("#D2ECF9"))
p.fillRect(img.rect(), g)
f = QFont("Open Sans"); f.setPixelSize(10); p.setFont(f)
for i, path in enumerate(uniq):
    x, y = (i % cols) * cw, (i // cols) * ch
    r = QSvgRenderer(str(path))
    r.render(p, QRectF(x + 12, y + 10, 64, 64))
    r.render(p, QRectF(x + 90, y + 30, 24, 24))
    r.render(p, QRectF(x + 120, y + 34, 16, 16))
    p.setPen(QColor("#2A4459"))
    p.drawText(QRectF(x + 2, y + 80, cw - 4, 40), Qt.AlignHCenter | Qt.TextWordWrap, path.stem)
p.end(); img.save(sys.argv[2]); print("wrote", sys.argv[2], len(uniq), "unique icons")
