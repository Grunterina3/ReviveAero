# reviveaero-calamares-settings

Installer settings and branding for the ReviveAero live image (Calamares 3.3).

- `calamares/settings.conf`, `calamares/modules/*.conf`: module sequence and settings
- `calamares/branding/reviveaero/`: sidebar colors, stylesheet, glass slideshow
  (`show.qml`, slideshow API 2, Qt 5/6 compatible); images are rendered at build
  time by `brandimg.py` from `design/logo`
- `libexec/install-steps`: steps run by `shellprocess` (BIOS→grub-pc switch from a
  cached .deb, LUKS initramfs permissions, Plasma keyboard layout, purge live tools)
- `bin/reviveaero-install`: starts Calamares as root on the live user's display
- `libexec/live-session`, run by `reviveaero-live.service` on live boots only: SDDM autologin, desktop icon,
  and `reviveaero.install` boot option

Preview: `tools/preview/slideshow-preview.py`.
