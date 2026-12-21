// Glossy glass-orb analog clock. Plain QtQuick (no Plasma imports) so it can
// be previewed outside Plasma. GPL-3.0-or-later.
import QtQuick

Item {
    id: face
    property date now: new Date()
    property bool showSeconds: true
    property bool showDigital: true
    property bool use24h: false
    readonly property real d: Math.min(width, height - (showDigital ? height * 0.16 : 0))

    Timer {
        interval: face.showSeconds ? 1000 : 15000
        running: true; repeat: true; triggeredOnStart: true
        onTriggered: face.now = new Date()
    }

    Item {
        id: dial
        width: face.d; height: face.d
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top

        // soft drop shadow
        Rectangle {
            anchors.centerIn: parent; anchors.verticalCenterOffset: dial.height * 0.03
            width: parent.width * 0.98; height: width; radius: width / 2
            color: Qt.rgba(0.02, 0.14, 0.25, 0.28)
        }
        // chrome bezel
        Rectangle {
            anchors.fill: parent; radius: width / 2
            border.color: "#4E7590"; border.width: 1
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#FFFFFF" }
                GradientStop { position: 0.5; color: "#B8CCD8" }
                GradientStop { position: 1.0; color: "#EEF6FA" }
            }
        }
        // aqua glass face
        Rectangle {
            anchors.fill: parent; anchors.margins: dial.width * 0.045
            radius: width / 2
            border.color: Qt.rgba(0.03, 0.2, 0.34, 0.6)
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#E8FCFF" }
                GradientStop { position: 0.55; color: "#9EE6FF" }
                GradientStop { position: 1.0; color: "#2FB8EC" }
            }
        }
        // hour ticks
        Repeater {
            model: 60
            Item {
                anchors.fill: dial
                rotation: index * 6
                Rectangle {
                    readonly property bool major: index % 5 === 0
                    width: major ? dial.width * 0.022 : dial.width * 0.008
                    height: major ? dial.width * 0.075 : dial.width * 0.035
                    radius: width / 2
                    color: major ? "#0B3657" : Qt.rgba(0.04, 0.21, 0.34, 0.55)
                    anchors.horizontalCenter: parent.horizontalCenter
                    y: dial.width * 0.085
                }
            }
        }
        // hands
        component Hand: Item {
            property real angle
            property real len
            property real thick
            property color tip: "#0B3657"
            property color base: "#0B3657"
            anchors.fill: dial
            rotation: angle
            Rectangle {
                width: thick; height: dial.width * len
                radius: thick / 2
                anchors.horizontalCenter: parent.horizontalCenter
                y: dial.height / 2 - height + thick
                antialiasing: true
                gradient: Gradient {
                    GradientStop { position: 0.0; color: tip }
                    GradientStop { position: 1.0; color: base }
                }
            }
        }
        Hand { angle: (face.now.getHours() % 12 + face.now.getMinutes() / 60) * 30; len: 0.26; thick: dial.width * 0.045 }
        Hand { angle: (face.now.getMinutes() + face.now.getSeconds() / 60) * 6; len: 0.37; thick: dial.width * 0.032 }
        Hand { visible: face.showSeconds; angle: face.now.getSeconds() * 6; len: 0.40; thick: dial.width * 0.012
               tip: "#E5484D"; base: "#B8262B" }
        // centre cap: little aqua orb
        Rectangle {
            anchors.centerIn: parent
            width: dial.width * 0.085; height: width; radius: width / 2
            border.color: "#06305E"
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#C9F6FF" }
                GradientStop { position: 0.5; color: "#1FA8E6" }
                GradientStop { position: 1.0; color: "#0A5E9E" }
            }
        }
        // glass gloss over everything
        Rectangle {
            x: dial.width * 0.15; y: dial.height * 0.07
            width: dial.width * 0.70; height: dial.height * 0.42
            radius: height / 2
            gradient: Gradient {
                GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0.75) }
                GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0.0) }
            }
        }
    }

    Text {
        visible: face.showDigital
        anchors { horizontalCenter: parent.horizontalCenter; top: dial.bottom; topMargin: face.d * 0.04 }
        text: Qt.formatTime(face.now, face.use24h ? "HH:mm" : "h:mm AP")
        font { family: "Open Sans"; pixelSize: Math.max(12, face.d * 0.11); weight: Font.DemiBold }
        color: "white"
        style: Text.Raised; styleColor: Qt.rgba(0.02, 0.15, 0.3, 0.6)
    }
}
