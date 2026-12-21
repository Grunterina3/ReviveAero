// Weather card content: current conditions and a four-day strip.
// Data comes from main.qml (Open-Meteo). Plain QtQuick. GPL-3.0-or-later.
import QtQuick

Item {
    id: view
    property var weather: null     // parsed Open-Meteo response
    property string place: ""
    property bool fahrenheit: false
    property string status: ""     // shown when there is no data yet
    signal configureRequested()

    readonly property real u: Math.min(width / 300, height / 220)

    function kindFor(code) {
        if (code === 0) return "clear"
        if (code <= 2) return "partly"
        if (code === 3) return "cloudy"
        if (code === 45 || code === 48) return "fog"
        if ((code >= 71 && code <= 77) || code === 85 || code === 86) return "snow"
        if (code >= 95) return "storm"
        return "rain"
    }
    function describe(code) {
        var k = kindFor(code)
        return {"clear": "Clear", "partly": "Partly cloudy", "cloudy": "Cloudy", "fog": "Fog",
                "snow": "Snow", "storm": "Thunderstorms", "rain": code >= 80 ? "Showers" : "Rain"}[k]
    }
    function deg(v) { return Math.round(v) + "\u00B0" }

    Column {
        anchors.centerIn: parent
        visible: !view.weather
        spacing: 10 * view.u
        Text { anchors.horizontalCenter: parent.horizontalCenter; text: view.status || "Set your location to see the weather"
               color: "white"; font { family: "Open Sans"; pixelSize: 14 * view.u } }
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            visible: !view.status || view.status.indexOf("Set") === 0
            width: 150 * view.u; height: 32 * view.u; radius: 8 * view.u
            border.color: "#04396B"
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#BDF0FF" }
                GradientStop { position: 0.48; color: "#52D4FA" }
                GradientStop { position: 0.52; color: "#0A9FDB" }
                GradientStop { position: 1.0; color: "#3CC6F5" }
            }
            Text { anchors.centerIn: parent; text: "Choose location"; color: "#03294A"
                   font { family: "Open Sans"; pixelSize: 13 * view.u; weight: Font.DemiBold } }
            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: view.configureRequested() }
        }
    }

    Item {
        anchors.fill: parent
        visible: !!view.weather
        WeatherIcon {
            id: now
            width: 96 * view.u; height: width
            x: 8 * view.u; y: 6 * view.u
            kind: view.weather ? view.kindFor(view.weather.current.weather_code) : "clear"
            night: view.weather ? view.weather.current.is_day === 0 : false
        }
        Column {
            anchors { left: now.right; leftMargin: 10 * view.u; top: now.top; topMargin: 2 * view.u }
            Text { text: view.weather ? view.deg(view.weather.current.temperature_2m) : ""
                   color: "white"; font { family: "Open Sans"; pixelSize: 44 * view.u; weight: Font.Light } }
            Text { text: view.weather ? view.describe(view.weather.current.weather_code) : ""
                   color: "white"; font { family: "Open Sans"; pixelSize: 15 * view.u; weight: Font.DemiBold } }
            Text { text: view.place; color: Qt.rgba(0.82, 0.95, 1, 0.8); font { family: "Open Sans"; pixelSize: 12 * view.u } }
        }
        Text {
            anchors { right: parent.right; rightMargin: 10 * view.u; top: parent.top; topMargin: 12 * view.u }
            horizontalAlignment: Text.AlignRight
            text: view.weather ? ("Humidity " + Math.round(view.weather.current.relative_humidity_2m) + "%\nWind "
                                  + Math.round(view.weather.current.wind_speed_10m) + (view.fahrenheit ? " mph" : " km/h")) : ""
            color: Qt.rgba(0.82, 0.95, 1, 0.8); font { family: "Open Sans"; pixelSize: 11 * view.u }
        }
        Row {   // four-day forecast
            anchors { bottom: parent.bottom; bottomMargin: 6 * view.u; horizontalCenter: parent.horizontalCenter }
            spacing: 6 * view.u
            Repeater {
                model: view.weather ? Math.min(4, view.weather.daily.time.length - 1) : 0
                Rectangle {
                    readonly property int i: index + 1
                    width: 66 * view.u; height: 86 * view.u; radius: 8 * view.u
                    color: Qt.rgba(1, 1, 1, 0.12); border.color: Qt.rgba(1, 1, 1, 0.35)
                    Column {
                        anchors.centerIn: parent
                        spacing: 1 * view.u
                        Text { anchors.horizontalCenter: parent.horizontalCenter
                               text: Qt.locale().dayName(new Date(view.weather.daily.time[i] + "T12:00").getDay(), Locale.ShortFormat)
                               color: "white"; font { family: "Open Sans"; pixelSize: 11 * view.u; weight: Font.DemiBold } }
                        WeatherIcon { anchors.horizontalCenter: parent.horizontalCenter; width: 36 * view.u; height: width
                                      kind: view.kindFor(view.weather.daily.weather_code[i]) }
                        Text { anchors.horizontalCenter: parent.horizontalCenter
                               text: view.deg(view.weather.daily.temperature_2m_max[i]) + "  " + view.deg(view.weather.daily.temperature_2m_min[i])
                               color: "white"; font { family: "Open Sans"; pixelSize: 11 * view.u } }
                    }
                }
            }
        }
    }
}
