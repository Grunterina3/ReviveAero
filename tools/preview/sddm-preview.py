#!/usr/bin/env python3
"""Render the ReviveAero SDDM theme with stand-ins for SDDM's QML objects.

usage: sddm-preview.py THEME_DIR BACKGROUND OUT.png [--fail] [--size WxH]
Runs the real Main.qml in Qt 6 (PySide6) under the current display.
--fail triggers a failed login so the error state can be checked.
"""
import sys, pathlib
from PySide6.QtCore import QObject, Property, Signal, Slot, QUrl, QTimer, Qt
from PySide6.QtGui import QGuiApplication, QStandardItemModel, QStandardItem
from PySide6.QtQml import QQmlPropertyMap
from PySide6.QtQuick import QQuickView

theme, bg, out = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
args = sys.argv[4:]
size = tuple(int(v) for v in args[args.index("--size") + 1].split("x")) if "--size" in args else (1600, 1000)
app = QGuiApplication(sys.argv[:1])


class Sddm(QObject):
    loginFailed = Signal()
    loginSucceeded = Signal()
    def __init__(self): super().__init__(); self.calls = []
    @Property(bool, constant=True)
    def canPowerOff(self): return True
    @Property(bool, constant=True)
    def canReboot(self): return True
    @Property(bool, constant=True)
    def canSuspend(self): return True
    @Property(str, constant=True)
    def hostName(self): return "reviveaero"
    @Slot(str, str, int)
    def login(self, user, password, session):
        self.calls.append((user, password, session)); self.loginFailed.emit()
    @Slot()
    def powerOff(self): pass
    @Slot()
    def reboot(self): pass
    @Slot()
    def suspend(self): pass


class Model(QStandardItemModel):
    def __init__(self, roles, rows, last):
        super().__init__()
        self._roles = {Qt.UserRole + i + 1: r.encode() for i, r in enumerate(roles)}
        for row in rows:
            it = QStandardItem()
            for i, r in enumerate(roles):
                it.setData(row.get(r, ""), Qt.UserRole + i + 1)
            self.appendRow(it)
        self._last = last
    def roleNames(self): return self._roles
    @Property(int, constant=True)
    def lastIndex(self): return self._last


sddm = Sddm()
users = Model(["name", "realName", "icon", "homeDir"],
              [{"name": "alex", "realName": "Alex Rivera", "icon": "/nonexistent.face.icon"},
               {"name": "guest", "realName": "Guest"}], 0)
sessions = Model(["name", "file"], [{"name": "Plasma (Wayland)"}, {"name": "Plasma (X11)"}], 0)
config = QQmlPropertyMap()
for k, v in {"background": "file://" + bg, "backgroundLarge": "", "blur": "true", "playChime": "false",
             "chime": ""}.items():
    config.insert(k, v)

view = QQuickView()
ctx = view.rootContext()
for name, obj in (("sddm", sddm), ("userModel", users), ("sessionModel", sessions), ("config", config)):
    ctx.setContextProperty(name, obj)
view.setResizeMode(QQuickView.SizeRootObjectToView)
view.setSource(QUrl.fromLocalFile(str(theme / "Main.qml")))
for e in view.errors():
    print("QML:", e.toString())
view.resize(*size)
view.show()

def fail():
    root = view.rootObject()
    root.findChild(QObject, "") if False else None
    sddm.loginFailed.emit()

def shot():
    view.grabWindow().save(out)
    print("wrote", out, "login calls:", sddm.calls)
    app.quit()

if "--fail" in args:
    QTimer.singleShot(1200, fail)
    QTimer.singleShot(1300 + 600, shot)   # after the shake settles
else:
    QTimer.singleShot(1500, shot)
app.exec()
