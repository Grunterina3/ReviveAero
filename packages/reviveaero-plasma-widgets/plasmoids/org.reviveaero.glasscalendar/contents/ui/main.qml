// ReviveAero Glass Calendar plasmoid: sits on the Plasma theme's frosted
// glass background. GPL-3.0-or-later.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.StandardBackground
    preferredRepresentation: fullRepresentation
    fullRepresentation: MonthView {
        Layout.minimumWidth: 200; Layout.minimumHeight: 200
        Layout.preferredWidth: 300; Layout.preferredHeight: 300
    }
}
