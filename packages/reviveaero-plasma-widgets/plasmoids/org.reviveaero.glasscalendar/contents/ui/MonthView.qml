// Month calendar for frosted glass. Plain QtQuick. GPL-3.0-or-later.
import QtQuick

Item {
    id: cal
    property date today: new Date()
    property int year: today.getFullYear()
    property int month: today.getMonth()          // 0-11
    property int firstDay: Qt.locale().firstDayOfWeek   // 0 = Sunday
    property color ink: "white"
    property color dim: Qt.rgba(0.82, 0.95, 1.0, 0.65)
    // rows: header 1.1 + weekdays 0.7 + six weeks
    readonly property real cell: Math.min(width / 7, height / 7.8)

    function daysIn(y, m) { return new Date(y, m + 1, 0).getDate() }
    function shift(delta) {
        var m = month + delta
        year += Math.floor(m / 12)
        month = ((m % 12) + 12) % 12
    }

    Timer {   // roll over at midnight
        interval: 60000; running: true; repeat: true
        onTriggered: if (new Date().getDate() !== cal.today.getDate()) cal.today = new Date()
    }

    Item {
        id: header
        width: parent.width; height: cal.cell * 1.1
        Text {
            anchors.centerIn: parent
            text: Qt.locale().standaloneMonthName(cal.month) + " " + cal.year
            font { family: "Open Sans"; pixelSize: cal.cell * 0.48; weight: Font.DemiBold }
            color: cal.ink
        }
        component Arrow: Rectangle {
            property bool back
            signal activated()
            width: cal.cell * 0.72; height: width; radius: width / 2
            anchors.verticalCenter: parent.verticalCenter
            border.color: Qt.rgba(1, 1, 1, 0.55)
            color: ma.containsMouse ? Qt.rgba(0.56, 0.9, 1, 0.45) : Qt.rgba(1, 1, 1, 0.12)
            Text { anchors.centerIn: parent; text: parent.back ? "\u2039" : "\u203A"; color: cal.ink
                   font.pixelSize: parent.height * 0.8; anchors.verticalCenterOffset: -parent.height * 0.06 }
            MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true; onClicked: parent.activated() }
        }
        Arrow { back: true; anchors.left: parent.left; onActivated: cal.shift(-1) }
        Arrow { back: false; anchors.right: parent.right; onActivated: cal.shift(1) }
    }

    Row {
        id: weekdays
        anchors.top: header.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        height: cal.cell * 0.7
        Repeater {
            model: 7
            Text {
                width: cal.cell; height: weekdays.height
                horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
                text: Qt.locale().dayName((cal.firstDay + index) % 7, Locale.ShortFormat).substring(0, 2)
                font { family: "Open Sans"; pixelSize: cal.cell * 0.32; weight: Font.DemiBold }
                color: cal.dim
            }
        }
    }

    Grid {
        id: grid
        anchors.top: weekdays.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        columns: 7
        readonly property int lead: (new Date(cal.year, cal.month, 1).getDay() - cal.firstDay + 7) % 7
        Repeater {
            model: 42
            Item {
                width: cal.cell; height: cal.cell
                readonly property int dayNum: index - grid.lead + 1
                readonly property bool inMonth: dayNum >= 1 && dayNum <= cal.daysIn(cal.year, cal.month)
                readonly property bool isToday: inMonth && dayNum === cal.today.getDate()
                                                && cal.month === cal.today.getMonth() && cal.year === cal.today.getFullYear()
                readonly property date shown: new Date(cal.year, cal.month, dayNum)
                Rectangle {   // today: glossy aqua orb
                    visible: isToday
                    anchors.centerIn: parent
                    width: parent.width * 0.82; height: width; radius: width / 2
                    border.color: "#06305E"
                    gradient: Gradient {
                        GradientStop { position: 0.0; color: "#C9F6FF" }
                        GradientStop { position: 0.48; color: "#3CC6F5" }
                        GradientStop { position: 0.52; color: "#0A90D0" }
                        GradientStop { position: 1.0; color: "#52D4FA" }
                    }
                    Rectangle { x: parent.width * 0.18; y: 2; width: parent.width * 0.64; height: parent.height * 0.42
                                radius: height / 2; color: Qt.rgba(1, 1, 1, 0.45) }
                }
                Text {
                    anchors.centerIn: parent
                    text: shown.getDate()
                    font { family: "Open Sans"; pixelSize: cal.cell * 0.38; weight: isToday ? Font.Bold : Font.Normal }
                    color: isToday ? "white" : (inMonth ? cal.ink : Qt.rgba(1, 1, 1, 0.32))
                    style: isToday ? Text.Raised : Text.Normal; styleColor: "#04396B"
                }
            }
        }
    }
}
