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

| Wallpaper "Morning Hills" (sky, cumulus, sun and lens flare, grass hills, soap bubbles, bokeh) | Fully procedural render in C: noise-based clouds and grass, drawn blades, simulated bloom, refraction and thin-film colour. No photographs. | `tools/wallpapers/hills.c` | GPL-3.0-or-later (code), CC-BY-SA-4.0 (images) |

Later phases append rows for more wallpapers, icons, cursors and sounds.
