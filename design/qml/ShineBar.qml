// Aqua progress bar with a moving shine; indeterminate when value < 0.
// The shine stops when `animate` is false (reduced effects). GPL-3.0-or-later.
import QtQuick

Item {
    id: bar
    property real value: 0.5        // 0..1, or < 0 for indeterminate
    property bool animate: true
    implicitHeight: 16; implicitWidth: 300

    Rectangle {
        anchors.fill: parent; radius: height / 2
        border.color: "#7F9DB3"
        gradient: Gradient { GradientStop { position: 0.0; color: "#D8ECF6" } GradientStop { position: 1.0; color: "#F2FAFE" } }
    }
    Item {
        id: fillArea
        x: 2; y: 2; height: parent.height - 4
        width: bar.value < 0 ? parent.width - 4 : Math.max(height, (parent.width - 4) * Math.min(1, bar.value))
        clip: true
        Rectangle {
            anchors.fill: parent; radius: height / 2
            border.color: "#08649A"
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#A6EEFF" }
                GradientStop { position: 0.48; color: "#1FBDF0" }
                GradientStop { position: 0.52; color: "#0681BC" }
                GradientStop { position: 1.0; color: "#2FC7F7" }
            }
        }
        Rectangle { x: 2; y: 1; width: parent.width - 4; height: parent.height * 0.42; radius: height / 2; color: Qt.rgba(1, 1, 1, 0.45) }
        Rectangle {   // the shine
            id: shine
            width: 90; height: parent.height; y: 0
            visible: bar.animate
            gradient: Gradient {
                orientation: Gradient.Horizontal
                GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0) }
                GradientStop { position: 0.5; color: Qt.rgba(1, 1, 1, 0.75) }
                GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0) }
            }
            NumberAnimation on x {
                running: bar.animate
                from: -90; to: fillArea.width + 90
                duration: 2200; loops: Animation.Infinite
            }
        }
    }
}
