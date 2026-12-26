# ReviveAero

A Debian 13 live distribution with a complete Frutiger Aero look — glass, water, sky and optimism —
from the boot menu to the desktop. KDE Plasma 6 on Wayland, Calamares installer, and every visual
piece packaged as its own removable `.deb`.

![Desktop](docs/previews/desktop.jpg)

![Glass windows](docs/previews/windows.jpg)

| Boot menu | Boot splash | Login | Lock screen |
|---|---|---|---|
| ![Boot menu](docs/previews/boot-menu.jpg) | ![Splash](docs/previews/splash.jpg) | ![Login](docs/previews/login.jpg) | ![Lock screen](docs/previews/lock.jpg) |

*Screenshots of the 0.6.0 ISO running in QEMU.*

![Wallpapers](docs/previews/wallpapers.jpg)

To switch between full glass and reduced effects: `reviveaero-effects on|off|auto`, or the
welcome app's Effects page.

## Status

| Phase | | |
|---|---|---|
| 1 | Plan and repo structure | ✅ done |
| 2 | Plasma, window and app themes | ✅ done |
| 3 | Icons, cursors, wallpapers, sounds | ✅ done |
| 4 | Boot, login and widgets | ✅ done |
| 5 | live-build config and ISO | ✅ done (ISO builds on GitHub Actions) |
| 6 | QEMU boot tests and fixes | ✅ live session boots on BIOS and UEFI; installing to disk not tested yet |

See [docs/PLAN.md](docs/PLAN.md) for the full plan.

## Building

Packages (any Debian/Ubuntu machine with `debhelper`, `librsvg2-bin`):

```sh
tools/build-debs.sh            # all packages → out/debs/
LINTIAN=1 tools/build-debs.sh  # plus lintian
```

ISO: push the repository to GitHub and run **Actions → Build ISO → Run workflow** (about
30–60 minutes). The ISO appears under the run's artifacts; pushing a tag such as `v0.5.0`
also publishes it as a release. Locally, on Debian 13 as root:

```sh
tools/build-debs.sh
cp out/debs/*.deb live-build/config/packages.chroot/
cd live-build && lb config && lb build
```

Try it in a virtual machine: `qemu-system-x86_64 -m 4096 -smp 2 -enable-kvm -cdrom reviveaero-*.iso`
(add `-bios /usr/share/ovmf/OVMF.fd` for UEFI). Write it to a USB stick with any image writer.

## Regenerating artwork

```sh
tools/gen-all.sh          # every theme, from design/tokens.json
python3 tools/make-emblem.py   # start button, wordmark, boot background from the 3D masters
art/render-all.sh hills        # ray trace a wallpaper (needs: pip install bpy opencv-python-headless scipy)
python3 art/blender/icons3d.py art/icons 384 36 folder   # one icon master
```

## License

Code and packaging: GPL-3.0-or-later. Artwork, sounds and themes: CC-BY-SA-4.0.
All assets are original; see [docs/ASSETS.md](docs/ASSETS.md).
