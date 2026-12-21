#!/bin/sh
# Regenerate every committed generated file from its generator.
# (Wallpapers and sounds are not committed: their packages render them at
# build time.) CI runs this and fails if the result differs from git.
set -eu
cd "$(dirname "$0")/.."
P=packages
python3 tools/make-logo.py design/logo >/dev/null
python3 tools/make-streaks.py design/textures/glass-streaks.png >/dev/null
python3 tools/gen-colors.py $P/reviveaero-plasma-theme/color-schemes/ReviveAero.colors /dev/null >/dev/null
python3 tools/gen-plasma-theme.py $P/reviveaero-plasma-theme/desktoptheme/ReviveAero >/dev/null
python3 tools/gen-aurorae.py $P/reviveaero-window-decoration/aurorae/themes >/dev/null
python3 tools/gen-kvantum.py $P/reviveaero-kvantum-theme/Kvantum >/dev/null
python3 tools/gen-gtk.py $P/reviveaero-gtk-theme/themes >/dev/null
python3 tools/gen-icons.py $P/reviveaero-icon-theme >/dev/null
rm -rf $P/reviveaero-cursor-theme/src && python3 $P/reviveaero-cursor-theme/cursors.py gen $P/reviveaero-cursor-theme/src >/dev/null
echo "regenerated all themes"
