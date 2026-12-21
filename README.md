# ReviveAero

A Debian 13 live distribution with a complete Frutiger Aero look — glass, water, sky and optimism —
from the boot menu to the desktop. KDE Plasma 6 on Wayland, Calamares installer, and every visual
piece packaged as its own removable `.deb`.

![Style board](design/styleboard/styleboard.png)

*Phase 1 direction mock — not a screenshot.*

## Status

| Phase | | |
|---|---|---|
| 1 | Plan and repo structure | ✅ done |
| 2 | Plasma, window and app themes | next |
| 3 | Icons, cursors, wallpapers, sounds | |
| 4 | Boot, login and widgets | |
| 5 | live-build config and ISO | |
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
python3 tools/make-logo.py design/logo
python3 tools/make-styleboard.py design/tokens.json design/logo/reviveaero-emblem.svg design/styleboard/styleboard.svg
```

## License

Code and packaging: GPL-3.0-or-later. Artwork, sounds and themes: CC-BY-SA-4.0.
All assets are original; see [docs/ASSETS.md](docs/ASSETS.md).
