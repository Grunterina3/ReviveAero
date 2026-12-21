// Glossy weather icon drawn from shapes. kind: clear, partly, cloudy, fog,
// rain, snow, storm. Plain QtQuick. GPL-3.0-or-later.
import QtQuick

Item {
    id: icon
    property string kind: "clear"
    property bool night: false
    implicitWidth: 64; implicitHeight: 64
    readonly property real s: Math.min(width, height)
    readonly property bool hasSun: kind === "clear" || kind === "partly"
    readonly property bool hasCloud: kind !== "clear"

    // sun or moon orb
    Item {
        visible: icon.hasSun
        width: icon.s * (icon.kind === "clear" ? 0.78 : 0.56); height: width
        x: icon.kind === "clear" ? (icon.width - width) / 2 : icon.s * 0.06
        y: icon.kind === "clear" ? (icon.height - height) / 2 : icon.s * 0.06
        Rectangle {   // glow
            anchors.centerIn: parent
            width: parent.width * 1.3; height: width; radius: width / 2
            color: icon.night ? Qt.rgba(0.75, 0.85, 1, 0.25) : Qt.rgba(1, 0.86, 0.35, 0.35)
        }
        Rectangle {
            anchors.fill: parent; radius: width / 2
            border.color: icon.night ? "#5E7A8E" : "#C77D06"
            gradient: Gradient {
                GradientStop { position: 0.0; color: icon.night ? "#FFFFFF" : "#FFF6C4" }
                GradientStop { position: 0.55; color: icon.night ? "#D6E4EE" : "#FFC93A" }
                GradientStop { position: 1.0; color: icon.night ? "#9DB3C4" : "#F29A12" }
            }
        }
        Rectangle { visible: icon.night; color: Qt.rgba(0.6, 0.7, 0.8, 0.5)
                    x: parent.width * 0.55; y: parent.height * 0.5; width: parent.width * 0.16; height: width; radius: width / 2 }
        Rectangle {
            x: parent.width * 0.18; y: parent.height * 0.08; width: parent.width * 0.64; height: parent.height * 0.4
            radius: height / 2
            gradient: Gradient {
                GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0.85) }
                GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0.0) }
            }
        }
    }

    // cloud: three overlapping glossy puffs and a flat base
    Item {
        id: cloud
        visible: icon.hasCloud
        width: icon.s * 0.86; height: icon.s * 0.5
        x: (icon.width - width) / 2 + (icon.kind === "partly" ? icon.s * 0.06 : 0)
        y: icon.s * (icon.kind === "rain" || icon.kind === "snow" || icon.kind === "storm" ? 0.18 : 0.30)
        readonly property color topColor: icon.kind === "storm" ? "#C9D5DE" : (icon.kind === "rain" ? "#E6EEF2" : "#FFFFFF")
        readonly property color bottomColor: icon.kind === "storm" ? "#5E7A8E" : (icon.kind === "rain" ? "#9DB3C4" : "#C4DDEB")
        component Puff: Rectangle {
            radius: width / 2; height: width
            border.color: Qt.rgba(0.2, 0.33, 0.43, 0.6)
            gradient: Gradient {
                GradientStop { position: 0.0; color: cloud.topColor }
                GradientStop { position: 1.0; color: cloud.bottomColor }
            }
        }
        Puff { x: 0; y: cloud.height * 0.36; width: cloud.width * 0.42 }
        Puff { x: cloud.width * 0.22; y: 0; width: cloud.width * 0.52 }
        Puff { x: cloud.width * 0.55; y: cloud.height * 0.24; width: cloud.width * 0.45 }
        Rectangle {
            x: cloud.width * 0.1; y: cloud.height * 0.6; width: cloud.width * 0.8; height: cloud.height * 0.4
            color: cloud.bottomColor; radius: height / 3
        }
        Rectangle {
            x: cloud.width * 0.28; y: cloud.height * 0.05; width: cloud.width * 0.36; height: cloud.height * 0.25
            radius: height / 2; color: Qt.rgba(1, 1, 1, 0.75)
        }
    }

    // precipitation
    Repeater {
        model: icon.kind === "rain" || icon.kind === "storm" ? 3 : 0
        Rectangle {
            x: icon.s * (0.28 + index * 0.18); y: icon.s * 0.68
            width: icon.s * 0.07; height: icon.s * 0.17; radius: width / 2
            rotation: 18
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#C4F3FF" }
                GradientStop { position: 1.0; color: "#0A90D0" }
            }
        }
    }
    Repeater {
        model: icon.kind === "snow" ? 3 : 0
        Rectangle {
            x: icon.s * (0.26 + index * 0.18); y: icon.s * (0.70 + (index % 2) * 0.08)
            width: icon.s * 0.10; height: width; radius: width / 2
            color: "white"; border.color: "#7F9DB3"
        }
    }
    Canvas {   // lightning bolt
        visible: icon.kind === "storm"
        anchors.fill: parent
        onPaint: {
            var c = getContext("2d"); c.reset()
            var s = icon.s
            c.fillStyle = "#FFD23A"; c.strokeStyle = "#B87708"; c.lineWidth = 1
            c.beginPath()
            c.moveTo(s * 0.52, s * 0.56); c.lineTo(s * 0.40, s * 0.78); c.lineTo(s * 0.50, s * 0.78)
            c.lineTo(s * 0.44, s * 0.96); c.lineTo(s * 0.64, s * 0.70); c.lineTo(s * 0.54, s * 0.70); c.lineTo(s * 0.62, s * 0.56)
            c.closePath(); c.fill(); c.stroke()
        }
    }
    Repeater {   // fog bands
        model: icon.kind === "fog" ? 2 : 0
        Rectangle {
            x: icon.s * (0.12 + index * 0.08); y: icon.s * (0.74 + index * 0.1)
            width: icon.s * 0.7; height: icon.s * 0.06; radius: height / 2
            color: Qt.rgba(1, 1, 1, 0.85)
        }
    }
}
