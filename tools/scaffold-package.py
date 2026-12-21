#!/usr/bin/env python3
"""Create (or refresh) the debian/ packaging for every ReviveAero package.

Package metadata lives in PACKAGES below. Re-running only rewrites debian/control,
debian/rules, debian/source/format and debian/copyright; it never touches a
package's changelog after creation, its .install file, or its maintainer scripts.

Usage: tools/scaffold-package.py [package-name ...]   (default: all)
"""
import pathlib, sys, textwrap, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAINT = "ReviveAero Maintainers <maintainers@reviveaero.invalid>"   # TODO: real address
VERSION = "0.1.0"
STD = "4.7.2"
HOMEPAGE = "https://github.com/Grunterina3/ReviveAero"                    # TODO: real repo URL

ART = "CC-BY-SA-4.0"
CODE = "GPL-3.0-or-later"

# name: (section, depends, recommends, short description, long description, licenses)
PACKAGES = {
  "reviveaero-branding": ("misc", "", "",
    "ReviveAero logos and distribution identity",
    "Glass-orb emblem, droplet mark and wordmark in SVG and PNG, plus the\n"
    "os-release identity used by the rest of the system.", [ART, CODE]),
  "reviveaero-plasma-theme": ("kde", "plasma-workspace (>= 4:6.3), reviveaero-branding",
    "reviveaero-window-decoration, reviveaero-kvantum-theme, reviveaero-icon-theme,\n    reviveaero-cursor-theme, reviveaero-wallpapers, reviveaero-sound-theme, fonts-open-sans",
    "ReviveAero glass Plasma theme, colors and global theme",
    "Translucent blurred Plasma panels with a glossy taskbar and orb launcher,\n"
    "the ReviveAero color scheme and a Plasma global theme (look-and-feel)\n"
    "that ties all ReviveAero components together.", [ART, CODE]),
  "reviveaero-window-decoration": ("kde", "kwin-style-aurorae | kwin-common", "",
    "ReviveAero glass window decorations for KWin",
    "Aurorae decoration with blurred glass title bars, an aqua glow around\n"
    "the active window and rounded-rectangle caption buttons that glow on\n"
    "hover. Includes ReviveAero Lite, a near-opaque variant for reduced\n"
    "effects.", [ART]),
  "reviveaero-kvantum-theme": ("kde", "qt-style-kvantum", "",
    "ReviveAero Kvantum theme for Qt applications",
    "Glossy gradient buttons, aqua progress bars and glass menus for Qt 6\n"
    "applications, with a reduced-effects (opaque) variant.", [ART]),
  "reviveaero-gtk-theme": ("gnome", "", "",
    "ReviveAero GTK 3/4 theme",
    "Matching glossy theme for GTK 3 and GTK 4 applications such as Firefox.\n"
    "Layers ReviveAero styling over GTK's built-in theme.", [ART]),
  "reviveaero-icon-theme": ("misc", "hicolor-icon-theme, breeze-icon-theme", "",
    "ReviveAero glossy icon theme",
    "Skeuomorphic, saturated icons with reflections and soft shadows for\n"
    "folders, file types, core apps and devices. Falls\n"
    "back to Breeze for icons not yet drawn.", [ART]),
  "reviveaero-cursor-theme": ("misc", "", "",
    "ReviveAero glass cursor theme",
    "Glassy aqua pointers with white rims and soft shadows, an animated glass\n"
    "busy orb, and badges for help, forbidden, copy and link. XCursor format\n"
    "at 24, 32, 48 and 64 px; registered as an x-cursor-theme alternative.", [ART, CODE]),
  "reviveaero-wallpapers": ("misc", "", "",
    "original sky, water and bubble wallpapers",
    "Eight original, photo-styled wallpapers rendered from C sources at build\n"
    "time: Morning Hills, Dewdrops, Rising Bubbles, Aqua Bokeh, Above the\n"
    "Clouds, Coral Lagoon, Aurora and Ocean Horizon. 1080p, 1200p and 4K.", [ART, CODE]),
  "reviveaero-sound-theme": ("sound", "", "",
    "glassy, watery chimes for system events",
    "Original glassy, watery chimes for startup, login, notifications and\n"
    "errors, synthesized at build time (no samples). Follows the freedesktop\n"
    "sound theme specification.", [ART, CODE]),
  "reviveaero-grub-theme": ("admin", "grub-common", "",
    "glowing-orb boot menu theme for GRUB",
    "Boot menu theme with the glowing ReviveAero orb.", [ART, CODE]),
  "reviveaero-plymouth-theme": ("misc", "plymouth, plymouth-label", "",
    "ReviveAero Plymouth boot splash",
    "Boot splash with a glowing orb and a soft light sweep.", [ART, CODE]),
  "reviveaero-sddm-theme": ("kde", "sddm (>= 0.21), qml6-module-qtquick-controls, qml6-module-qtmultimedia", "",
    "ReviveAero SDDM login theme",
    "Glass login panel over a sky-and-water background, with startup chime.", [ART, CODE]),
  "reviveaero-plasma-widgets": ("kde", "plasma-workspace (>= 4:6.3)", "",
    "ReviveAero glass desktop widgets",
    "Glass clock, weather, calendar and system monitor widgets, plus the\n"
    "animated bubbles wallpaper plugin used on the lock screen.", [ART, CODE]),
  "reviveaero-welcome": ("utils", "python3, python3-pyside6.qtquick", "",
    "ReviveAero welcome app",
    "First-run app to pick a wallpaper, toggle reduced effects and learn the\n"
    "basics.", [CODE, ART]),
  "reviveaero-extras": ("misc", "", "konsole",
    "ReviveAero extras: Konsole scheme, Firefox theme, effects toggle",
    "Konsole color scheme, Firefox theme, smooth fade defaults and the\n"
    "reviveaero-effects command that switches reduced effects on and off.", [CODE, ART]),
  "reviveaero-calamares-settings": ("admin", "calamares, reviveaero-branding", "",
    "ReviveAero installer branding and settings",
    "Calamares branding (slideshow, colors, logo) and module settings for\n"
    "installing ReviveAero.", [CODE, ART]),
  "reviveaero-desktop": ("metapackages", None, None,
    "ReviveAero desktop (metapackage and defaults)",
    "Installs every ReviveAero component and the system-wide defaults in\n"
    "/etc/xdg that select them. Removing this package returns new users to\n"
    "stock Plasma defaults; installed components can be removed one by one.", [CODE]),
}

EXTRA_BUILD_DEPS = {
    "reviveaero-branding": "librsvg2-bin",
    "reviveaero-wallpapers": "python3, python3-pil",
    "reviveaero-cursor-theme": "python3, librsvg2-bin, x11-apps",
    "reviveaero-sound-theme": "python3, python3-numpy, vorbis-tools",
}

COMPONENTS = [p for p in PACKAGES if p not in ("reviveaero-desktop", "reviveaero-calamares-settings")]
LICENSE_TEXT = {
    CODE: "This program is free software: you can redistribute it and/or modify\n"
          "it under the terms of the GNU General Public License as published by\n"
          "the Free Software Foundation, either version 3 of the License, or\n"
          "(at your option) any later version.\n.\n"
          "On Debian systems, the complete text of the GNU General Public\n"
          "License version 3 can be found in \"/usr/share/common-licenses/GPL-3\".",
    ART: "Creative Commons Attribution-ShareAlike 4.0 International.\n"
         "The full legal code is in LICENSES/CC-BY-SA-4.0.txt in the source\n"
         "and at https://creativecommons.org/licenses/by-sa/4.0/legalcode",
}


def control(name, meta):
    section, dep, rec, short, long, _ = meta
    if name == "reviveaero-desktop":
        dep = ",\n         ".join(f"{p} (>= ${{binary:Version}})" for p in COMPONENTS) + \
              ",\n         fonts-open-sans, fonts-noto-core, plasma-desktop, kwin-wayland, sddm"
        rec = "reviveaero-calamares-settings"
    deps = "${misc:Depends}" + (f", {dep}" if dep else "")
    long = "\n".join(" " + (l if l.strip() else ".") for l in long.splitlines())
    bd = (", " + EXTRA_BUILD_DEPS[name]) if name in EXTRA_BUILD_DEPS else ""
    return textwrap.dedent(f"""\
        Source: {name}
        Section: {section}
        Priority: optional
        Maintainer: {MAINT}
        Build-Depends: debhelper-compat (= 13){bd}
        Standards-Version: {STD}
        Homepage: {HOMEPAGE}
        Rules-Requires-Root: no

        Package: {name}
        Architecture: all
        Multi-Arch: foreign
        Depends: {deps}
        """) + (f"Recommends: {rec}\n" if rec else "") + f"Description: {short}\n{long}\n"


def copyright_(name, meta):
    lic = meta[5]
    year = datetime.date.today().year
    out = ["Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/",
           f"Upstream-Name: {name}", f"Source: {HOMEPAGE}", "",
           "Files: *", f"Copyright: {year} ReviveAero contributors", f"License: {lic[0]}", ""]
    if len(lic) > 1:
        globs = "debian/* bin/* *.py *.sh *.qml *.js" if lic[1] == CODE else "assets/* _design/*"
        out += [f"Files: {globs}", f"Copyright: {year} ReviveAero contributors", f"License: {lic[1]}", ""]
    for l in dict.fromkeys(lic):
        out += [f"License: {l}"] + [" " + x if x != "." else " ." for x in LICENSE_TEXT[l].splitlines()] + [""]
    return "\n".join(out)


def main(names):
    for name in names or PACKAGES:
        meta = PACKAGES[name]
        d = ROOT / "packages" / name / "debian"
        (d / "source").mkdir(parents=True, exist_ok=True)
        (d / "control").write_text(control(name, meta))
        (d / "copyright").write_text(copyright_(name, meta))
        (d / "source" / "format").write_text("3.0 (native)\n")
        rules = d / "rules"
        if not rules.exists():          # packages may customise rules; never overwrite
            rules.write_text("#!/usr/bin/make -f\n%:\n\tdh $@\n")
            rules.chmod(0o755)
        cl = d / "changelog"
        if not cl.exists():
            date = datetime.datetime.now(datetime.timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
            cl.write_text(f"{name} ({VERSION}) trixie; urgency=medium\n\n"
                          f"  * Initial scaffold (phase 1).\n\n -- {MAINT}  {date}\n")
        readme = ROOT / "packages" / name / "README.md"
        if not readme.exists():
            readme.write_text(f"# {name}\n\n{meta[3]}.\n\n{meta[4]}\n")
        print("scaffolded", name)


if __name__ == "__main__":
    main(sys.argv[1:])
