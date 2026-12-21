#!/bin/sh
# Regenerate every generated theme file from design/tokens.json.
# CI runs this and fails if the result differs from what is committed.
set -eu
cd "$(dirname "$0")/.."
P=packages
python3 tools/make-logo.py design/logo >/dev/null
python3 tools/gen-colors.py $P/reviveaero-plasma-theme/color-schemes/ReviveAero.colors /dev/null >/dev/null
python3 tools/gen-plasma-theme.py $P/reviveaero-plasma-theme/desktoptheme/ReviveAero >/dev/null
python3 tools/gen-aurorae.py $P/reviveaero-window-decoration/aurorae/themes >/dev/null
python3 tools/gen-kvantum.py $P/reviveaero-kvantum-theme/Kvantum >/dev/null
python3 tools/gen-gtk.py $P/reviveaero-gtk-theme/themes >/dev/null
echo "regenerated all themes"
