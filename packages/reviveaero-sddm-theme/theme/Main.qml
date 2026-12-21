// ReviveAero SDDM theme: a frosted glass login panel over sky and water.
// QML: GPL-3.0-or-later. Artwork: CC-BY-SA-4.0.
//
// SDDM provides: sddm (login/powerOff/reboot/suspend, can* flags, hostName,
// loginFailed signal), userModel, sessionModel and config (theme.conf).
import QtQuick
import QtQml.Models
import "components"

Rectangle {
    id: root
    width: 1600; height: 1000
    color: "#0B4C78"

    readonly property bool useBlur: config.blur !== "false"
    property int userIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    readonly property real u: Math.max(0.75, Math.min(width / 1600, height / 1000))   // UI scale

    // Read model rows through Instantiators: works with SDDM's models without
    // relying on role numbers or invokable roleNames().
    Instantiator {
        id: users
        model: userModel
        delegate: QtObject {
            property string name: model.name || ""
            property string realName: model.realName || ""
            property string icon: model.icon || ""
        }
    }
    Instantiator {
        id: sessions
        model: sessionModel
        delegate: QtObject { property string name: model.name || "" }
    }
    readonly property var currentUser: users.count > 0 ? users.objectAt(Math.min(userIndex, users.count - 1)) : null
    readonly property var currentSession: sessions.count > 0 ? sessions.objectAt(Math.min(sessionIndex, sessions.count - 1)) : null
    Component.onCompleted: password.forceActiveFocus()

    // ---------------------------------------------------------------- scene
    Item {
        id: scene
        anchors.fill: parent
        Image {
            id: wallpaper
            anchors.fill: parent
            source: (root.width > 2400 && config.backgroundLarge) ? config.backgroundLarge : config.background
            fillMode: Image.PreserveAspectCrop
            asynchronous: false
        }
        Rectangle {   // soft vignette so white text stays readable on bright skies
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0.0; color: Qt.rgba(0.02, 0.12, 0.25, 0.35) }
                GradientStop { position: 0.35; color: Qt.rgba(0.02, 0.12, 0.25, 0.0) }
                GradientStop { position: 0.75; color: Qt.rgba(0.02, 0.12, 0.25, 0.0) }
                GradientStop { position: 1.0; color: Qt.rgba(0.02, 0.12, 0.25, 0.40) }
            }
        }
    }

    // ---------------------------------------------------------------- clock
    Column {
        anchors { horizontalCenter: parent.horizontalCenter; top: parent.top; topMargin: 56 * root.u }
        spacing: 0
        Text {
            id: clock
            anchors.horizontalCenter: parent.horizontalCenter
            font { family: "Open Sans"; pixelSize: 76 * root.u; weight: Font.Light }
            color: "white"
            style: Text.Raised; styleColor: Qt.rgba(0.02, 0.15, 0.3, 0.55)
        }
        Text {
            id: date
            anchors.horizontalCenter: parent.horizontalCenter
            font { family: "Open Sans"; pixelSize: 20 * root.u }
            color: "#E8FCFF"
            style: Text.Raised; styleColor: Qt.rgba(0.02, 0.15, 0.3, 0.55)
        }
        Timer {
            interval: 1000; running: true; repeat: true; triggeredOnStart: true
            onTriggered: {
                var now = new Date()
                clock.text = Qt.formatTime(now, Qt.locale().timeFormat(Locale.ShortFormat))
                date.text = Qt.formatDate(now, "dddd, MMMM d")
            }
        }
    }

    // ---------------------------------------------------------------- panel
    GlassPanel {
        id: panel
        backdrop: scene
        blur: root.useBlur
        width: 440 * root.u
        height: content.implicitHeight + 64 * root.u
        anchors.centerIn: parent
        anchors.verticalCenterOffset: 40 * root.u
        radius: 18 * root.u

        transform: Translate { id: shakeX }
        SequentialAnimation {
            id: shake
            loops: 1
            NumberAnimation { target: shakeX; property: "x"; to: -14; duration: 55 }
            NumberAnimation { target: shakeX; property: "x"; to: 12; duration: 70 }
            NumberAnimation { target: shakeX; property: "x"; to: -7; duration: 70 }
            NumberAnimation { target: shakeX; property: "x"; to: 0; duration: 60 }
        }

        Column {
            id: content
            anchors { top: parent.top; topMargin: 32 * root.u; horizontalCenter: parent.horizontalCenter }
            width: parent.width - 64 * root.u
            spacing: 14 * root.u

            Row {   // user picker: avatar with arrows when there is more than one user
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: 18 * root.u
                OrbButton {
                    anchors.verticalCenter: parent.verticalCenter
                    size: 30 * root.u; icon: Qt.resolvedUrl("icons/chevron.svg"); rotation: 180
                    visible: users.count > 1
                    onClicked: { root.userIndex = (root.userIndex + users.count - 1) % users.count; password.text = "" }
                }
                Avatar {
                    size: 120 * root.u
                    source: root.currentUser && root.currentUser.icon ? "file://" + root.currentUser.icon : ""
                }
                OrbButton {
                    anchors.verticalCenter: parent.verticalCenter
                    size: 30 * root.u; icon: Qt.resolvedUrl("icons/chevron.svg")
                    visible: users.count > 1
                    onClicked: { root.userIndex = (root.userIndex + 1) % users.count; password.text = "" }
                }
            }
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: root.currentUser ? (root.currentUser.realName || root.currentUser.name) : ""
                font { family: "Open Sans"; pixelSize: 24 * root.u; weight: Font.DemiBold }
                color: "#0B2A44"
                style: Text.Raised; styleColor: Qt.rgba(1, 1, 1, 0.7)
            }
            Row {
                spacing: 10 * root.u
                anchors.horizontalCenter: parent.horizontalCenter
                GlassField {
                    id: password
                    width: content.width - 54 * root.u
                    height: 44 * root.u
                    placeholder: "Password"
                    echoMode: TextInput.Password
                    focus: true
                    onAccepted: root.doLogin()
                }
                OrbButton {
                    size: 44 * root.u
                    icon: Qt.resolvedUrl("icons/arrow.svg")
                    onClicked: root.doLogin()
                }
            }
            Text {
                id: message
                width: parent.width
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                font { family: "Open Sans"; pixelSize: 14 * root.u }
                color: "#8A1418"
                text: ""
                height: text ? implicitHeight : 0
            }
            Item {   // session picker
                width: parent.width; height: 30 * root.u
                Row {
                    anchors.centerIn: parent
                    spacing: 8 * root.u
                    Image { source: "icons/session.svg"; width: 18 * root.u; height: width; sourceSize: Qt.size(36, 36)
                            anchors.verticalCenter: parent.verticalCenter; opacity: 0.85
                            layer.enabled: true }
                    Text {
                        id: sessionName
                        anchors.verticalCenter: parent.verticalCenter
                        text: root.currentSession ? root.currentSession.name + "  \u25BE" : ""
                        font { family: "Open Sans"; pixelSize: 14 * root.u }
                        color: "#0B3657"
                    }
                }
                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: sessionList.visible = !sessionList.visible
                }
            }
        }
    }

    // session list popup
    GlassPanel {
        id: sessionList
        visible: false
        backdrop: scene
        blur: root.useBlur
        width: 300 * root.u
        height: sessionView.contentHeight + 16 * root.u
        anchors { horizontalCenter: panel.horizontalCenter; top: panel.bottom; topMargin: 8 * root.u }
        radius: 12 * root.u
        ListView {
            id: sessionView
            anchors { fill: parent; margins: 8 * root.u }
            model: sessionModel
            interactive: false
            delegate: Rectangle {
                width: sessionView.width; height: 34 * root.u; radius: 6 * root.u
                color: index === root.sessionIndex ? Qt.rgba(0.12, 0.74, 0.94, 0.55) : (hover.containsMouse ? Qt.rgba(1, 1, 1, 0.35) : "transparent")
                Text {
                    anchors { verticalCenter: parent.verticalCenter; left: parent.left; leftMargin: 12 * root.u }
                    text: model.name
                    font { family: "Open Sans"; pixelSize: 14 * root.u }
                    color: "#0B2A44"
                }
                MouseArea {
                    id: hover; anchors.fill: parent; hoverEnabled: true
                    onClicked: { root.sessionIndex = index; sessionList.visible = false; password.forceActiveFocus() }
                }
            }
        }
    }

    // ---------------------------------------------------------------- power
    Row {
        anchors { right: parent.right; bottom: parent.bottom; margins: 28 * root.u }
        spacing: 16 * root.u
        OrbButton { size: 46 * root.u; icon: Qt.resolvedUrl("icons/suspend.svg"); visible: sddm.canSuspend; onClicked: sddm.suspend()
                    base: "#7F9DB3"; light: "#F4F8FA"; dark: "#4E7590" }
        OrbButton { size: 46 * root.u; icon: Qt.resolvedUrl("icons/restart.svg"); visible: sddm.canReboot; onClicked: sddm.reboot()
                    base: "#7CC41A"; light: "#F3FFD6"; dark: "#3F7410" }
        OrbButton { size: 46 * root.u; icon: Qt.resolvedUrl("icons/power.svg"); visible: sddm.canPowerOff; onClicked: sddm.powerOff()
                    base: "#E5484D"; light: "#FFD2CC"; dark: "#8A1418" }
    }
    Text {
        anchors { left: parent.left; bottom: parent.bottom; margins: 32 * root.u }
        text: sddm.hostName
        font { family: "Open Sans"; pixelSize: 15 * root.u }
        color: "white"
        style: Text.Raised; styleColor: Qt.rgba(0.02, 0.15, 0.3, 0.6)
    }

    // ---------------------------------------------------------------- logic
    function doLogin() {
        message.text = ""
        sddm.login(root.currentUser ? root.currentUser.name : "", password.text, root.sessionIndex)
    }
    Connections {
        target: sddm
        function onLoginFailed() {
            password.text = ""
            password.error = true
            message.text = "That password didn’t work. Please try again."
            shake.start()
            password.forceActiveFocus()
        }
    }
    Connections {
        target: password
        function onTextChanged() { if (password.text.length) password.error = false }
    }

    // startup chime (optional; skipped if QtMultimedia is unavailable)
    Loader {
        active: config.playChime !== "false"
        source: "components/Chime.qml"
        onLoaded: item.source = "file://" + config.chime
    }
}
