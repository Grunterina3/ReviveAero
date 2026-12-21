#!/usr/bin/python3.12
"""Render a Qt widget gallery with the Kvantum style engine (offscreen).

usage: kvantum-gallery.py THEME OUT.png
Requires the theme in ~/.config/Kvantum/THEME and qt5-style-kvantum installed.
Hover/pressed states can't be produced offscreen; those are shown by forcing
the widgets' states where Qt allows it (checked, selected, focus, disabled).
"""
import os, sys, pathlib
theme, out = sys.argv[1], sys.argv[2]
cfg = pathlib.Path.home() / ".config/Kvantum/kvantum.kvconfig"
cfg.parent.mkdir(parents=True, exist_ok=True)
cfg.write_text(f"[General]\ntheme={theme}\n")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QPushButton,
    QCheckBox, QRadioButton, QComboBox, QLineEdit, QSpinBox, QSlider, QProgressBar, QTabWidget,
    QTreeWidget, QTreeWidgetItem, QGroupBox, QLabel, QMenuBar, QToolBar, QMainWindow, QAction, QMenu,
    QStyleFactory)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

app = QApplication(sys.argv)
assert "kvantum" in [s.lower() for s in QStyleFactory.keys()], QStyleFactory.keys()
app.setStyle("kvantum")
f = QFont("Open Sans"); f.setPointSizeF(10); app.setFont(f)

win = QMainWindow()
mb = win.menuBar()
for m in ("File", "Edit", "View", "Help"):
    mb.addMenu(m)
tb = QToolBar(); tb.setMovable(False)
for a in ("Back", "Forward", "Refresh"):
    tb.addAction(QAction(a, win))
win.addToolBar(tb)

central = QWidget(); root = QHBoxLayout(central); root.setContentsMargins(12, 12, 12, 12); root.setSpacing(14)
left = QVBoxLayout(); root.addLayout(left, 1)

title = QLabel("Let’s get you set up."); tf = QFont("Open Sans"); tf.setPointSizeF(15); tf.setWeight(QFont.Light)
title.setFont(tf); left.addWidget(title)
row = QHBoxLayout()
b1 = QPushButton("Get started"); b1.setCheckable(True); b1.setChecked(True)
b2 = QPushButton("Later"); b3 = QPushButton("Disabled"); b3.setEnabled(False)
for b in (b1, b2, b3): row.addWidget(b)
left.addLayout(row)

grid = QGridLayout()
grid.addWidget(QLabel("Installing system…"), 0, 0, 1, 2)
pb = QProgressBar(); pb.setValue(64); grid.addWidget(pb, 1, 0, 1, 2)
pb2 = QProgressBar(); pb2.setValue(30); pb2.setTextVisible(False); grid.addWidget(pb2, 2, 0, 1, 2)
sl = QSlider(Qt.Horizontal); sl.setValue(65); grid.addWidget(QLabel("Volume"), 3, 0); grid.addWidget(sl, 3, 1)
le = QLineEdit(); le.setPlaceholderText("Search files…"); grid.addWidget(QLabel("Search"), 4, 0); grid.addWidget(le, 4, 1)
cb = QComboBox(); cb.addItems(["Bubbles", "Green hills", "Aurora"]); grid.addWidget(QLabel("Wallpaper"), 5, 0); grid.addWidget(cb, 5, 1)
sp = QSpinBox(); sp.setValue(42); grid.addWidget(QLabel("Size"), 6, 0); grid.addWidget(sp, 6, 1)
left.addLayout(grid)

gb = QGroupBox("Effects"); gl = QGridLayout(gb)
c1 = QCheckBox("Glass effects"); c1.setChecked(True)
c2 = QCheckBox("Play startup chime"); c2.setChecked(True)
c3 = QCheckBox("Partially"); c3.setTristate(True); c3.setCheckState(Qt.PartiallyChecked)
c4 = QCheckBox("Disabled"); c4.setEnabled(False)
r1 = QRadioButton("Full"); r1.setChecked(True); r2 = QRadioButton("Reduced")
for i, w in enumerate((c1, c2, c3, c4)): gl.addWidget(w, i // 2, i % 2)
gl.addWidget(r1, 2, 0); gl.addWidget(r2, 2, 1)
left.addWidget(gb)
left.addStretch(1)

tabs = QTabWidget(); root.addWidget(tabs, 1)
tree = QTreeWidget(); tree.setHeaderLabels(["Name", "Size", "Kind"]); tree.setRootIsDecorated(False)
for i, (n, s, k) in enumerate([("Documents", "—", "Folder"), ("Music", "—", "Folder"), ("Pictures", "—", "Folder"),
                               ("aurora.png", "2.4 MB", "Image"), ("bubbles.png", "1.9 MB", "Image"),
                               ("notes.txt", "4 KB", "Text"), ("setup.sh", "1 KB", "Script"),
                               ("hills.png", "3.1 MB", "Image"), ("fish.png", "2.2 MB", "Image"),
                               ("chime.ogg", "88 KB", "Audio"), ("readme.md", "2 KB", "Text"),
                               ("droplet.svg", "12 KB", "Image"), ("budget.ods", "40 KB", "Spreadsheet")]):
    it = QTreeWidgetItem([n, s, k]); tree.addTopLevelItem(it)
    if i == 3: it.setSelected(True)
tree.setColumnWidth(0, 150)
tabs.addTab(tree, "Files"); tabs.addTab(QWidget(), "Recent"); tabs.addTab(QWidget(), "Network")

win.setCentralWidget(central)
win.resize(760, 470)
win.show()
app.processEvents()
le.setFocus(); app.processEvents()
win.grab().save(out)
print("wrote", out)
