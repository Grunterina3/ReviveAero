/* ReviveAero installer slideshow (Calamares slideshow API 2).
 * Versioned imports keep it loadable by Calamares built with Qt 5 or Qt 6.
 * GPL-3.0-or-later.
 */
import QtQuick 2.15
import calamares.slideshow 1.0

Presentation {
    id: presentation

    readonly property string wp: "file:///usr/share/wallpapers/"
    readonly property string icons: "file:///usr/share/icons/ReviveAero/scalable/"
    function img(name) { return wp + "ReviveAero-" + name + "/contents/images/1920x1080.jpg" }

    Timer {
        interval: 8000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    // A glass card with a heading and body text, over a wallpaper.
    component GlassSlide: Slide {
        id: s
        property string background
        property string heading
        property string body
        property alias extra: extraHolder.data
        // Fill the whole slideshow area (Slide's default leaves margins for titles).
        x: 0; y: 0
        width: parent.width; height: parent.height
        Image {
            anchors.fill: parent
            source: s.background
            fillMode: Image.PreserveAspectCrop
            asynchronous: true
        }
        Rectangle {   // soft shadow under the card (no effects, so it loads in Qt 5 and 6)
            x: card.x - 2; y: card.y + 3; width: card.width + 4; height: card.height + 4
            radius: card.radius + 2; color: Qt.rgba(0, 0.08, 0.18, 0.18)
        }
        Rectangle {
            id: card
            anchors { left: parent.left; bottom: parent.bottom; margins: parent.height * 0.07 }
            width: Math.min(parent.width * 0.62, 560)
            height: col.implicitHeight + 44
            radius: 8
            clip: true
            // tinted glass: light aqua, deepening toward the bottom
            gradient: Gradient {
                GradientStop { position: 0.0; color: Qt.rgba(0.93, 0.98, 1.0, 0.90) }
                GradientStop { position: 1.0; color: Qt.rgba(0.74, 0.89, 0.97, 0.88) }
            }
            border.color: Qt.rgba(0.01, 0.14, 0.27, 0.70)
            Rectangle {   // white inner rim
                anchors { fill: parent; margins: 1 }
                radius: 7; color: "transparent"; border.color: Qt.rgba(1, 1, 1, 0.85)
            }
            Rectangle {   // gloss: bright top band with a crisp lower edge
                x: 2; y: 2; width: parent.width - 4; height: 38; radius: 6
                gradient: Gradient {
                    GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0.75) }
                    GradientStop { position: 0.96; color: Qt.rgba(1, 1, 1, 0.25) }
                    GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0.0) }
                }
            }
            Image {       // reflections
                anchors { fill: parent; margins: 2 }
                source: "glass-streaks.png"
                fillMode: Image.Tile
                opacity: 0.55
            }
            Column {
                id: col
                x: 24; y: 22; width: parent.width - 48; spacing: 10
                Text {
                    text: s.heading; width: parent.width; wrapMode: Text.WordWrap
                    color: "#0B4C78"; font.family: "Open Sans"; font.pixelSize: 26; font.weight: Font.Light
                }
                Text {
                    text: s.body; width: parent.width; wrapMode: Text.WordWrap
                    color: "#1E3A4F"; font.family: "Open Sans"; font.pixelSize: 15; lineHeight: 1.15
                }
                Item { id: extraHolder; width: parent.width; height: childrenRect.height }
            }
        }
    }

    GlassSlide {
        background: presentation.img("MorningHills")
        heading: qsTr("Welcome to the glass desktop")
        body: qsTr("ReviveAero brings back glossy glass, water and sky on top of Debian 13. Sit back while it installs; this takes about ten minutes.")
    }

    GlassSlide {
        background: presentation.img("Dewdrops")
        heading: qsTr("Make it yours")
        body: qsTr("Nine original wallpapers, glass desktop widgets for the clock, weather, calendar and system load, and a welcome app to set things up after the first login.")
        extra: Row {
            spacing: 8
            Repeater {
                model: ["GardenSkyline", "Aurora", "CoralLagoon", "AboveTheClouds"]
                Rectangle {
                    width: 96; height: 54; radius: 6; color: "white"; border.color: "#7FB8D6"
                    Image {
                        anchors { fill: parent; margins: 2 }
                        source: presentation.wp + "ReviveAero-" + modelData + "/contents/screenshot.jpg"
                        fillMode: Image.PreserveAspectCrop; asynchronous: true
                    }
                }
            }
        }
    }

    GlassSlide {
        background: presentation.img("OceanHorizon")
        heading: qsTr("Glass that stays quick")
        body: qsTr("Blur and smooth animations on computers with a graphics card; solid glass and instant animations on older or virtual machines. ReviveAero picks automatically, and you can switch any time in the welcome app.")
    }

    GlassSlide {
        background: presentation.img("RisingBubbles")
        heading: qsTr("Everything you need")
        body: qsTr("Firefox, files, a text editor, a terminal, a PDF and image viewer, and Discover for thousands more apps and updates.")
        extra: Row {
            spacing: 14
            Repeater {
                model: ["apps/internet-web-browser.svg", "apps/system-file-manager.svg", "apps/accessories-text-editor.svg",
                        "apps/utilities-terminal.svg", "apps/system-software-install.svg", "apps/preferences-system.svg"]
                Image { width: 44; height: 44; sourceSize.width: 88; sourceSize.height: 88; source: presentation.icons + modelData }
            }
        }
    }

    GlassSlide {
        background: presentation.img("CoralLagoon")
        heading: qsTr("Almost there")
        body: qsTr("When the installer finishes, restart and take out the USB stick or disc. Your new desktop will be waiting behind a glass login screen.")
    }

    function onActivate() { presentation.currentSlide = 0 }
    function onLeave() { }
}
