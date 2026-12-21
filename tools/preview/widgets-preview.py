#!/usr/bin/env python3
"""Preview the ReviveAero desktop widgets and the bubbles lock screen in Qt 6.

usage: widgets-preview.py REPO WALLPAPER.png LOCK_WALLPAPER.png OUTDIR
Loads the widgets' real visual QML (the parts without Plasma imports) over
the wallpaper, inside frosted deep-aqua cards that stand in for the Plasma
theme's widget background, with sample weather and sensor data.
"""
import json, sys, pathlib, tempfile
from PySide6.QtCore import QUrl, QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtQuick import QQuickView

repo, wp, lockwp, outdir = (pathlib.Path(a).resolve() for a in sys.argv[1:5])
P = repo / "packages/reviveaero-plasma-widgets"
GLASS = repo / "design/qml"
app = QGuiApplication(sys.argv[:1])

sample = {
    "current": {"temperature_2m": 21.4, "weather_code": 2, "is_day": 1, "relative_humidity_2m": 58, "wind_speed_10m": 12},
    "daily": {"time": ["2026-12-20", "2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24"],
              "weather_code": [2, 0, 61, 95, 3], "temperature_2m_max": [22, 24, 18, 17, 19],
              "temperature_2m_min": [13, 14, 12, 11, 12]},
}

desktop = f"""
import QtQuick
import "file://{GLASS}"
import "file://{P}/plasmoids/org.reviveaero.glassclock/contents/ui" as ClockUi
import "file://{P}/plasmoids/org.reviveaero.glasscalendar/contents/ui" as CalUi
import "file://{P}/plasmoids/org.reviveaero.glassweather/contents/ui" as WxUi
import "file://{P}/plasmoids/org.reviveaero.glassmonitor/contents/ui" as MonUi
Item {{
    width: 1600; height: 1000
    Item {{ id: scene; anchors.fill: parent
        Image {{ anchors.fill: parent; source: "file://{wp}"; fillMode: Image.PreserveAspectCrop }} }}
    component Card: GlassPanel {{ backdrop: scene; radius: 12; tint: Qt.rgba(0.03, 0.27, 0.45, 0.55) }}

    ClockUi.ClockFace {{ x: 1290; y: 60; width: 240; height: 285; now: new Date(2026, 11, 20, 10, 9, 36) }}
    Card {{ x: 1240; y: 380; width: 320; height: 320
        CalUi.MonthView {{ anchors.fill: parent; anchors.margins: 14; today: new Date(2026, 11, 20) }} }}
    Card {{ x: 880; y: 60; width: 340; height: 250
        WxUi.WeatherView {{ anchors.fill: parent; anchors.margins: 10; place: "Carlsbad"; weather: {json.dumps(sample)} }} }}
    Card {{ x: 840; y: 740; width: 400; height: 170
        Row {{ anchors.fill: parent; anchors.margins: 12; spacing: 4
            MonUi.Gauge {{ width: (parent.width - 8) / 3; height: parent.height; label: "CPU"; value: 37 }}
            MonUi.Gauge {{ width: (parent.width - 8) / 3; height: parent.height; label: "Memory"; value: 62; detail: "4.9 GiB" }}
            MonUi.Gauge {{ width: (parent.width - 8) / 3; height: parent.height; label: "Disk"; value: 81 }} }} }}
    Card {{ x: 880; y: 340; width: 340; height: 250
        WxUi.WeatherView {{ anchors.fill: parent; anchors.margins: 10 }} }}
}}
"""

lock = f"""
import QtQuick
import "file://{P}/wallpapers/org.reviveaero.bubbles/contents/ui"
Item {{
    width: 1600; height: 1000
    Image {{ anchors.fill: parent; source: "file://{lockwp}"; fillMode: Image.PreserveAspectCrop }}
    BubbleField {{ anchors.fill: parent; count: 26 }}
    Column {{ anchors.centerIn: parent; anchors.verticalCenterOffset: -160
        Text {{ anchors.horizontalCenter: parent.horizontalCenter; text: "10:09"; color: "white"
               style: Text.Raised; styleColor: "#40000000"
               font {{ family: "Open Sans"; pixelSize: 96; weight: Font.Light }} }}
        Text {{ anchors.horizontalCenter: parent.horizontalCenter; text: "Sunday, December 20"; color: "white"
               style: Text.Raised; styleColor: "#40000000"
               font {{ family: "Open Sans"; pixelSize: 24 }} }} }}
}}
"""

tmp = pathlib.Path(tempfile.mkdtemp())
jobs = [("desktop-widgets.png", desktop, 1500), ("lockscreen-bubbles.png", lock, 2500)]


def run(i=0):
    if i >= len(jobs):
        app.quit(); return
    name, qml, delay = jobs[i]
    f = tmp / f"scene{i}.qml"; f.write_text(qml)
    v = QQuickView(); v.setSource(QUrl.fromLocalFile(str(f)))
    for e in v.errors():
        print("QML:", e.toString())
    v.show()
    def grab():
        v.grabWindow().save(str(outdir / name)); print("wrote", outdir / name); v.close(); run(i + 1)
    QTimer.singleShot(delay, grab)
    run.views = getattr(run, "views", []) + [v]


QTimer.singleShot(0, run)
app.exec()
