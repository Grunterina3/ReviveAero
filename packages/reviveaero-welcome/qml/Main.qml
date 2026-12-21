// ReviveAero welcome app UI. GPL-3.0-or-later.
// `backend` is provided by reviveaero-welcome (Python).
import QtQuick
import QtQuick.Window

Window {
    id: win
    width: 1000; height: 640
    minimumWidth: 860; minimumHeight: 560
    visible: true
    title: "Welcome to ReviveAero"
    color: "#0B4C78"

    property int page: backend.startPage
    readonly property var steps: ["Welcome", "Wallpaper", "Effects", "Tour", "All set"]
    readonly property bool animate: !backend.reducedNow
    readonly property color ink: "#0E2233"
    readonly property color ink2: "#2A4459"

    // ------------------------------------------------------------- backdrop
    Item {
        id: scene
        anchors.fill: parent
        Image {
            anchors.fill: parent
            source: backend.backgroundImage
            fillMode: Image.PreserveAspectCrop
        }
        Rectangle {
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0.0; color: Qt.rgba(0.02, 0.12, 0.25, 0.10) }
                GradientStop { position: 1.0; color: Qt.rgba(0.02, 0.12, 0.25, 0.30) }
            }
        }
    }

    // ------------------------------------------------------------- sidebar
    GlassPanel {
        id: side
        backdrop: scene
        blur: win.animate
        x: 20; y: 20; width: 220; height: parent.height - 40
        radius: 16
        tint: Qt.rgba(0.03, 0.27, 0.45, 0.50)
        Column {
            anchors { fill: parent; margins: 18 }
            spacing: 6
            Image { source: "emblem.png"; width: 74; height: 74; anchors.horizontalCenter: parent.horizontalCenter; mipmap: true }
            Text { text: "ReviveAero"; anchors.horizontalCenter: parent.horizontalCenter; color: "white"
                   font { family: "Open Sans"; pixelSize: 22; weight: Font.Light } }
            Item { width: 1; height: 18 }
            Repeater {
                model: win.steps
                Rectangle {
                    width: parent.width; height: 40; radius: 10
                    color: index === win.page ? Qt.rgba(0.32, 0.83, 0.98, 0.55) : (hover.containsMouse ? Qt.rgba(1, 1, 1, 0.16) : "transparent")
                    border.color: index === win.page ? Qt.rgba(1, 1, 1, 0.7) : "transparent"
                    Rectangle {
                        width: 24; height: 24; radius: 12; x: 10; anchors.verticalCenter: parent.verticalCenter
                        color: index < win.page ? "#7CC41A" : (index === win.page ? "white" : Qt.rgba(1, 1, 1, 0.2))
                        border.color: Qt.rgba(1, 1, 1, 0.7)
                        Text { anchors.centerIn: parent; text: index < win.page ? "\u2713" : index + 1
                               color: index === win.page ? "#0A70B4" : "white"; font { family: "Open Sans"; pixelSize: 12; weight: Font.Bold } }
                    }
                    Text { x: 46; anchors.verticalCenter: parent.verticalCenter; text: modelData; color: "white"
                           font { family: "Open Sans"; pixelSize: 15; weight: index === win.page ? Font.DemiBold : Font.Normal } }
                    MouseArea { id: hover; anchors.fill: parent; hoverEnabled: true; onClicked: win.page = index }
                }
            }
        }
    }

    // ------------------------------------------------------------- content
    GlassPanel {
        id: card
        backdrop: scene
        blur: win.animate
        anchors { left: side.right; leftMargin: 20; right: parent.right; rightMargin: 20; top: parent.top; topMargin: 20; bottom: parent.bottom; bottomMargin: 20 }
        radius: 16
        tint: Qt.rgba(0.94, 0.98, 1.0, 0.72)

        Loader {
            id: pageLoader
            anchors { fill: parent; margins: 34; bottomMargin: 86 }
            sourceComponent: [welcomePage, wallpaperPage, effectsPage, tourPage, donePage][win.page]
            opacity: 1
            onSourceComponentChanged: if (win.animate) fade.restart()
            NumberAnimation { id: fade; target: pageLoader; property: "opacity"; from: 0; to: 1; duration: 220 }
        }
        Row {
            anchors { right: parent.right; bottom: parent.bottom; margins: 26 }
            spacing: 12
            PillButton { text: "Back"; visible: win.page > 0; onClicked: win.page-- }
            PillButton { text: win.page === 4 ? "Finish" : (win.page === 0 ? "Get started" : "Next"); kind: win.page === 4 ? "lime" : "accent"
                         onClicked: win.page === 4 ? Qt.quit() : win.page++ }
        }
    }

    component Heading: Text { color: win.ink; font.family: "Open Sans"; font.pixelSize: 30; font.weight: Font.Light }
    component Body: Text { color: win.ink2; wrapMode: Text.WordWrap; font.family: "Open Sans"; font.pixelSize: 15; lineHeight: 1.15 }

    // ------------------------------------------------------------- pages
    Component {
        id: welcomePage
        Column {
            spacing: 18
            Item { width: 1; height: 10 }
            Image { source: "emblem.png"; width: 150; height: 150; mipmap: true }
            Heading { text: "Welcome to ReviveAero"; font.pixelSize: 36 }
            Body { width: 560; text: "Glass, water, sky and optimism, on a solid Debian base. This short tour sets up your wallpaper and visual effects, and shows you where everything is. It takes about a minute." }
            Row {
                visible: !backend.liveSession
                spacing: 12
                ShineBar { width: 260; height: 14; value: -1; animate: win.animate; anchors.verticalCenter: parent.verticalCenter }
                Body { text: "Getting your desktop ready"; anchors.verticalCenter: parent.verticalCenter; font.pixelSize: 13 }
            }
            Rectangle {   // live image: offer the installer
                visible: backend.liveSession
                width: 560; height: 86; radius: 12
                color: Qt.rgba(0.78, 0.95, 0.42, 0.22); border.color: Qt.rgba(0.49, 0.77, 0.10, 0.6)
                Column {
                    x: 18; anchors.verticalCenter: parent.verticalCenter; width: 330; spacing: 2
                    Text { text: "You're trying ReviveAero live"; color: win.ink; font.family: "Open Sans"; font.pixelSize: 16; font.weight: Font.DemiBold }
                    Body { width: parent.width; font.pixelSize: 13; text: "Nothing is saved until you install it. Look around, then install when you're ready." }
                }
                PillButton { kind: "lime"; text: "Install ReviveAero"; anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter }
                             onClicked: backend.installSystem() }
            }
        }
    }

    Component {
        id: wallpaperPage
        Column {
            spacing: 14
            Heading { text: "Choose a wallpaper" }
            Body { width: 600; text: "All eight are original, rendered for ReviveAero. You can change it later by right-clicking the desktop." }
            Grid {
                columns: 4; spacing: 14
                Repeater {
                    model: backend.wallpapers
                    Item {
                        width: 152; height: 112
                        readonly property bool current: modelData.id === backend.currentWallpaper
                        Rectangle { anchors.fill: thumb; anchors.margins: -5; radius: 10
                                    color: parent.current ? Qt.rgba(0.32, 0.83, 0.98, 0.6) : (ma.containsMouse ? Qt.rgba(0.32, 0.83, 0.98, 0.25) : "transparent") }
                        Image { id: thumb; width: 152; height: 86; source: modelData.thumb; fillMode: Image.PreserveAspectCrop
                                Rectangle { anchors.fill: parent; color: "transparent"; border.color: Qt.rgba(0.03, 0.21, 0.34, 0.5); radius: 3 } }
                        Text { anchors { top: thumb.bottom; topMargin: 6; horizontalCenter: thumb.horizontalCenter }
                               text: modelData.name; color: win.ink; font { family: "Open Sans"; pixelSize: 12; weight: parent.current ? Font.DemiBold : Font.Normal } }
                        MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                    onClicked: backend.applyWallpaper(modelData.id) }
                    }
                }
            }
        }
    }

    Component {
        id: effectsPage
        Column {
            spacing: 12
            Heading { text: "Glass effects" }
            Body { width: 620; text: "Blurred glass and smooth animations look best with a graphics card. On older or virtual machines, reduced effects keep everything quick: same look, solid glass, no blur." }
            Repeater {
                model: [
                    { mode: "auto", title: "Automatic (recommended)", detail: "Full glass on real graphics hardware, reduced effects otherwise. This computer: " + backend.graphics + "." },
                    { mode: "on", title: "Full glass", detail: "Blur behind panels, menus and title bars; animated progress bars and lock screen." },
                    { mode: "off", title: "Reduced effects", detail: "Solid glass themes, instant animations, still lock screen. Best for slow or virtual machines." }
                ]
                Rectangle {
                    id: optRow
                    width: 640; height: 66; radius: 12
                    readonly property bool sel: backend.effectsMode === modelData.mode
                    color: sel ? Qt.rgba(0.32, 0.83, 0.98, 0.28) : (opt.containsMouse ? Qt.rgba(1, 1, 1, 0.55) : Qt.rgba(1, 1, 1, 0.35))
                    border.color: sel ? "#1FBDF0" : Qt.rgba(0.03, 0.21, 0.34, 0.25)
                    Rectangle {   // radio orb
                        x: 16; anchors.verticalCenter: parent.verticalCenter
                        width: 22; height: 22; radius: 11
                        border.color: optRow.sel ? "#08649A" : "#5E86A3"
                        gradient: Gradient {
                            GradientStop { position: 0.0; color: optRow.sel ? "#C4F3FF" : "#FFFFFF" }
                            GradientStop { position: 1.0; color: optRow.sel ? "#0A90D0" : "#DDF0FA" }
                        }
                        Rectangle { anchors.centerIn: parent; width: 8; height: 8; radius: 4; color: "white"; visible: optRow.sel }
                    }
                    Column {
                        x: 52; anchors.verticalCenter: parent.verticalCenter; width: parent.width - 70
                        Text { text: modelData.title; color: win.ink; font { family: "Open Sans"; pixelSize: 16; weight: Font.DemiBold } }
                        Body { width: parent.width; text: modelData.detail; font.pixelSize: 13 }
                    }
                    MouseArea { id: opt; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor
                                onClicked: backend.setEffectsMode(modelData.mode) }
                }
            }
            Row {
                spacing: 14
                topPadding: 6
                GlassSwitch { checked: backend.chime; onToggled: (c) => backend.setChime(c) }
                Body { text: "Play the ReviveAero chime when I log in"; anchors.verticalCenter: parent.verticalCenter }
            }
        }
    }

    Component {
        id: tourPage
        Column {
            spacing: 12
            Heading { text: "Find your way around" }
            Grid {
                columns: 2; spacing: 14
                Repeater {
                    model: [
                        { key: "", title: "The orb", detail: "Click the glass orb at the bottom-left for all your apps, search and power options.", icon: "emblem.png" },
                        { key: "files", title: "Files", detail: "Browse your documents, pictures, USB drives and network shares." },
                        { key: "discover", title: "Discover", detail: "Install apps and keep the system up to date with a click." },
                        { key: "settings", title: "System Settings", detail: "Displays, Wi-Fi, sound, accounts and the look of your desktop." }
                    ]
                    Rectangle {
                        width: 320; height: 128; radius: 12
                        color: Qt.rgba(1, 1, 1, 0.45); border.color: Qt.rgba(0.03, 0.21, 0.34, 0.22)
                        Image { x: 14; y: 14; width: 48; height: 48; mipmap: true; sourceSize: Qt.size(96, 96)
                                source: modelData.icon ? modelData.icon : backend.appIcon(modelData.key) }
                        Column {
                            x: 74; y: 12; width: parent.width - 88; spacing: 2
                            Text { text: modelData.title; color: win.ink; font { family: "Open Sans"; pixelSize: 16; weight: Font.DemiBold } }
                            Body { width: parent.width; text: modelData.detail; font.pixelSize: 13 }
                        }
                        PillButton { visible: modelData.key !== ""; text: "Open"; kind: "plain"; scaleUnit: 0.78
                                     anchors { right: parent.right; bottom: parent.bottom; margins: 10 }
                                     onClicked: backend.openApp(modelData.key) }
                    }
                }
            }
        }
    }

    Component {
        id: donePage
        Column {
            spacing: 16
            Item { width: 1; height: 20 }
            Heading { text: "You’re all set"; font.pixelSize: 36 }
            Body { width: 560; text: "Enjoy ReviveAero. You can open this window again any time from the orb: search for “Welcome”. To switch effects from a terminal, run reviveaero-effects on, off or auto." }
            Row {
                spacing: 14
                GlassSwitch { checked: backend.showAtLogin; onToggled: (c) => backend.setShowAtLogin(c) }
                Body { text: "Show this window when I log in"; anchors.verticalCenter: parent.verticalCenter }
            }
        }
    }
}
