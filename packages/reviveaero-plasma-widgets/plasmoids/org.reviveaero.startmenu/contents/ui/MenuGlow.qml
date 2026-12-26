// Pale aqua selection with a crisp rim, for white menus. GPL-3.0-or-later.
import QtQuick
Rectangle {
    property bool strong: false
    radius: 3
    border.color: strong ? "#7CC3EA" : "#C2DDED"
    gradient: Gradient {
        GradientStop { position: 0; color: strong ? "#F3FBFF" : "#FAFDFF" }
        GradientStop { position: .49; color: strong ? "#DDF2FD" : "#F0F8FD" }
        GradientStop { position: .5; color: strong ? "#C6E9FB" : "#E6F3FB" }
        GradientStop { position: 1; color: strong ? "#DDF4FF" : "#F1F9FE" }
    }
    Rectangle { anchors { fill: parent; margins: 1 } radius: 2; color: "transparent"; border.color: Qt.rgba(1, 1, 1, .85) }
}
