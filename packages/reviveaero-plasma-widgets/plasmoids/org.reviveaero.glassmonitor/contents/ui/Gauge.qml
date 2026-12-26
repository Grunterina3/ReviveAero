// Glossy semicircular gauge. Plain QtQuick. GPL-3.0-or-later.
import QtQuick

Item {
    id: g
    property real value: 0          // 0..100
    property string label
    property string detail
    implicitWidth: 120; implicitHeight: 100

    Behavior on value { NumberAnimation { duration: 600; easing.type: Easing.OutCubic } }

    Canvas {
        id: canvas
        anchors { top: parent.top; horizontalCenter: parent.horizontalCenter
                  topMargin: Math.max(0, (g.height - height - 32) / 2) }
        width: Math.min(g.width, g.height * 1.2); height: width * 0.62
        antialiasing: true
        onPaint: {
            var ctx = getContext("2d")
            ctx.reset()
            var cx = width / 2, cy = height * 0.86, r = width * 0.40, lw = width * 0.11
            var a0 = Math.PI * 0.92, a1 = Math.PI * 2.08
            // track
            ctx.lineCap = "round"; ctx.lineWidth = lw
            ctx.strokeStyle = Qt.rgba(0.01, 0.11, 0.2, 0.45)
            ctx.beginPath(); ctx.arc(cx, cy, r, a0, a1); ctx.stroke()
            ctx.lineWidth = 1.5; ctx.strokeStyle = Qt.rgba(1, 1, 1, 0.45)
            ctx.beginPath(); ctx.arc(cx, cy, r + lw / 2, a0, a1); ctx.stroke()
            // value arc: aqua -> lime -> amber as it fills
            var v = Math.max(0, Math.min(100, g.value)) / 100
            if (v > 0.005) {
                var grad = ctx.createLinearGradient(cx - r, 0, cx + r, 0)
                grad.addColorStop(0.0, "#52D4FA"); grad.addColorStop(0.55, "#A6E22E"); grad.addColorStop(1.0, "#F2B01E")
                ctx.lineWidth = lw * 0.78; ctx.strokeStyle = grad
                ctx.beginPath(); ctx.arc(cx, cy, r, a0, a0 + (a1 - a0) * v); ctx.stroke()
                // gloss stripe on the arc
                ctx.lineWidth = lw * 0.22; ctx.strokeStyle = Qt.rgba(1, 1, 1, 0.55)
                ctx.beginPath(); ctx.arc(cx, cy, r + lw * 0.16, a0, a0 + (a1 - a0) * v); ctx.stroke()
            }
        }
        Connections { target: g; function onValueChanged() { canvas.requestPaint() } }
        onWidthChanged: requestPaint()
    }
    Text {
        anchors { horizontalCenter: canvas.horizontalCenter; bottom: canvas.bottom; bottomMargin: canvas.height * 0.06 }
        text: Math.round(g.value) + "%"
        font { family: "Open Sans"; pixelSize: canvas.width * 0.17; weight: Font.DemiBold }
        color: "white"
    }
    Column {
        anchors { top: canvas.bottom; horizontalCenter: parent.horizontalCenter; topMargin: 2 }
        Text { anchors.horizontalCenter: parent.horizontalCenter; text: g.label; color: "white"
               font { family: "Open Sans"; pixelSize: Math.max(11, canvas.width * 0.12); weight: Font.DemiBold } }
        Text { anchors.horizontalCenter: parent.horizontalCenter; text: g.detail; color: Qt.rgba(0.82, 0.95, 1, 0.75)
               visible: text.length > 0; font { family: "Open Sans"; pixelSize: Math.max(10, canvas.width * 0.095) } }
    }
}
