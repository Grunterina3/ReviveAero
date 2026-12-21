// ReviveAero default desktop: one glass taskbar along the bottom with the
// orb launcher, labelled task buttons, the system tray and the clock.
// Used by Plasma when a user logs in for the first time.

var panel = new Panel;
panel.location = "bottom";
panel.height = 44;
panel.floating = false;
panel.hiding = "none";
panel.alignment = "center";

var orb = panel.addWidget("org.kde.plasma.kickoff");
orb.currentConfigGroup = ["General"];
orb.writeConfig("icon", "reviveaero");

var tasks = panel.addWidget("org.kde.plasma.taskmanager");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("maxStripes", 1);
tasks.writeConfig("showOnlyCurrentDesktop", false);

panel.addWidget("org.kde.plasma.marginsseparator");
panel.addWidget("org.kde.plasma.systemtray");

var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateFormat", "shortDate");

panel.addWidget("org.kde.plasma.showdesktop");

// Desktop wallpaper: Morning Hills (reviveaero-wallpapers).
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file:///usr/share/wallpapers/ReviveAero-MorningHills/");
}
