// The menu itself. Left: white pane with pinned programs, "All Programs" and
// search. Right: places and settings on glass, with the user's picture on top.
// GPL-3.0-or-later.
import QtQuick
import QtQuick.Layouts
import QtCore
import org.kde.kirigami as Kirigami
import org.kde.coreaddons as KCoreAddons
import org.kde.plasma.private.sessions as Sessions
import org.kde.plasma.plasma5support as P5Support

FocusScope {
    id: menu
    required property var plasmoidRoot
    property bool allApps: false
    readonly property bool searching: search.text.length > 0
    readonly property bool open: plasmoidRoot.expanded
    onOpenChanged: if (open) { search.text = ""; allApps = false; search.forceActiveFocus() }
    focus: true

    KCoreAddons.KUser { id: user }
    Sessions.SessionManagement { id: session }
    P5Support.DataSource {
        id: exec
        engine: "executable"
        onNewData: (src) => disconnectSource(src)
    }
    function run(cmd) { exec.connectSource(cmd); plasmoidRoot.expanded = false }
    function place(loc) { Qt.openUrlExternally(StandardPaths.writableLocation(loc)); plasmoidRoot.expanded = false }
    function appsModel() {      // the flat "all applications" list is the longest one
        var best = null, r = plasmoidRoot.rootModel
        for (var i = 0; i < r.count; ++i) { var m = r.modelForRow(i); if (m && (!best || m.count > best.count)) best = m }
        return best
    }

    Rectangle {     // the white pane
        id: pane
        x: 2; y: 2; width: 266; height: parent.height - 4
        radius: 5
        color: "#FDFEFF"
        border.color: "#1B4F78"
        Rectangle { anchors { fill: parent; margins: 1 } radius: 4; color: "transparent"; border.color: "#FFFFFF" }
        Rectangle {     // pale aqua foot under the search box
            anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 1 }
            height: 50; radius: 4
            gradient: Gradient { GradientStop { position: 0; color: "#EAF6FD" } GradientStop { position: 1; color: "#CFE7F6" } }
            Rectangle { width: parent.width; height: 1; color: "#B9D6E8" }
        }

        ListView {
            id: list
            anchors { fill: parent; margins: 6; bottomMargin: 94 }
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            model: menu.searching ? plasmoidRoot.runnerModel.modelForRow(0)
                                  : (menu.allApps ? menu.appsModel() : plasmoidRoot.rootModel.favoritesModel)
            currentIndex: menu.searching ? 0 : -1
            readonly property bool small: menu.allApps || menu.searching
            delegate: Item {
                id: row
                required property int index
                required property var model
                width: list.width; height: list.small ? 26 : 46
                function go() { list.model.trigger(index, "", null); plasmoidRoot.expanded = false }
                MenuGlow { anchors.fill: parent; visible: ma.containsMouse || row.ListView.isCurrentItem; strong: ma.containsMouse }
                Kirigami.Icon {
                    id: ic
                    x: 6; anchors.verticalCenter: parent.verticalCenter
                    width: list.small ? 18 : 36; height: width
                    source: row.model.decoration
                }
                Text {
                    anchors { left: ic.right; leftMargin: 9; right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter }
                    text: row.model.display
                    elide: Text.ElideRight
                    color: "#12293B"; font.pixelSize: 13
                }
                MouseArea { id: ma; anchors.fill: parent; hoverEnabled: true; onClicked: row.go() }
            }
            Rectangle {     // slim scroll mark
                visible: list.contentHeight > list.height
                anchors.right: parent.right; width: 5; radius: 3; color: "#7FC4EA"
                y: list.visibleArea.yPosition * list.height; height: Math.max(24, list.visibleArea.heightRatio * list.height)
            }
        }

        Rectangle { x: 14; width: parent.width - 28; height: 1; color: "#D3E3EE"; y: parent.height - 88 }
        Item {      // All Programs / Back
            x: 6; y: parent.height - 84; width: parent.width - 12; height: 30
            visible: !menu.searching
            MenuGlow { anchors.fill: parent; visible: am.containsMouse; strong: true }
            Canvas {
                id: tri
                x: 14; anchors.verticalCenter: parent.verticalCenter; width: 10; height: 12
                rotation: menu.allApps ? 180 : 0
                onPaint: { var c = getContext("2d"); c.fillStyle = "#2F8A12"; c.beginPath(); c.moveTo(1, 0); c.lineTo(9, 6); c.lineTo(1, 12); c.fill() }
            }
            Text { x: 34; anchors.verticalCenter: parent.verticalCenter; text: menu.allApps ? i18n("Back") : i18n("All Programs"); color: "#12293B"; font.pixelSize: 13; font.weight: Font.DemiBold }
            MouseArea { id: am; anchors.fill: parent; hoverEnabled: true; onClicked: { menu.allApps = !menu.allApps; list.positionViewAtBeginning() } }
        }

        Rectangle {     // search
            x: 9; y: parent.height - 41; width: parent.width - 18; height: 31
            radius: 4; color: "#FFFFFF"; border.color: search.activeFocus ? "#3AA5DE" : "#8FB2C9"
            Rectangle { x: 1; y: 1; width: parent.width - 2; height: 5; radius: 3
                        gradient: Gradient { GradientStop { position: 0; color: "#DCE8F0" } GradientStop { position: 1; color: "#00FFFFFF" } } }
            TextInput {
                id: search
                anchors { fill: parent; leftMargin: 10; rightMargin: 32 }
                verticalAlignment: TextInput.AlignVCenter
                focus: true; clip: true; color: "#12293B"; selectByMouse: true; font.pixelSize: 13
                selectionColor: "#3AA5DE"
                onTextChanged: plasmoidRoot.runnerModel.query = text
                Keys.onReturnPressed: if (list.currentItem) list.currentItem.go()
                Keys.onEscapePressed: if (text.length) text = ""; else plasmoidRoot.expanded = false
                Keys.onDownPressed: list.incrementCurrentIndex()
                Keys.onUpPressed: list.decrementCurrentIndex()
                Text { anchors.verticalCenter: parent.verticalCenter; visible: !search.text.length; text: i18n("Search programs and files"); color: "#7A93A5"; font.pixelSize: 13; font.italic: true }
            }
            Kirigami.Icon { anchors { right: parent.right; rightMargin: 7; verticalCenter: parent.verticalCenter } width: 17; height: 17; source: "edit-find"; color: "#2C7DB0" }
        }
    }

    Item {      // ---------------------------------------------- right column
        id: side
        anchors { left: pane.right; leftMargin: 6; right: parent.right; rightMargin: 2; top: parent.top; bottom: parent.bottom }

        Item {      // framed picture; shows the icon of whatever is hovered
            id: pic
            width: 64; height: 64; y: 6; anchors.horizontalCenter: parent.horizontalCenter
            property string hoverIcon: ""
            Rectangle {
                anchors.fill: parent; radius: 8
                opacity: pic.hoverIcon === "" ? 1 : 0
                Behavior on opacity { NumberAnimation { duration: 160 } }
                border.color: "#0A3456"
                gradient: Gradient { GradientStop { position: 0; color: "#F4FCFF" } GradientStop { position: .5; color: "#A9DDF5" } GradientStop { position: .51; color: "#6FBCE4" } GradientStop { position: 1; color: "#BCE8FA" } }
                Rectangle { anchors { fill: parent; margins: 6 } color: "#1E7FC0"; border.color: "#0A3456"; clip: true
                    Image { anchors { fill: parent; margins: 1 } source: Qt.resolvedUrl("../images/user.png"); fillMode: Image.PreserveAspectCrop; mipmap: true }
                    Image { anchors { fill: parent; margins: 1 } source: user.faceIconUrl; fillMode: Image.PreserveAspectCrop; mipmap: true; visible: status === Image.Ready } }
            }
            Kirigami.Icon { anchors.fill: parent; source: pic.hoverIcon; opacity: pic.hoverIcon === "" ? 0 : 1; Behavior on opacity { NumberAnimation { duration: 160 } } }
        }

        Column {
            anchors { top: pic.bottom; topMargin: 8; left: parent.left; right: parent.right }
            Repeater {
                model: [
                    { t: user.fullName || user.loginName, i: "user-home", f: () => menu.place(StandardPaths.HomeLocation), b: true },
                    { t: i18n("Documents"), i: "folder-documents", f: () => menu.place(StandardPaths.DocumentsLocation) },
                    { t: i18n("Pictures"), i: "folder-pictures", f: () => menu.place(StandardPaths.PicturesLocation) },
                    { t: i18n("Music"), i: "folder-music", f: () => menu.place(StandardPaths.MusicLocation) },
                    { t: i18n("Downloads"), i: "folder-download", f: () => menu.place(StandardPaths.DownloadLocation) },
                    { sep: true },
                    { t: i18n("Computer"), i: "computer", f: () => menu.run("dolphin /") },
                    { t: i18n("Network"), i: "folder-network", f: () => menu.run("dolphin remote:/") },
                    { sep: true },
                    { t: i18n("System Settings"), i: "preferences-system", f: () => menu.run("systemsettings") },
                    { t: i18n("Get Programs"), i: "system-software-install", f: () => menu.run("plasma-discover") },
                    { t: i18n("Personalize"), i: "preferences-desktop-wallpaper", f: () => menu.run("reviveaero-welcome --page wallpaper") },
                    { t: i18n("About This System"), i: "help-browser", f: () => menu.run("kinfocenter") }
                ]
                Item {
                    id: link
                    required property var modelData
                    width: parent.width; height: modelData.sep ? 9 : 31
                    Rectangle { visible: !!link.modelData.sep; y: 4; x: 10; width: parent.width - 20; height: 1; color: Qt.rgba(0, .12, .24, .45) }
                    Rectangle { visible: !!link.modelData.sep; y: 5; x: 10; width: parent.width - 20; height: 1; color: Qt.rgba(1, 1, 1, .28) }
                    Rectangle {     // glass highlight
                        anchors.fill: parent; radius: 4; opacity: lm.containsMouse ? 1 : 0; visible: !link.modelData.sep
                        Behavior on opacity { NumberAnimation { duration: 120 } }
                        border.color: Qt.rgba(0, .10, .20, .55)
                        gradient: Gradient { GradientStop { position: 0; color: Qt.rgba(1, 1, 1, .42) } GradientStop { position: .49; color: Qt.rgba(1, 1, 1, .16) } GradientStop { position: .5; color: Qt.rgba(.35, .85, 1, .14) } GradientStop { position: 1; color: Qt.rgba(.55, .93, 1, .50) } }
                        Rectangle { anchors { fill: parent; margins: 1 } radius: 3; color: "transparent"; border.color: Qt.rgba(1, 1, 1, .45) }
                    }
                    Text {
                        visible: !link.modelData.sep
                        anchors { left: parent.left; leftMargin: 11; right: parent.right; rightMargin: 6; verticalCenter: parent.verticalCenter }
                        text: link.modelData.t || ""; elide: Text.ElideRight
                        color: "white"; style: Text.Raised; styleColor: Qt.rgba(0, .10, .22, .65)
                        font.pixelSize: 13; font.weight: link.modelData.b ? Font.DemiBold : Font.Normal
                    }
                    MouseArea { id: lm; anchors.fill: parent; enabled: !link.modelData.sep; hoverEnabled: true
                                onContainsMouseChanged: pic.hoverIcon = containsMouse ? link.modelData.i : (pic.hoverIcon === link.modelData.i ? "" : pic.hoverIcon)
                                onClicked: link.modelData.f() }
                }
            }
        }

        Row {       // power
            anchors { bottom: parent.bottom; bottomMargin: 10; horizontalCenter: parent.horizontalCenter }
            GlossKey { width: 104; text: i18n("Shut down"); warm: true; onClicked: { plasmoidRoot.expanded = false; session.requestShutdown() } }
            GlossKey { width: 26; text: "\u25B8"; onClicked: more.visible = !more.visible }
        }
        Rectangle {     // the little power list
            id: more
            visible: false
            anchors { bottom: parent.bottom; bottomMargin: 44; right: parent.right; rightMargin: 4 }
            width: 132; height: mcol.height + 8; radius: 4; color: "#FDFEFF"; border.color: "#1B4F78"
            Column {
                id: mcol
                x: 4; y: 4; width: parent.width - 8
                Repeater {
                    model: [{ t: i18n("Lock"), f: () => session.lock() }, { t: i18n("Log off"), f: () => session.requestLogout() },
                            { t: i18n("Sleep"), f: () => session.suspend() }, { t: i18n("Restart"), f: () => session.requestReboot() }]
                    Item {
                        required property var modelData
                        width: mcol.width; height: 25
                        MenuGlow { anchors.fill: parent; visible: pm.containsMouse; strong: true }
                        Text { x: 10; anchors.verticalCenter: parent.verticalCenter; text: parent.modelData.t; color: "#12293B"; font.pixelSize: 13 }
                        MouseArea { id: pm; anchors.fill: parent; hoverEnabled: true; onClicked: { more.visible = false; plasmoidRoot.expanded = false; parent.modelData.f() } }
                    }
                }
            }
        }
    }
}
