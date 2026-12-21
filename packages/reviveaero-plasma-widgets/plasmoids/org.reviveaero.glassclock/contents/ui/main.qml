// ReviveAero Glass Clock plasmoid. GPL-3.0-or-later.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    fullRepresentation: ClockFace {
        Layout.minimumWidth: 120; Layout.minimumHeight: 140
        Layout.preferredWidth: 220; Layout.preferredHeight: 260
        showSeconds: Plasmoid.configuration.showSeconds
        showDigital: Plasmoid.configuration.showDigital
        use24h: Plasmoid.configuration.use24h
    }
}
