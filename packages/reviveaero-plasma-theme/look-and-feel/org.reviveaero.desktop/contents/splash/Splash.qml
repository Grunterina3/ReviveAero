// ReviveAero login splash: the same picture as the boot splash, so starting
// up reads as one continuous scene. GPL-3.0-or-later.
import QtQuick

Rectangle {
    id: root
    property int stage          // set by ksplashqml: 0 .. 6
    readonly property real size: Math.round(Math.min(width, height) * 0.26)
    readonly property real cy: Math.round(height * 0.42)
    color: "#06305E"

    Image { anchors.fill: parent; source: "images/boot.jpg"; fillMode: Image.PreserveAspectCrop; smooth: true }

    Rectangle {     // a soft column of light drifting across, as during boot
        id: beam
        width: parent.width * 0.45; height: parent.height; opacity: 0.16
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: "transparent" }
            GradientStop { position: 0.5; color: "#C8F5FF" }
            GradientStop { position: 1; color: "transparent" }
        }
        NumberAnimation on x { from: -root.width * 0.45; to: root.width; duration: 7000; loops: Animation.Infinite }
    }

    Image {
        id: orb
        width: root.size; height: root.size
        x: (root.width - width) / 2; y: root.cy - height / 2
        source: "images/emblem.png"; mipmap: true; smooth: true
        SequentialAnimation on opacity {
            loops: Animation.Infinite
            NumberAnimation { to: 0.86; duration: 1100; easing.type: Easing.InOutSine }
            NumberAnimation { to: 1.0; duration: 1100; easing.type: Easing.InOutSine }
        }
    }
    Rectangle {     // progress line
        x: (root.width - width) / 2; y: root.cy + root.size * 0.78
        width: root.size * 1.4; height: 4; radius: 2; color: Qt.rgba(0.91, 0.99, 1, 0.24)
        Rectangle {
            height: parent.height; radius: 2
            width: parent.width * Math.min(1, root.stage / 6)
            gradient: Gradient { GradientStop { position: 0; color: "#E8FCFF" } GradientStop { position: 1; color: "#52D4FA" } }
            Behavior on width { NumberAnimation { duration: 400; easing.type: Easing.OutCubic } }
        }
    }
}
