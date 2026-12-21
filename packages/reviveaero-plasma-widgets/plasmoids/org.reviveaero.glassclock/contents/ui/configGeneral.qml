import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kcmutils as KCM

KCM.SimpleKCM {
    property alias cfg_showSeconds: seconds.checked
    property alias cfg_showDigital: digital.checked
    property alias cfg_use24h: h24.checked
    Kirigami.FormLayout {
        QQC2.CheckBox { id: seconds; Kirigami.FormData.label: i18n("Hands:"); text: i18n("Show seconds hand") }
        QQC2.CheckBox { id: digital; Kirigami.FormData.label: i18n("Digital time:"); text: i18n("Show below the clock") }
        QQC2.CheckBox { id: h24; text: i18n("Use 24-hour time") }
    }
}
