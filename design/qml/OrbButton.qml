// Round glossy glass button with a white glyph. GPL-3.0-or-later.
import QtQuick

Item {
    id: btn
    property url icon
    property string tooltip
    property color base: "#1FA8E6"
    property color light: "#C9F6FF"
    property color dark: "#0A5E9E"
    property real size: 44
    signal clicked()

    width: size; height: size
    activeFocusOnTab: true
    Keys.onReturnPressed: clicked()
    Keys.onSpacePressed: clicked()

    readonly property bool hot: mouse.containsMouse || btn.activeFocus

    // hover glow
    Rectangle {
        anchors.centerIn: parent
        width: parent.width + 12; height: width; radius: width / 2
        color: btn.light
        opacity: btn.hot ? 0.45 : 0.0
        Behavior on opacity { NumberAnimation { duration: 160 } }
    }
    Rectangle {
        id: body
        anchors.fill: parent
        radius: width / 2
        border.color: btn.dark
        border.width: 1
        gradient: Gradient {
            GradientStop { position: 0.0; color: btn.light }
            GradientStop { position: 0.48; color: Qt.lighter(btn.base, btn.hot ? 1.18 : 1.0) }
            GradientStop { position: 0.52; color: btn.dark }
            GradientStop { position: 1.0; color: Qt.lighter(btn.base, 1.1) }
        }
        scale: mouse.pressed ? 0.94 : 1.0
        Behavior on scale { NumberAnimation { duration: 90 } }
        Rectangle {   // inner white rim
            anchors { fill: parent; margins: 1 }
            radius: width / 2
            color: "transparent"
            border.color: Qt.rgba(1, 1, 1, 0.6)
        }
        Rectangle {   // gloss cap
            x: parent.width * 0.16; y: parent.height * 0.06
            width: parent.width * 0.68; height: parent.height * 0.42
            radius: height / 2
            gradient: Gradient {
                GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0.85) }
                GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0.05) }
            }
        }
        Image {
            anchors.centerIn: parent
            source: btn.icon
            width: parent.width * 0.5; height: width
            sourceSize: Qt.size(width * 2, height * 2)
            smooth: true
        }
    }
    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: btn.clicked()
    }
}
