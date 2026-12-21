// Frosted glass panel: blurs whatever `backdrop` shows behind it, then adds
// a light tint, a top sheen and a white inner rim. GPL-3.0-or-later.
import QtQuick
import QtQuick.Effects

Item {
    id: panel
    property Item backdrop
    property bool blur: true
    property real radius: 16
    property color tint: Qt.rgba(0.88, 0.96, 1.0, 0.30)

    // the backdrop region under this panel, blurred
    // Kept "visible" at zero opacity: a hidden ShaderEffectSource doesn't
    // feed MultiEffect reliably on some Qt 6 / GL stacks.
    ShaderEffectSource {
        id: region
        anchors.fill: parent
        opacity: 0
        sourceItem: panel.backdrop
        // re-evaluated whenever the panel moves or resizes (mapToItem alone isn't reactive)
        sourceRect: {
            panel.x; panel.y; panel.width; panel.height; panel.parent && panel.parent.width;
            if (!panel.backdrop || panel.width <= 0) return Qt.rect(0, 0, 1, 1)
            var p = panel.mapToItem(panel.backdrop, 0, 0)
            return Qt.rect(p.x, p.y, panel.width, panel.height)
        }
        live: true
    }
    Rectangle {
        id: shape
        anchors.fill: parent
        radius: panel.radius
        visible: false
        layer.enabled: true
    }
    MultiEffect {
        anchors.fill: parent
        visible: panel.blur && panel.backdrop
        source: region
        blurEnabled: true
        blur: 1.0
        blurMax: 48
        saturation: 0.25
        brightness: 0.04
        maskEnabled: true
        maskSource: shape
    }

    // tint + sheen + rims
    Rectangle {
        anchors.fill: parent
        radius: panel.radius
        color: panel.blur ? panel.tint : Qt.rgba(0.80, 0.92, 0.98, 0.94)
        border.color: Qt.rgba(0.03, 0.21, 0.34, 0.55)
        border.width: 1
    }
    Rectangle {
        anchors { fill: parent; margins: 1 }
        radius: panel.radius - 1
        color: "transparent"
        border.color: Qt.rgba(1, 1, 1, 0.7)
        border.width: 1
    }
    Rectangle {
        anchors { left: parent.left; right: parent.right; top: parent.top; margins: 2 }
        height: Math.min(parent.height * 0.42, 140)
        radius: panel.radius - 2
        gradient: Gradient {
            GradientStop { position: 0.0; color: Qt.rgba(1, 1, 1, 0.42) }
            GradientStop { position: 1.0; color: Qt.rgba(1, 1, 1, 0.0) }
        }
    }
}
