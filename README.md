# ReviveAero

A Debian 13 live distribution with a complete Frutiger Aero look — glass, water, sky and optimism —
from the boot menu to the desktop. KDE Plasma 6 on Wayland, Calamares installer, and every visual
piece packaged as its own removable `.deb`.

![Desktop preview](docs/previews/desktop-full.png)

*Phase 2 preview rendered from the theme files (QtSvg + real Kvantum), not yet a Plasma screenshot.*

| Boot | Login | Lock screen |
|---|---|---|
| ![GRUB](docs/previews/grub.jpg) | ![SDDM](docs/previews/sddm-login.jpg) | ![Lock screen](docs/previews/lockscreen.jpg) |

To switch between full glass and reduced effects: `reviveaero-effects on|off|auto`, or the
welcome app's Effects page.

## Status

| Phase | | |
|---|---|---|
| 1 | Plan and repo structure | ✅ done |
| 2 | Plasma, window and app themes | ✅ done |
| 3 | Icons, cursors, wallpapers, sounds | ✅ done |
| 4 | Boot, login and widgets | ✅ done |
| 5 | live-build config and ISO | next |
| 6 | QEMU boot tests and fixes | |

See [docs/PLAN.md](docs/PLAN.md) for the full plan.

## Building

Packages (any Debian/Ubuntu machine with `debhelper`, `librsvg2-bin`):

```sh
tools/build-debs.sh            # all packages → out/debs/
LINTIAN=1 tools/build-debs.sh  # plus lintian
```

ISO: run the **Build ISO** workflow in GitHub Actions, or locally on Debian 13 as root:

```sh
tools/build-debs.sh
cp out/debs/*.deb live-build/config/packages.chroot/
cd live-build && lb config && lb build
```

## Regenerating artwork

```sh
tools/gen-all.sh          # every theme, from design/tokens.json
python3 tools/make-logo.py design/logo
tools/wallpapers/render.sh hills 1600 1000 /tmp/hills.png   # any of packages/reviveaero-wallpapers/src/*.c
python3 tools/make-styleboard.py design/tokens.json design/logo/reviveaero-emblem.svg design/styleboard/styleboard.svg /tmp/hills.png
```

## License

Code and packaging: GPL-3.0-or-later. Artwork, sounds and themes: CC-BY-SA-4.0.
All assets are original; see [docs/ASSETS.md](docs/ASSETS.md).
