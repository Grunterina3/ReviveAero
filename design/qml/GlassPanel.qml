// Aero glass panel. GPL-3.0-or-later.
//
// What makes it read as 2007-era glass rather than modern "frosted" UI:
//  - the glass is tinted (aqua by default) and the backdrop keeps its colour;
//  - a crisp gloss: either a hard horizon across the upper half ("split", for
//    bars and short panels) or a bright upper-left sheen ("sheen", for tall ones);
//  - faint diagonal streaks, like reflections on a real pane;
//  - defined edges: dark outer rim, white inner rim, small corner radius,
//    and a soft drop shadow.
// With blur off (reduced effects) the same panel is drawn near-opaque.
import QtQuick
import QtQuick.Effects

Item {
    id: panel
    property Item backdrop
    property bool blur: true
    property real radius: 8
    property color tint: Qt.rgba(0.24, 0.62, 0.88, 0.32)
    property color solidTint: Qt.rgba(0.70, 0.86, 0.95, 0.97)
    property string gloss: height < 90 ? "split" : "sheen"
    property real streaks: 0.55
    property bool shadow: true      // a soft dark halo just outside the edge
    property url streakSource: "glass-streaks.png"

    // the panel's outline; also used as a mask
    Rectangle {
        id: shape
        anchors.fill: parent
        radius: panel.radius
        visible: false
        layer.enabled: true
    }

    // backdrop under the panel, blurred but keeping its colour
    ShaderEffectSource {
        id: region
        anchors.fill: parent
        opacity: 0       // must stay "visible" to feed MultiEffect on some GL stacks
        sourceItem: panel.backdrop
        sourceRect: {
            panel.x; panel.y; panel.width; panel.height; panel.parent && panel.parent.width;
            if (!panel.backdrop || panel.width <= 0) return Qt.rect(0, 0, 1, 1)
            var p = panel.mapToItem(panel.backdrop, 0, 0)
            return Qt.rect(p.x, p.y, panel.width, panel.height)
        }
        live: true
    }
    MultiEffect {
        anchors.fill: parent
        visible: panel.blur && panel.backdrop
        source: region
        blurEnabled: true
        blur: 1.0
        blurMax: 40
        saturation: 0.20
        brightness: 0.03
        maskEnabled: true
        maskSource: shape
    }

    // glass body: tint, gloss and streaks, clipped to the rounded shape
    Item {
        id: glass
        anchors.fill: parent
        layer.enabled: true
        layer.effect: MultiEffect { maskEnabled: true; maskSource: shape }

        Rectangle {   // tint
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0.0; color: panel.blur ? Qt.lighter(panel.tint, 1.18) : Qt.lighter(panel.solidTint, 1.06) }
                GradientStop { position: 1.0; color: panel.blur ? panel.tint : panel.solidTint }
            }
        }
        Rectangle {   // "split": hard horizon across the upper half
            visible: panel.gloss === "split"
            x: 0; y: 0; width: parent.width; height: Math.round(parent.height * 0.48)
            gradient: Gradient {
                GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0.55) }
                GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0.18) }
            }
        }
        Rectangle {   // "split": slightly deeper glass below the horizon
            visible: panel.gloss === "split"
            x: 0; y: Math.round(parent.height * 0.48); width: parent.width; height: parent.height - y
            gradient: Gradient {
                GradientStop { position: 0.0; color: Qt.rgba(0.0, 0.18, 0.36, 0.10) }
                GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0.10) }
            }
        }
        Item {        // "sheen": light from the upper left, falling off diagonally
            visible: panel.gloss === "sheen"
            anchors.fill: parent
            clip: true
            Rectangle {
                width: Math.hypot(parent.width, parent.height) * 1.2; height: width
                anchors.centerIn: parent
                rotation: -30
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0.42) }
                    GradientStop { position: 0.38; color: Qt.rgba(1, 1, 1, 0.16) }
                    GradientStop { position: 0.62; color: Qt.rgba(1, 1, 1, 0.02) }
                    GradientStop { position: 1.0; color: Qt.rgba(0, 0.12, 0.25, 0.06) }
                }
            }
        }
        Image {       // streaks
            anchors.fill: parent
            source: panel.streakSource
            fillMode: Image.Tile
            opacity: panel.streaks
            smooth: true
        }
    }

    // edges: soft halo outside, dark rim, white inner rim
    Repeater {
        model: panel.shadow ? [3, 2, 1] : []
        Rectangle {
            anchors { fill: parent; margins: -modelData }
            radius: panel.radius + modelData
            color: "transparent"
            border.color: Qt.rgba(0.0, 0.08, 0.18, 0.06 * (4 - modelData))
            border.width: 1
        }
    }
    Rectangle {
        anchors.fill: parent
        radius: panel.radius
        color: "transparent"
        border.color: Qt.rgba(0.01, 0.14, 0.27, 0.70)
        border.width: 1
    }
    Rectangle {
        anchors { fill: parent; margins: 1 }
        radius: panel.radius - 1
        color: "transparent"
        border.color: Qt.rgba(1, 1, 1, 0.55)
        border.width: 1
    }
}
