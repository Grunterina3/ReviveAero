#!/usr/bin/env python3
"""Render each slide of the installer slideshow with Qt 6 (PySide6).

usage: slideshow-preview.py SHOW_QML CALAMARES_QML_DIR OUT_PREFIX [W H]
CALAMARES_QML_DIR must contain calamares/slideshow (from Calamares' src/qml/calamares-qt6).
"""
import sys
from PySide6.QtCore import QUrl, QTimer, QSize
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView

show, qmldir, prefix = sys.argv[1:4]
w, h = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (760, 470)
app = QGuiApplication(sys.argv[:1])
view = QQuickView()
view.engine().addImportPath(qmldir)
view.setResizeMode(QQuickView.SizeRootObjectToView)
view.resize(QSize(w, h))
view.setSource(QUrl.fromLocalFile(show))
if view.status() != QQuickView.Ready:
    for e in view.errors():
        print(e.toString())
    sys.exit(1)
view.show()
root = view.rootObject()
n = len([c for c in root.childItems() if c.metaObject().className().startswith("Slide") or "Slide" in c.metaObject().className()])
state = {"i": 0}


def step():
    i = state["i"]
    view.grabWindow().save(f"{prefix}{i + 1}.png")
    state["i"] += 1
    if state["i"] >= n:
        app.quit()
        return
    root.goToNextSlide()
    QTimer.singleShot(900, step)


print("slides:", n)
QTimer.singleShot(1500, step)
app.exec()
