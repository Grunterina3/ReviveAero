// Location search via the Open-Meteo geocoding API. GPL-3.0-or-later.
import QtQuick
import QtQuick.Controls as QQC2
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    id: page
    property string cfg_placeName
    property real cfg_latitude
    property real cfg_longitude
    property alias cfg_fahrenheit: fahr.checked
    property alias cfg_refreshMinutes: refresh.value
    property var results: []

    function search() {
        var xhr = new XMLHttpRequest()
        xhr.onreadystatechange = function() {
            if (xhr.readyState !== XMLHttpRequest.DONE) return
            try { page.results = xhr.status === 200 ? (JSON.parse(xhr.responseText).results || []) : [] }
            catch (e) { page.results = [] }
            status.text = page.results.length ? "" : i18n("No places found")
        }
        xhr.open("GET", "https://geocoding-api.open-meteo.com/v1/search?count=8&name=" + encodeURIComponent(query.text))
        xhr.send()
    }

    Kirigami.FormLayout {
        QQC2.Label { Kirigami.FormData.label: i18n("Current location:"); text: page.cfg_placeName || i18n("Not set") }
        RowLayout {
            Kirigami.FormData.label: i18n("Find a place:")
            QQC2.TextField { id: query; placeholderText: i18n("City or town"); onAccepted: page.search() }
            QQC2.Button { text: i18n("Search"); icon.name: "search"; onClicked: page.search() }
        }
        QQC2.Label { id: status; visible: text.length > 0 }
        Repeater {
            model: page.results
            QQC2.Button {
                flat: true
                text: modelData.name + (modelData.admin1 ? ", " + modelData.admin1 : "") + ", " + (modelData.country || "")
                onClicked: {
                    page.cfg_placeName = modelData.name
                    page.cfg_latitude = modelData.latitude
                    page.cfg_longitude = modelData.longitude
                    page.results = []
                }
            }
        }
        QQC2.CheckBox { id: fahr; Kirigami.FormData.label: i18n("Units:"); text: i18n("Fahrenheit and mph") }
        QQC2.SpinBox { id: refresh; Kirigami.FormData.label: i18n("Update every (minutes):"); from: 10; to: 180; stepSize: 5 }
        QQC2.Label {
            Layout.maximumWidth: Kirigami.Units.gridUnit * 22
            wrapMode: Text.WordWrap; opacity: 0.7
            text: i18n("Weather data by Open-Meteo.com (CC BY 4.0). The place you choose is sent to Open-Meteo to fetch forecasts.")
        }
    }
}
