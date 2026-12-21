// Bubbles rising and swaying. Each bubble loops forever along its own
// randomised path, starting at a random point so the screen is full at once.
// Plain QtQuick. GPL-3.0-or-later.
import QtQuick

Item {
    id: field
    property int count: 26
    property bool animate: true
    clip: true

    Repeater {
        model: field.count
        Image {
            id: b
            source: "bubble.svg"
            readonly property real maxSize: Math.max(1, field.height * 0.12)
            readonly property real size: field.height * (0.025 + 0.09 * Math.pow(seed1, 2))
            readonly property real seed1: Math.random()
            readonly property real seed2: Math.random()
            readonly property real seed3: Math.random()
            readonly property real offset: Math.random()
            property real t: 0
            readonly property real p: (t + offset) % 1.0           // 0 bottom -> 1 top
            width: size; height: size
            sourceSize: Qt.size(256, 256)
            smooth: true
            opacity: 0.55 + 0.45 * (size / maxSize)
            x: seed2 * field.width + Math.sin(p * 6.283 * 1.5 + seed3 * 6.283) * size * (0.3 + seed3)
            y: field.height + size - p * (field.height + 2 * size)

            NumberAnimation on t {
                from: 0; to: 1
                duration: 13000 + 16000 * (1 - b.seed1)            // small bubbles drift slower
                loops: Animation.Infinite
                running: field.animate
            }
        }
    }
}
