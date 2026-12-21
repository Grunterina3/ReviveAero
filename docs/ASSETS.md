# Asset provenance

Every shipped asset is listed here with how it was made. Nothing is traced from or derived from
Microsoft, Apple or other proprietary artwork, logos, sounds or fonts.

| Asset | Made by | Source of truth | License |
|---|---|---|---|
| Emblem, droplet, symbolic mark, wordmark | Drawn from SVG primitives in code | `tools/make-logo.py` | CC-BY-SA-4.0 |
| Style board (not shipped) | SVG composition from tokens | `tools/make-styleboard.py` | CC-BY-SA-4.0 |
| Wordmark typeface | Open Sans (Debian `fonts-open-sans`, OFL-1.1); not bundled | — | OFL-1.1 |

| Plasma theme SVGs, color schemes | Gradients and shapes from tokens | `tools/gen-plasma-theme.py`, `tools/gen-colors.py` | CC-BY-SA-4.0 |
| Aurorae decorations and buttons | Drawn in SVG; frame rasterised by librsvg and sliced | `tools/gen-aurorae.py` | CC-BY-SA-4.0 |
| Kvantum themes | Drawn from tokens | `tools/gen-kvantum.py` | CC-BY-SA-4.0 |
| GTK 3/4 CSS | Written from tokens; imports GTK's own built-in theme at runtime (not copied) | `tools/gen-gtk.py` | CC-BY-SA-4.0 |
| Global theme layout + defaults | Hand-written | `packages/reviveaero-plasma-theme/look-and-feel/` | GPL-3.0-or-later |
| Previews in `docs/previews/` (not shipped except the look-and-feel thumbnails) | Rendered from the theme files | `tools/preview/` | CC-BY-SA-4.0 |

| Glass streak texture (window frames, panels, menus, glass panels) | Procedural, seamless | `tools/make-streaks.py` → `design/textures/glass-streaks.png` | CC-BY-SA-4.0 |
| Wallpapers (Morning Hills, Dewdrops, Rising Bubbles, Aqua Bokeh, Above the Clouds, Coral Lagoon, Aurora, Ocean Horizon, Garden Skyline) | Fully procedural renders in C: noise-based clouds, grass, water and caustics, drawn blades, modelled reef fish (shaded bodies, scales, rayed fins), invented glass-and-garden towers, simulated bloom, refraction and thin-film colour. No photographs or third-party images; fish are generic reef-fish types, not characters, and no tower copies a real building. | `design/scenes/*.c` | GPL-3.0-or-later (code), CC-BY-SA-4.0 (images) |
| Icon theme (folders, file types, apps, devices, trash, start-here) | Drawn from primitives in code | `tools/gen-icons.py` | CC-BY-SA-4.0 |
| Cursor theme | Drawn from primitives in code, rasterised at build time | `packages/reviveaero-cursor-theme/cursors.py` | CC-BY-SA-4.0 |
| Sound theme | Synthesized from sine partials and noise; generated reverb. No samples or recordings. | `packages/reviveaero-sound-theme/sounds.py` | GPL-3.0-or-later (code), CC-BY-SA-4.0 (audio) |

| Boot background "Deep Water" (GRUB, Plymouth) | Procedural render in C | `design/scenes/boot.c` | GPL-3.0-or-later (code), CC-BY-SA-4.0 (images) |
| GRUB theme pieces, menu icons | Drawn in SVG from tokens, rasterised and sliced at build time | `packages/reviveaero-grub-theme/grubtheme.py` | CC-BY-SA-4.0 |
| GRUB fonts | Converted at build time from Debian's Open Sans | `grub-mkfont` | OFL-1.1 |
| Plymouth orb frames, sweep, prompt | Rendered from the emblem and tokens at build time | `packages/reviveaero-plymouth-theme/plymouththeme.py` | CC-BY-SA-4.0 |
| SDDM theme, shared QML components, welcome app UI | Hand-written QML; button icons are hand-written SVG | `packages/reviveaero-sddm-theme/theme/`, `design/qml/`, `packages/reviveaero-welcome/qml/` | GPL-3.0-or-later (code), CC-BY-SA-4.0 (icons) |
| Plasma widgets and Bubbles wallpaper plugin | Hand-written QML and SVG | `packages/reviveaero-plasma-widgets/` | GPL-3.0-or-later |
| Weather data | Fetched at run time from Open-Meteo (CC BY 4.0, credited in the widget's settings); nothing bundled | open-meteo.com | — |
| Konsole color scheme, Firefox theme | Written from tokens; Firefox frame image generated at build time | `packages/reviveaero-extras/` | CC-BY-SA-4.0 |

| Installer branding (sidebar logo, window icon, welcome image) | Rendered at build time from the ReviveAero logo SVGs | `packages/reviveaero-calamares-settings/brandimg.py` | CC-BY-SA-4.0 |
| Installer slideshow and stylesheet | Hand-written QML/QSS over the ReviveAero wallpapers; uses Calamares' own slideshow module at run time | `packages/reviveaero-calamares-settings/calamares/branding/reviveaero/` | GPL-3.0-or-later (code), CC-BY-SA-4.0 (text) |
| Installer settings and install steps | Written for ReviveAero, following the module layout of Debian's calamares-settings-debian (ISC); no files copied | `packages/reviveaero-calamares-settings/` | GPL-3.0-or-later |

The web-browser icon is a generic globe. Firefox's own icon is not replaced or imitated.
