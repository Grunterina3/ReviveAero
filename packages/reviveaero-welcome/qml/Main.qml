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
    color: "#E9F3FA"

    property int page: backend.startPage
    readonly property var steps: ["Welcome", "Wallpaper", "Effects", "Tour", "All set"]
    readonly property bool animate: !backend.reducedNow
    readonly property color ink: "#0E2233"
    readonly property color ink2: "#2A4459"

    // The window's glass is the real KWin title bar; inside, the app is drawn
    // like a 2008-era control panel: a glossy aqua banner, a pale-blue task
    // pane, a white content area and a command bar along the bottom.

    // ------------------------------------------------------------- banner
    GlassPanel {
        id: banner
        anchors { left: parent.left; right: parent.right; top: parent.top }
        height: 84
        blur: false
        radius: 0
        shadow: false
        gloss: "split"
        streaks: 0.7
        solidTint: "#1E86C8"
        Image {
            id: bannerOrb
            source: "emblem.png"; width: 62; height: 62; mipmap: true
            anchors { left: parent.left; leftMargin: 22; verticalCenter: parent.verticalCenter }
        }
        Column {
            anchors { left: bannerOrb.right; leftMargin: 14; verticalCenter: parent.verticalCenter }
            Text { text: "Welcome to ReviveAero"; color: "white"; style: Text.Raised; styleColor: Qt.rgba(0, 0.16, 0.32, 0.55)
                   font.family: "Open Sans"; font.pixelSize: 26; font.weight: Font.Light }
            Text { text: win.steps[win.page] + "  \u2022  step " + (win.page + 1) + " of " + win.steps.length
                   color: "#DDF4FF"; font.family: "Open Sans"; font.pixelSize: 13 }
        }
    }

    // ------------------------------------------------------------- task pane
    Rectangle {
        id: side
        anchors { left: parent.left; top: banner.bottom; bottom: commandBar.top }
        width: 214
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#EEF7FD" }
            GradientStop { position: 1.0; color: "#D3EAF8" }
        }
        Rectangle { anchors { right: parent.right; top: parent.top; bottom: parent.bottom } width: 1; color: "#A9CCE2" }
        Rectangle { anchors { right: parent.right; rightMargin: 1; top: parent.top; bottom: parent.bottom } width: 1; color: "#FFFFFF" }
        Column {
            anchors { fill: parent; margins: 14; topMargin: 18 }
            spacing: 4
            Text { text: "Getting started"; color: "#1E5A8A"; font.family: "Open Sans"; font.pixelSize: 13; font.weight: Font.DemiBold
                   bottomPadding: 6 }
            Repeater {
                model: win.steps
                Item {
                    width: parent.width - 1; height: 34
                    readonly property bool current: index === win.page
                    Rectangle {   // selection, drawn the period way: pale aqua gradient with a crisp rim
                        id: sel
                        readonly property bool cur: index === win.page
                        anchors.fill: parent
                        radius: 3
                        visible: cur || hover.containsMouse
                        border.color: cur ? "#6FB8E4" : "#B8DCF2"
                        gradient: Gradient {
                            GradientStop { position: 0.0; color: sel.cur ? "#E4F5FF" : "#F4FBFF" }
                            GradientStop { position: 0.5; color: sel.cur ? "#CFEBFB" : "#E8F6FE" }
                            GradientStop { position: 0.51; color: sel.cur ? "#BCE2F8" : "#DDF1FD" }
                            GradientStop { position: 1.0; color: sel.cur ? "#CDEBFB" : "#E6F5FE" }
                        }
                        Rectangle { anchors { fill: parent; margins: 1 } radius: 2; color: "transparent"; border.color: Qt.rgba(1, 1, 1, 0.8) }
                    }
                    Rectangle {
                        id: dot
                        readonly property bool done: index < win.page
                        readonly property bool cur: index === win.page
                        width: 20; height: 20; radius: 10; x: 8; anchors.verticalCenter: parent.verticalCenter
                        border.color: done ? "#4E8C12" : (cur ? "#0A6AAA" : "#8DB3CC")
                        gradient: Gradient {
                            GradientStop { position: 0.0; color: dot.done ? "#D9F7A6" : (dot.cur ? "#9EE3FF" : "#FFFFFF") }
                            GradientStop { position: 1.0; color: dot.done ? "#6FB81E" : (dot.cur ? "#1A93D8" : "#DCEAF3") }
                        }
                        Text { anchors.centerIn: parent; text: dot.done ? "\u2713" : index + 1
                               color: dot.done || dot.cur ? "white" : "#4D6E85"
                               font.family: "Open Sans"; font.pixelSize: 11; font.weight: Font.Bold }
                    }
                    Text { x: 38; anchors.verticalCenter: parent.verticalCenter; text: modelData
                           color: dot.cur ? "#0B3F66" : "#1F4A6B"
                           font.family: "Open Sans"; font.pixelSize: 14; font.weight: dot.cur ? Font.DemiBold : Font.Normal }
                    MouseArea { id: hover; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: win.page = index }
                }
            }
        }
    }

    // ------------------------------------------------------------- content
    Rectangle {
        id: card
        anchors { left: side.right; right: parent.right; top: banner.bottom; bottom: commandBar.top }
        color: "white"
        Loader {
            id: pageLoader
            anchors { fill: parent; margins: 30; topMargin: 24 }
            sourceComponent: [welcomePage, wallpaperPage, effectsPage, tourPage, donePage][win.page]
            opacity: 1
            onSourceComponentChanged: if (win.animate) fade.restart()
            NumberAnimation { id: fade; target: pageLoader; property: "opacity"; from: 0; to: 1; duration: 180 }
        }
    }

    // ------------------------------------------------------------- command bar
    Rectangle {
        id: commandBar
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
        height: 60
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#F1F6FA" }
            GradientStop { position: 1.0; color: "#DCE8F1" }
        }
        Rectangle { anchors { left: parent.left; right: parent.right; top: parent.top } height: 1; color: "#B3CADB" }
        Rectangle { anchors { left: parent.left; right: parent.right; top: parent.top; topMargin: 1 } height: 1; color: "#FFFFFF" }
        Row {
            anchors { right: parent.right; rightMargin: 18; verticalCenter: parent.verticalCenter }
            spacing: 10
            PillButton { text: "Back"; visible: win.page > 0; scaleUnit: 0.9; onClicked: win.page-- }
            PillButton { text: win.page === 4 ? "Finish" : (win.page === 0 ? "Get started" : "Next"); scaleUnit: 0.9
                         kind: win.page === 4 ? "lime" : "accent"
                         onClicked: win.page === 4 ? Qt.quit() : win.page++ }
        }
    }

    component Heading: Text { color: "#1E5A8A"; font.family: "Open Sans"; font.pixelSize: 26; font.weight: Font.Light }
    component Body: Text { color: win.ink2; wrapMode: Text.WordWrap; font.family: "Open Sans"; font.pixelSize: 15; lineHeight: 1.15 }

    // ------------------------------------------------------------- pages
    Component {
        id: welcomePage
        Column {
            spacing: 18
            Heading { text: "Glass, water, sky and optimism" }
            Body { width: 560; text: "ReviveAero brings the glossy look back, on a solid Debian base. This short tour sets up your wallpaper and visual effects, and shows you where everything is. It takes about a minute." }
            Rectangle {   // a framed photo of the default wallpaper
                width: 560; height: 150; color: "white"; border.color: "#B9D3E4"
                Image {
                    anchors { fill: parent; margins: 4 }
                    source: backend.backgroundImage
                    fillMode: Image.PreserveAspectCrop
                    verticalAlignment: Image.AlignBottom
                    asynchronous: true
                }
            }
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
            Body { width: 600; text: "All nine are original, rendered for ReviveAero. You can change it later by right-clicking the desktop." }
            Grid {
                columns: 5; spacing: 12
                Repeater {
                    model: backend.wallpapers
                    Item {
                        width: 130; height: 100
                        readonly property bool current: modelData.id === backend.currentWallpaper
                        Rectangle { anchors.fill: thumb; anchors.margins: -5; radius: 10
                                    color: parent.current ? Qt.rgba(0.32, 0.83, 0.98, 0.6) : (ma.containsMouse ? Qt.rgba(0.32, 0.83, 0.98, 0.25) : "transparent") }
                        Image { id: thumb; width: 130; height: 73; source: modelData.thumb; fillMode: Image.PreserveAspectCrop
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
            Heading { text: "You’re all set" }
            Body { width: 560; text: "Enjoy ReviveAero. You can open this window again any time from the orb: search for “Welcome”. To switch effects from a terminal, run reviveaero-effects on, off or auto." }
            Row {
                spacing: 14
                GlassSwitch { checked: backend.showAtLogin; onToggled: (c) => backend.setShowAtLogin(c) }
                Body { text: "Show this window when I log in"; anchors.verticalCenter: parent.verticalCenter }
            }
        }
    }
}
