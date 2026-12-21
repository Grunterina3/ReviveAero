// Glossy pill button: "accent" (aqua), "lime" or "plain" (white glass). GPL-3.0-or-later.
import QtQuick

Item {
    id: b
    property string text
    property string kind: "plain"
    property real scaleUnit: 1
    signal clicked()
    implicitWidth: Math.max(120 * scaleUnit, label.implicitWidth + 44 * scaleUnit)
    implicitHeight: 40 * scaleUnit
    activeFocusOnTab: true
    Keys.onReturnPressed: clicked()
    Keys.onSpacePressed: clicked()

    readonly property bool hot: ma.containsMouse || activeFocus
    readonly property var pal: ({
        accent: ["#BDF0FF", "#52D4FA", "#0A9FDB", "#3CC6F5", "#08649A", "#03294A"],
        lime:   ["#F3FFD6", "#C6F26A", "#7CC41A", "#A6E22E", "#3F7410", "#1F3D08"],
        plain:  ["#FFFFFF", "#EAF8FF", "#CDEEFC", "#E6F7FF", "#5E86A3", "#0E2233"] })[kind]

    Rectangle {   // glow
        anchors.fill: parent; anchors.margins: -4; radius: height / 2
        color: kind === "lime" ? Qt.rgba(0.78, 0.95, 0.42, 0.45) : Qt.rgba(0.32, 0.83, 0.98, 0.45)
        opacity: b.hot ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 140 } }
    }
    Rectangle {
        anchors.fill: parent
        radius: height / 2
        border.color: b.pal[4]
        scale: ma.pressed ? 0.97 : 1
        gradient: Gradient {
            GradientStop { position: 0.0; color: b.pal[0] }
            GradientStop { position: 0.48; color: Qt.lighter(b.pal[1], b.hot ? 1.08 : 1) }
            GradientStop { position: 0.52; color: b.pal[2] }
            GradientStop { position: 1.0; color: b.pal[3] }
        }
        Rectangle { anchors { fill: parent; margins: 1 } radius: height / 2; color: "transparent"; border.color: Qt.rgba(1, 1, 1, 0.6) }
        Rectangle { x: 3; y: 2; width: parent.width - 6; height: parent.height * 0.45; radius: height / 2; color: Qt.rgba(1, 1, 1, 0.38) }
        Text {
            id: label
            anchors.centerIn: parent
            text: b.text
            color: b.pal[5]
            font { family: "Open Sans"; pixelSize: 15 * b.scaleUnit; weight: Font.DemiBold }
        }
    }
    MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: b.clicked() }
}
