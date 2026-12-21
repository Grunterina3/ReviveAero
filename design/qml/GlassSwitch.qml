// Aqua glass on/off switch. GPL-3.0-or-later.
import QtQuick

Item {
    id: s
    property bool checked
    property real scaleUnit: 1
    signal toggled(bool checked)
    implicitWidth: 56 * scaleUnit; implicitHeight: 28 * scaleUnit
    activeFocusOnTab: true
    Keys.onSpacePressed: { checked = !checked; toggled(checked) }
    Rectangle {
        anchors.fill: parent; radius: height / 2
        border.color: s.checked ? "#08649A" : "#7F9DB3"
        gradient: Gradient {
            GradientStop { position: 0.0; color: s.checked ? "#BDF0FF" : "#D8ECF6" }
            GradientStop { position: 0.48; color: s.checked ? "#52D4FA" : "#E6F2F8" }
            GradientStop { position: 0.52; color: s.checked ? "#0A9FDB" : "#EEF6FA" }
            GradientStop { position: 1.0; color: s.checked ? "#3CC6F5" : "#F2FAFE" }
        }
    }
    Rectangle {
        width: parent.height - 4; height: width; radius: width / 2
        y: 2; x: s.checked ? parent.width - width - 2 : 2
        Behavior on x { NumberAnimation { duration: 140; easing.type: Easing.OutCubic } }
        border.color: "#5E86A3"
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#FFFFFF" }
            GradientStop { position: 1.0; color: "#D6EEF9" }
        }
    }
    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: { s.checked = !s.checked; s.toggled(s.checked) } }
}
