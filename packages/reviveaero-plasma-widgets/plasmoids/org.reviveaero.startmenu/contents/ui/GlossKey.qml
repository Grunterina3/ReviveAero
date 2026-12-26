// Dark glass key used for the power buttons. GPL-3.0-or-later.
import QtQuick
Item {
    id: k
    property string text
    property bool warm: false
    signal clicked()
    height: 28
    Rectangle {
        anchors.fill: parent; radius: 4; border.color: Qt.rgba(0, .08, .16, .85)
        gradient: Gradient {
            GradientStop { position: 0; color: m.containsMouse ? (k.warm ? "#FFD9C9" : "#E9FAFF") : Qt.rgba(1, 1, 1, .48) }
            GradientStop { position: .48; color: m.containsMouse ? (k.warm ? "#F0825E" : "#7FD2F5") : Qt.rgba(.62, .84, .96, .30) }
            GradientStop { position: .5; color: m.containsMouse ? (k.warm ? "#C93A1C" : "#1F93D2") : Qt.rgba(0, .16, .32, .46) }
            GradientStop { position: 1; color: m.containsMouse ? (k.warm ? "#FF9A6B" : "#79E0FF") : Qt.rgba(.10, .50, .78, .55) }
        }
        Rectangle { anchors { fill: parent; margins: 1 } radius: 3; color: "transparent"; border.color: Qt.rgba(1, 1, 1, .45) }
    }
    Text { anchors.centerIn: parent; text: k.text; color: "white"; style: Text.Raised; styleColor: Qt.rgba(0, .08, .18, .7); font.pixelSize: 13 }
    MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; onClicked: k.clicked() }
}
