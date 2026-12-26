// ReviveAero installer sidebar: sky-lit glass with numbered steps, in place of
// Calamares' flat list. GPL-3.0-or-later.
import QtQuick
import io.calamares.ui 1.0
import io.calamares.core 1.0

Item {
    id: side
    anchors.fill: parent
    clip: true

    Image { anchors.fill: parent; source: "sidebar.jpg"; fillMode: Image.PreserveAspectCrop; smooth: true }
    Rectangle {     // glass edge
        anchors { right: parent.right; top: parent.top; bottom: parent.bottom } width: 2
        gradient: Gradient { GradientStop { position: 0; color: "#E9FAFF" } GradientStop { position: .5; color: "#4FB4E6" } GradientStop { position: 1; color: "#0A3B66" } }
    }
    Image {
        id: logo
        anchors { top: parent.top; topMargin: 18; horizontalCenter: parent.horizontalCenter }
        width: 92; height: 92; source: "logo.png"; mipmap: true; smooth: true
    }
    Column {
        anchors { top: logo.bottom; topMargin: 16; left: parent.left; right: parent.right; leftMargin: 10; rightMargin: 12 }
        spacing: 3
        Repeater {
            model: ViewManager
            Item {
                id: step
                readonly property bool now: index === ViewManager.currentStepIndex
                readonly property bool done: index < ViewManager.currentStepIndex
                width: parent.width; height: 34
                Rectangle {
                    anchors.fill: parent; radius: 5; visible: step.now
                    border.color: "#05294A"
                    gradient: Gradient {
                        GradientStop { position: 0; color: Qt.rgba(1, 1, 1, .74) } GradientStop { position: .49; color: Qt.rgba(1, 1, 1, .36) }
                        GradientStop { position: .5; color: Qt.rgba(.35, .82, 1, .34) } GradientStop { position: 1; color: Qt.rgba(.62, .94, 1, .72) }
                    }
                    Rectangle { anchors { fill: parent; margins: 1 } radius: 4; color: "transparent"; border.color: Qt.rgba(1, 1, 1, .7) }
                }
                Rectangle {     // glossy number, a green tick once done
                    id: dot
                    x: 8; anchors.verticalCenter: parent.verticalCenter; width: 21; height: 21; radius: 11
                    border.color: step.done ? "#285A06" : "#073F75"
                    gradient: Gradient {
                        GradientStop { position: 0; color: step.done ? "#F1FFD0" : "#E6FAFF" }
                        GradientStop { position: .48; color: step.done ? "#A4E03A" : "#5CCBF7" }
                        GradientStop { position: .52; color: step.done ? "#4FA30C" : "#0C7FD0" }
                        GradientStop { position: 1; color: step.done ? "#A4E03A" : "#5CCBF7" }
                    }
                    Text { anchors.centerIn: parent; text: step.done ? "\u2713" : index + 1; color: "white"; style: Text.Raised; styleColor: Qt.rgba(0, .15, .3, .7); font.pixelSize: 12; font.bold: true }
                }
                Text {
                    anchors { left: dot.right; leftMargin: 10; right: parent.right; verticalCenter: parent.verticalCenter }
                    text: display; elide: Text.ElideRight
                    color: step.now ? "#042A49" : "white"
                    style: Text.Raised; styleColor: step.now ? Qt.rgba(1, 1, 1, .6) : Qt.rgba(0, .1, .22, .75)
                    font.pixelSize: 15; font.weight: step.now ? Font.DemiBold : Font.Normal
                }
            }
        }
    }
    Text {
        anchors { bottom: parent.bottom; bottomMargin: 12; horizontalCenter: parent.horizontalCenter }
        text: qsTr("About"); color: "white"; style: Text.Raised; styleColor: Qt.rgba(0, .1, .22, .75); font.pixelSize: 12
        opacity: about.containsMouse ? 1 : .75; font.underline: about.containsMouse
        MouseArea { id: about; anchors.fill: parent; hoverEnabled: true; onClicked: debug.about() }
    }
}
