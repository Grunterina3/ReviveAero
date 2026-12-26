// ReviveAero start menu: the orb, and a two-column glass menu.
// GPL-3.0-or-later.
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.kirigami as Kirigami
import org.kde.plasma.private.kicker as Kicker

PlasmoidItem {
    id: root

    preferredRepresentation: compactRepresentation
    hideOnWindowDeactivate: true
    toolTipMainText: i18n("Start")
    toolTipSubText: i18n("Programs, files and settings")
    Plasmoid.icon: "reviveaero"

    readonly property Kicker.RootModel rootModel: Kicker.RootModel {
        autoPopulate: false
        appletInterface: root
        flat: true
        sorted: true
        showSeparators: false
        showTopLevelItems: true
        showAllApps: true
        showAllAppsCategorized: false
        showRecentApps: false
        showRecentDocs: false
        showPowerSession: false
        showFavoritesPlaceholder: true
        Component.onCompleted: {
            favoritesModel.initForClient("org.reviveaero.startmenu.favorites.instance-" + Plasmoid.id)
            if (favoritesModel.count === 0) {
                favoritesModel.favorites = ["firefox-esr.desktop", "org.kde.dolphin.desktop", "org.kde.konsole.desktop",
                                            "org.kde.kate.desktop", "org.kde.gwenview.desktop", "org.kde.okular.desktop",
                                            "org.kde.kcalc.desktop", "org.kde.discover.desktop"]
            }
        }
    }
    readonly property Kicker.RunnerModel runnerModel: Kicker.RunnerModel {
        appletInterface: root
        favoritesModel: root.rootModel.favoritesModel
        mergeResults: true
    }
    Plasmoid.contextualActions: [
        PlasmaCore.Action {
            text: i18n("Edit Applications…")
            icon.name: "kmenuedit"
            onTriggered: runner.runMenuEditor()
        }
    ]
    readonly property Kicker.ProcessRunner runner: Kicker.ProcessRunner {}

    compactRepresentation: MouseArea {
        id: orb
        hoverEnabled: true
        Layout.minimumWidth: height * 1.16
        Layout.maximumWidth: Layout.minimumWidth
        property bool wasExpanded: false
        onPressed: wasExpanded = root.expanded
        onClicked: root.expanded = !wasExpanded
        Repeater {      // normal, hover and pressed looks cross-fade like a real glow
            model: [{ f: "orb.png", on: true },
                    { f: "orb-hover.png", on: orb.containsMouse || root.expanded },
                    { f: "orb-pressed.png", on: orb.pressed || (root.expanded && !orb.containsMouse) }]
            Image {
                required property var modelData
                anchors.centerIn: parent
                width: orb.height * 1.10; height: width
                source: Qt.resolvedUrl("../images/" + modelData.f)
                sourceSize: Qt.size(192, 192)
                mipmap: true
                opacity: modelData.on ? 1 : 0
                Behavior on opacity { NumberAnimation { duration: Kirigami.Units.longDuration } }
            }
        }
    }

    fullRepresentation: StartMenu {
        plasmoidRoot: root
        Layout.minimumWidth: 452
        Layout.maximumWidth: 452
        Layout.minimumHeight: 568
        Layout.maximumHeight: 568
    }
    Component.onCompleted: rootModel.refresh()
}
