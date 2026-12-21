// ReviveAero Glass System Monitor: CPU, memory and disk gauges, fed by
// Plasma's system monitor sensors. GPL-3.0-or-later.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.ksysguard.sensors as Sensors

PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.StandardBackground
    preferredRepresentation: fullRepresentation

    Sensors.Sensor { id: cpu; sensorId: "cpu/all/usage"; updateRateLimit: 1500 }
    Sensors.Sensor { id: mem; sensorId: "memory/physical/usedPercent"; updateRateLimit: 2000 }
    Sensors.Sensor { id: memUsed; sensorId: "memory/physical/used"; updateRateLimit: 2000 }
    Sensors.Sensor { id: disk; sensorId: "disk/all/usedPercent"; updateRateLimit: 10000 }

    fullRepresentation: RowLayout {
        Layout.minimumWidth: 260; Layout.minimumHeight: 110
        Layout.preferredWidth: 380; Layout.preferredHeight: 150
        spacing: 4
        Gauge { Layout.fillWidth: true; Layout.fillHeight: true; label: i18n("CPU"); value: cpu.value || 0 }
        Gauge { Layout.fillWidth: true; Layout.fillHeight: true; label: i18n("Memory"); value: mem.value || 0
                detail: memUsed.formattedValue || "" }
        Gauge { Layout.fillWidth: true; Layout.fillHeight: true; label: i18n("Disk"); value: disk.value || 0 }
    }
}
