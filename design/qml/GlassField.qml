// Glossy white text field with an aqua focus glow. GPL-3.0-or-later.
import QtQuick

FocusScope {
    id: field
    property alias text: input.text
    property alias echoMode: input.echoMode
    property string placeholder
    property bool error: false
    signal accepted()
    height: 44

    Rectangle {   // focus glow
        anchors { fill: parent; margins: -4 }
        radius: 12
        color: "transparent"
        border.width: 4
        border.color: field.error ? Qt.rgba(0.90, 0.28, 0.30, 0.55) : Qt.rgba(0.32, 0.83, 0.98, 0.55)
        opacity: input.activeFocus || field.error ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 150 } }
    }
    Rectangle {
        anchors.fill: parent
        radius: 9
        color: "white"
        border.width: 1
        border.color: field.error ? "#E5484D" : (input.activeFocus ? "#1FBDF0" : "#7F9DB3")
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#EEF6FA" }
            GradientStop { position: 0.18; color: "#FFFFFF" }
            GradientStop { position: 1.0; color: "#FFFFFF" }
        }
    }
    TextInput {
        id: input
        anchors { fill: parent; leftMargin: 14; rightMargin: 14 }
        verticalAlignment: TextInput.AlignVCenter
        font.family: "Open Sans"; font.pixelSize: 16
        color: "#0E2233"
        passwordCharacter: "\u25CF"
        selectionColor: "#1FB0E8"
        selectedTextColor: "white"
        clip: true
        focus: true
        onAccepted: field.accepted()
    }
    Text {
        anchors { fill: input }
        verticalAlignment: Text.AlignVCenter
        text: field.placeholder
        font: input.font
        color: "#7F9DB3"
        visible: input.text.length === 0
    }
}
