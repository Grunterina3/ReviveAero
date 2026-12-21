// ReviveAero Glass Weather plasmoid. Weather data from Open-Meteo
// (https://open-meteo.com, no account needed); nothing is fetched until a
// location is set. GPL-3.0-or-later.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    id: root
    Plasmoid.backgroundHints: PlasmaCore.Types.StandardBackground
    preferredRepresentation: fullRepresentation

    property var weather: null
    property string status: ""
    readonly property var cfg: Plasmoid.configuration
    readonly property bool hasPlace: cfg.placeName.length > 0

    function refresh() {
        if (!hasPlace) { weather = null; status = ""; return }
        var url = "https://api.open-meteo.com/v1/forecast?latitude=" + cfg.latitude + "&longitude=" + cfg.longitude
                + "&current=temperature_2m,weather_code,is_day,relative_humidity_2m,wind_speed_10m"
                + "&daily=weather_code,temperature_2m_max,temperature_2m_min&forecast_days=5&timezone=auto"
                + (cfg.fahrenheit ? "&temperature_unit=fahrenheit&wind_speed_unit=mph" : "")
        var xhr = new XMLHttpRequest()
        xhr.onreadystatechange = function() {
            if (xhr.readyState !== XMLHttpRequest.DONE) return
            if (xhr.status === 200) {
                try { root.weather = JSON.parse(xhr.responseText); root.status = "" }
                catch (e) { root.status = i18n("Couldn’t read the weather data") }
            } else if (!root.weather) {
                root.status = i18n("Weather unavailable — will retry")
            }
        }
        xhr.open("GET", url)
        xhr.send()
    }
    Timer { interval: Math.max(10, root.cfg.refreshMinutes) * 60000; running: true; repeat: true; triggeredOnStart: true
            onTriggered: root.refresh() }
    Connections {
        target: Plasmoid.configuration
        function onPlaceNameChanged() { root.refresh() }
        function onFahrenheitChanged() { root.refresh() }
    }

    fullRepresentation: WeatherView {
        Layout.minimumWidth: 240; Layout.minimumHeight: 180
        Layout.preferredWidth: 320; Layout.preferredHeight: 230
        weather: root.weather
        place: root.cfg.placeName
        fahrenheit: root.cfg.fahrenheit
        status: root.status
        onConfigureRequested: Plasmoid.internalAction("configure").trigger()
    }
}
