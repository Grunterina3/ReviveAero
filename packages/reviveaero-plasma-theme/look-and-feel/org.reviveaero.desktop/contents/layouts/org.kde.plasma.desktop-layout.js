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
    var x = g.width - 236;
    d.addWidget("org.reviveaero.glassclock", x + 20, 20, 180, 212);
    d.addWidget("org.reviveaero.glasscalendar", x, 244, 220, 220);
    if (g.height >= 850) d.addWidget("org.reviveaero.glassmonitor", x - 40, 476, 260, 112);
}
