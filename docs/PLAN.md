# ReviveAero — build plan

A Debian 13 ("trixie") live ISO with a complete Frutiger Aero identity — glass, water, sky and
optimism — from power-on to desktop. Every visual piece is original or openly licensed and ships as
its own `.deb`, so it installs and removes cleanly on any Debian 13 Plasma system, not just the ISO.

## Target platform (verified December 2026)

| Piece | Version in Debian 13 | What it means for us |
|---|---|---|
| Plasma | 6.3.6 (stays 6.3 for the life of trixie) | Theme formats are frozen; no surprise API changes |
| Qt / KDE Frameworks | 6.8.2 / 6.13 | Plasmoids, SDDM theme and welcome app target Qt 6 QML |
| Kvantum | 1.1.4 (`qt-style-kvantum`, Qt 5 + Qt 6) | Glossy Qt widgets without writing a C++ style |
| Session | Plasma on Wayland | KWin blur/contrast effects behind panels and glass |
| Installer | Calamares 3.3 | Our branding + settings replace `calamares-settings-debian` |

## Architecture

```
reviveaero/
├── design/                 single source of truth
│   ├── tokens.json         colors, gradients, glass tints, radii, motion
│   ├── logo/               emblem, droplet, symbolic, wordmark (SVG, generated)
│   └── styleboard/         direction mocks (not shipped)
├── packages/               one native Debian source package per component
│   └── reviveaero-*/debian/
├── tools/                  generators and build scripts
├── live-build/             live-build config for the ISO
├── .github/workflows/      debs → ISO → QEMU screenshot pipeline
└── docs/                   plan, asset provenance, contributor notes
```

**Design tokens drive everything.** Colors and gradients are defined once in `design/tokens.json`;
generator scripts (added per phase) emit the KDE color scheme, GTK CSS, Kvantum SVG, Konsole scheme,
GRUB/Plymouth/SDDM colors and the Firefox theme manifest. Changing an aqua shade is a one-line edit.

**Sources stay sources.** Artwork is committed as SVG (plus generator scripts for anything procedural:
wallpapers, sounds, icons) and rendered to PNG/OGG during the package build. That keeps the repo
small, reproducible and in the "preferred form for modification" Debian expects.

**Packages are independent.** `reviveaero-desktop` is a metapackage that depends on every component
and ships the `/etc/xdg` defaults that select them. Each component also works alone (e.g. install only
`reviveaero-icon-theme` on stock Debian). Maintainer scripts only touch what they own and undo it on
removal (Plymouth default theme, GRUB theme drop-in, SDDM drop-in).

## Packages

| Package | Contents | Phase |
|---|---|---|
| `reviveaero-branding` | Emblem, droplet, wordmark, hicolor app icons, tokens | 1 ✅ |
| `reviveaero-plasma-theme` | Plasma desktop theme (glass panels, glossy taskbar, orb launcher), color scheme, global theme + panel layout | 2 ✅ |
| `reviveaero-window-decoration` | Aurorae glass title bars, glowing rounded-rectangle buttons, aqua window glow; Lite variant | 2 ✅ |
| `reviveaero-kvantum-theme` | Glossy buttons, aqua progress bars, glass menus; opaque "Lite" variant | 2 ✅ |
| `reviveaero-gtk-theme` | GTK 3 + GTK 4 CSS matching Kvantum, animated progress shine | 2 ✅ |
| `reviveaero-icon-theme` | 50 glossy skeuomorphic icon designs (79 names), inherits Breeze for gaps | 3 ✅ |
| `reviveaero-cursor-theme` | 25 glass aqua cursors (126 names), animated busy orb, 24–64 px | 3 ✅ |
| `reviveaero-wallpapers` | 9 photo-styled procedural originals, rendered at build time (1080p, 1200p, 4K) | 3 ✅ |
| `reviveaero-sound-theme` | 26 synthesized glassy/watery sounds, built at package time | 3 ✅ |
| `reviveaero-grub-theme` | GRUB menu with glowing orb | 4 |
| `reviveaero-plymouth-theme` | Script-module splash: orb glow + soft light sweep | 4 |
| `reviveaero-sddm-theme` | Glass login panel over sky and water; startup chime | 4 |
| `reviveaero-plasma-widgets` | Glass clock, weather, calendar, system monitor; bubbles wallpaper plugin | 4 |
| `reviveaero-welcome` | First-run app (PySide6 + QML): wallpaper, effects level, tour | 4 |
| `reviveaero-extras` | Konsole scheme, Firefox theme, `reviveaero-effects` toggle, fade defaults | 4 |
| `reviveaero-calamares-settings` | Installer branding, slideshow and module config | 5 |
| `reviveaero-desktop` | Metapackage, `/etc/xdg` defaults, first-login theme seeding | 2 ✅ (grows to 5) |

## How each brief item maps to Plasma 6 reality

- **Glass panels and blur** — Plasma desktop theme SVGs with `mask-*` elements so KWin's Blur and
  Background Contrast effects apply behind panels, popups and the launcher.
- **Round orb launcher** — Kickoff with the emblem as its icon, filling the 44 px taskbar height.
  (Plasma panels can't draw outside their own bounds, so the orb can't overhang the taskbar.)
- **Glass title bars, glowing buttons** — Aurorae (SVG-based KWin decoration), with a `mask` element
  so KWin blurs behind the title bar. Caption buttons are rounded rectangles (minimize and maximize
  in aqua, a wider red close button) with 8 px visible gaps, an inner white rim and a glow on hover.
  QtSvg can't render nested SVGs or clipping, so the frame is drawn once with full SVG features and
  sliced into nine 2× raster pieces embedded in `decoration.svg`; buttons stay pure vector. It is slower than the
  C++ Breeze decoration; if it measures poorly on integrated graphics in phase 6, fallback is a small
  C++ KDecoration plugin.
- **Window glow** — An aqua glow plus soft shadow baked into the active decoration's padding.
- **Smooth fades** — KWin's Fade, Glide and Scale effects with tuned durations in `kwinrc` defaults.
- **Bubble screensaver** — Plasma 6 has no classic screensaver. Idle → lock screen, and the lock
  screen will use our animated **Bubbles** wallpaper plugin. Same plugin is selectable on the desktop.
- **Startup / login sounds** — Startup chime plays when the SDDM greeter appears (QtMultimedia in the
  theme); login chime via Plasma's login notification event; notifications and errors via the
  freedesktop sound theme selected in `kdeglobals`.
- **Firefox theme** — A static theme `.xpi`. Firefox ESR only loads unsigned add-ons if signature
  checks are relaxed, so the plan is to get it signed through addons.mozilla.org (static themes are
  signed automatically); fallback is shipping colors via an enterprise `policies.json`.
- **GTK 4 apps** — libadwaita apps mostly ignore GTK themes (they accept accent colors only). Plain
  GTK 4 and all GTK 3 apps (incl. Firefox) are covered; few libadwaita apps ship on this ISO.

## Theme design decisions (phase 2)

- **Two-tone desktop:** Plasma surfaces (taskbar, launcher, popups, tooltips) are deep-aqua glass with
  white text; application windows are light glass with dark text. Plasma uses one color set for all
  of its surfaces, so a dark taskbar implies dark popups.
- **Plasma theme fallbacks:** only restyled files are shipped; everything else falls back to Breeze.
- **Per-user defaults:** Debian packages may not write to `/etc/skel`, so `reviveaero-desktop` ships a
  run-once XDG autostart script that sets the Kvantum and GTK theme for a user who hasn't chosen one.
- **Kvantum progress shine is static.** Kvantum can't animate a determinate progress bar; the moving
  shine exists in GTK apps (CSS animation), the welcome app and the installer (QML, phases 4–5).

## Assets built at package time (phase 3)

- **Wallpapers** are 3D scenes (`art/blender/`) ray traced at 3840×2160 with Blender Cycles on GitHub
  Actions (push to the `render` branch; results land on `art-masters`). The masters are in git because
  a render takes hours; the package build only resizes them.
- **Sounds** are synthesized by `sounds.py` (numpy) and encoded with oggenc during the build.
- **Cursors** are SVG sources rasterised by librsvg and assembled with xcursorgen during the build;
  the theme registers as an `x-cursor-theme` alternative at low priority (it never overrides a choice).
- **Icons**: 55 rendered masters resampled to nine sizes, plus about 85 glossy toolbar drawings
  (QtSvg-safe SVG). Files are never symlinked: KIconLoader skips symlinked icons.

## Boot, login and widgets (phase 4)

- **GRUB** (`grubtheme.py`): background from the light-ribbon render, the emblem with a
  blurred halo, 9-slice glass menu and selection, droplet and glyph-orb icons per menu class, and
  Open Sans converted with `grub-mkfont`. Installed to `/usr/share/grub/themes/reviveaero` and copied
  to `/boot/grub/themes` by postinst (GRUB may not be able to read `/usr`); enabled through
  `/etc/default/grub.d/reviveaero-theme.cfg`, which only applies while the theme exists.
  Tested in real GRUB under QEMU, BIOS and UEFI.
- **Plymouth** (script module): the orb with a pulsing halo and a light band sweeping across it
  (48 pre-rendered frames), a screen-wide soft sweep, a thin aqua progress line, status text and a
  glass passphrase prompt. Becomes the `default.plymouth` alternative (priority 150), adds `splash`
  to the kernel command line and triggers `update-initramfs`. Tested with real plymouthd.
- **SDDM** (Qt 6 QML): frosted glass panel (QtQuick.Effects MultiEffect blur of the wallpaper), user
  orb, password field, session picker, power buttons, wrong-password shake and an optional chime.
  Selected by `/etc/sddm.conf.d/10-reviveaero.conf` in `reviveaero-desktop`.
- **Shared QML** (`design/qml/`): GlassPanel, OrbButton, GlassField, Avatar, PillButton, GlassSwitch,
  ShineBar, Chime. Copied into the SDDM theme and the welcome app at build time.
- **Widgets**: Glass Clock, Glass Calendar, Glass Weather (Open-Meteo, no API key) and Glass Monitor
  (ksysguard sensors). The **Bubbles** wallpaper plugin is the lock-screen background.
- **Welcome app** (PySide6 + QML): wallpaper, effects, login chime, short tour; shown at login until
  turned off.

## Installer and live image (phase 5)

- **Calamares 3.3** (`reviveaero-calamares-settings`): Debian-style module sequence with three
  `shellprocess` steps (`libexec/install-steps`):
  - *prepare*: dpkg `force-unsafe-io` while installing (undone in *finish*)
  - *target*: installs GRUB for the machine's firmware from packages cached in the image
    (UEFI: `grub-efi-amd64` + signed `shim`/GRUB for Secure Boot; BIOS: `grub-pc`), so no network
    is needed; keeps the initramfs private on encrypted installs; writes the chosen keyboard
    layout to `/etc/xdg/kxkbrc` for Plasma on Wayland; purges the live and installer packages
  - partitioning defaults: ext4 (btrfs, xfs offered), swap file, LUKS1 so GRUB can unlock it
  - glass branding: aqua sidebar, stylesheet, 5-slide slideshow over the wallpapers; versioned QML
    imports load in Calamares built with Qt 5 or Qt 6. Version strings are stamped at build time.
- **Live session**: a boot service (`reviveaero-live.service`) logs user `aero` into Plasma (Wayland), puts
  "Install ReviveAero" on the desktop, and opens the installer at once when booted with
  `reviveaero.install`. The welcome app shows an Install button in the live session.
- **ISO boot menu**: a binary hook replaces live-build's menu with the ReviveAero GRUB theme
  (Start, Safe graphics, Install, More boot options = live-build's original menu, UEFI settings,
  Power off), reusing live-build's kernel options. Tested with real GRUB in QEMU, BIOS and UEFI.
- **Naming**: the system stays Debian underneath (`/etc/os-release` untouched, so updates and
  tools that check for Debian keep working). Plasma's About page shows the ReviveAero logo and
  "ReviveAero x.y" as the variant (`/etc/xdg/kcm-about-distrorc`); GRUB entries and the EFI
  boot entry are named ReviveAero by the installer.
- **Size**: recommends off, curated Plasma + apps list, selected firmware (not the Nvidia GSP
  firmware), xz-compressed squashfs, no apt indexes. CI fails the build at 2 GiB.

## "Reduced effects" toggle

One switch, two places to flip it: the welcome app's Effects page and the command
`reviveaero-effects on|off|auto|status` (both in phase 4). Reduced mode:

- turns off KWin Blur and Background Contrast. Plasma then automatically drops its `translucent/`
  theme set and uses the base set, which is near-opaque glass by design
- switches the window decoration to **ReviveAero Lite** (near-opaque title bars, no blur mask)
- sets the animation speed factor to instant (`AnimationDurationFactor=0`)
- swaps Kvantum to the opaque **ReviveAeroLite** variant
- stops the progress-bar shine (GTK follows Plasma's animation speed) and the lock-screen bubbles

`auto` (the default) is re-checked at every login: reduced mode when KWin reports a software
OpenGL renderer (`llvmpipe`/`softpipe`) or no compositing — which is what a plain QEMU VM gives —
otherwise full glass. Without a running KWin it falls back to the kernel's DRM drivers. Only
ReviveAero's own Kvantum theme and decoration are switched; a user's other choice is left alone.

## ISO build and test pipeline (GitHub Actions)

1. **`debs.yml`** — on every push: builds all packages in a `debian:trixie` container, runs lintian,
   installs and purges them to prove clean removal, uploads the `.deb`s.
2. **`iso.yml`** — manual or on a `v*` tag: builds the `.deb`s, checks every name in the package
   list exists in trixie (fails fast with the missing names), drops the `.deb`s into
   `live-build/config/packages.chroot`, runs `lb build` in a privileged trixie container, keeps the
   build log, fails if the ISO is ≥ 2 GiB, uploads `reviveaero-<version>-amd64.iso` with its
   SHA-256; on tags also attaches both to a GitHub Release.
3. **`qemu-test.yml`** — boots the ISO with KVM in BIOS and UEFI mode, captures screenshots through
   QMP at each stage (GRUB → Plymouth → SDDM → desktop) and uploads them for phase-6 review.

**Size budget:** GitHub release assets must be under 2 GiB per file, so the package list uses
`--apt-recommends false` and a curated Plasma set rather than `task-kde-desktop`. Target ≈ 1.6 GiB.

## Licensing

- Code, scripts, QML, packaging: **GPL-3.0-or-later**
- Artwork, icons, wallpapers, sounds, themes: **CC-BY-SA-4.0**
- Fonts are not bundled: `fonts-open-sans` and `fonts-noto-core` come from Debian.
- No Microsoft or Apple artwork, logos, sounds, or trade dress. `docs/ASSETS.md` records how every
  asset was made (generator script, or hand-drawn SVG) so provenance is auditable.

## Phases

1. **Plan and repo structure** — this document, tokens, logo, style board, packaging pipeline ✅
2. **Plasma, window and app themes** — desktop theme, colors, Aurorae, Kvantum, GTK ✅
3. **Icons, cursors, wallpapers, sounds** ✅
4. **Boot, login and widgets** — GRUB, Plymouth, SDDM, plasmoids, welcome app, extras ✅
5. **live-build config and ISO** — Calamares branding and settings, live session, ISO workflow ✅
   (the first ISO is built by GitHub Actions once the repository is on GitHub)
6. **QEMU boot, screenshots, fixes**

Phases 2–4 are previewed from the actual theme files. Phase 4: GRUB in QEMU, Plymouth with real
plymouthd (X11 renderer), SDDM, widgets and the welcome app in Qt 6 QML with stand-ins for SDDM's
and Plasma's objects. Earlier phases: Plasma and Aurorae pieces painted with QtSvg
(`tools/preview/`), Kvantum rendered by the real Kvantum engine offscreen, GTK by `gtk3-widget-factory`
and `gtk4-widget-factory` under Xvfb.
The first real Plasma screenshots arrive with the phase 5 ISO and phase 6 boot tests.

## Open items

- Real maintainer name/email (placeholder: `maintainers@reviveaero.invalid`). Repository:
  https://github.com/Grunterina3/ReviveAero.
- Kvantum previews use Kvantum 1.0.10 on Qt 5 (what the build machine has); Debian 13 ships 1.1.4
  on Qt 6. Phase 6 screenshots confirm the real thing.
- GTK on Wayland reads its theme through the settings portal; whether Plasma's GTK bridge picks up
  ReviveAero on the very first login is checked in phase 6.
- The Firefox theme is unsigned, so it is shipped but not installed automatically; it needs
  Mozilla's free signing (or a published AMO listing) before it can be a one-click install.
  Firefox already follows the GTK theme by default.
- Widget previews stub Plasma's `PlasmoidItem` and sensor objects; phase 6 checks them in Plasma.
- ReviveAero's own packages are on the ISO but there is no apt repository for them yet, so
  installed systems get Debian updates but not ReviveAero theme updates. A signed repository
  on GitHub Pages is the natural next step.
- Phase 6 checks on real boots: Secure Boot with the signed shim, the installer running as root
  on Wayland (`reviveaero-install`), first-login Kvantum/GTK theming, and the ISO size.
- The Calamares previews use Ubuntu's Calamares 3.3.5 (Qt 5) because Debian's archive is not
  reachable from the build machine; Debian 13 ships 3.3.14 (Qt 6). The slideshow was also
  rendered with Calamares' Qt 6 slideshow module.
