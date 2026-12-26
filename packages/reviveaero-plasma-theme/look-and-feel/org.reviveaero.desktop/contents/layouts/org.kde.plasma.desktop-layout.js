// ReviveAero default desktop: a glass taskbar with the orb start menu, labelled
// task buttons, the tray and the clock; gadgets down the right-hand side.
// Used by Plasma when a user logs in for the first time.

var panel = new Panel;
panel.location = "bottom";
panel.height = 48;
panel.floating = false;
panel.hiding = "none";
panel.alignment = "center";

panel.addWidget("org.reviveaero.startmenu");

var tasks = panel.addWidget("org.kde.plasma.taskmanager");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("maxStripes", 1);
tasks.writeConfig("showOnlyCurrentDesktop", false);
tasks.writeConfig("launchers", ["applications:firefox-esr.desktop", "applications:org.kde.dolphin.desktop"]);

panel.addWidget("org.kde.plasma.marginsseparator");
panel.addWidget("org.kde.plasma.systemtray");

var clock = panel.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateFormat", "shortDate");
clock.writeConfig("autoFontAndSize", false);
clock.writeConfig("fontFamily", "Open Sans");
clock.writeConfig("fontSize", 9);

panel.addWidget("org.kde.plasma.showdesktop");

// Wallpaper on every screen; gadgets on the first one, if there is room.
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file:///usr/share/wallpapers/ReviveAero-MorningHills/");
    if (d.screen !== 0) continue;
    var g = screenGeometry(d.screen);
    if (g.width < 1200 || g.height < 700) continue;
    var x = g.width - 244;
    d.addWidget("org.reviveaero.glassclock", x + 20, 16, 180, 180);
    d.addWidget("org.reviveaero.glasscalendar", x, 212, 224, 244);
    d.addWidget("org.reviveaero.glassmonitor", x, 472, 224, 104);
}
