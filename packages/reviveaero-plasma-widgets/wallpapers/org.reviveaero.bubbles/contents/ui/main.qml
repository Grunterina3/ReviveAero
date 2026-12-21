// ReviveAero Bubbles wallpaper plugin (used on the lock screen): a wallpaper
// image with glass bubbles rising over it. Static when animations are off.
// GPL-3.0-or-later.
import QtQuick
import org.kde.plasma.plasmoid

WallpaperItem {
    id: root
    readonly property string image: root.configuration.Image || "/usr/share/wallpapers/ReviveAero-RisingBubbles/contents/images/1920x1080.jpg"

    Rectangle { anchors.fill: parent; color: "#0B4C78" }
    Image {
        anchors.fill: parent
        source: root.width > 2400 ? root.image.replace("1920x1080", "3840x2160") : root.image
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
    }
    BubbleField {
        anchors.fill: parent
        count: root.configuration.Count
        animate: root.configuration.Animate
    }
}
