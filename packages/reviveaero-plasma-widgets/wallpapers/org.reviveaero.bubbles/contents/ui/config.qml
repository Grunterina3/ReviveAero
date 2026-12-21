import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    property alias cfg_Animate: animate.checked
    property alias cfg_Count: count.value
    property string cfg_Image
    QQC2.CheckBox { id: animate; Kirigami.FormData.label: i18n("Bubbles:"); text: i18n("Animate (off with reduced effects)") }
    QQC2.SpinBox { id: count; Kirigami.FormData.label: i18n("How many:"); from: 4; to: 60 }
}
