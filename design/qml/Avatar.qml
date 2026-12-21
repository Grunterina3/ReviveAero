// Round glass avatar: the user's face picture inside a glossy orb, or the
// ReviveAero emblem when there is none. GPL-3.0-or-later.
import QtQuick
import QtQuick.Effects

Item {
    id: avatar
    property url source
    property real size: 128
    width: size; height: size

    Rectangle {   // aqua halo
        anchors.centerIn: parent
        width: parent.width + 22; height: width; radius: width / 2
        gradient: Gradient {
            GradientStop { position: 0.0; color: Qt.rgba(0.56, 0.90, 1.0, 0.55) }
            GradientStop { position: 1.0; color: Qt.rgba(0.04, 0.62, 0.86, 0.25) }
        }
    }
    Rectangle {
        anchors.fill: parent
        radius: width / 2
        color: "#E8FCFF"
        border.color: "#06305E"
    }
    Image {
        id: face
        anchors { fill: parent; margins: 4 }
        source: avatar.source
        fillMode: Image.PreserveAspectCrop
        sourceSize: Qt.size(width * 2, height * 2)
        visible: false
    }
    Rectangle {
        id: mask
        anchors { fill: parent; margins: 4 }
        radius: width / 2
        visible: false
        layer.enabled: true
    }
    MultiEffect {
        anchors.fill: face
        source: face
        visible: face.status === Image.Ready
        maskEnabled: true
        maskSource: mask
    }
    Image {
        anchors.fill: parent
        source: "emblem.png"
        visible: face.status !== Image.Ready
        smooth: true
        mipmap: true
    }
    Rectangle {   // glass rim and gloss over the picture
        anchors { fill: parent; margins: 2 }
        radius: width / 2
        color: "transparent"
        border.color: Qt.rgba(1, 1, 1, 0.85)
        border.width: 2
    }
    Rectangle {
        x: parent.width * 0.2; y: parent.height * 0.06
        width: parent.width * 0.6; height: parent.height * 0.36; radius: height / 2
        visible: face.status === Image.Ready
        gradient: Gradient {
            GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0.55) }
            GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0.0) }
        }
    }
}
