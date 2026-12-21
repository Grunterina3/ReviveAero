#!/bin/sh
# Render a procedural wallpaper to PNG.
#   tools/wallpapers/render.sh hills 1920 1200 out.png [seed]
set -eu
NAME=$1; W=$2; H=$3; OUT=$4; SEED=${5:-7}
DIR=$(cd "$(dirname "$0")" && pwd)
BIN=${TMPDIR:-/tmp}/reviveaero-wp-$NAME
cc -O3 -ffast-math -o "$BIN" "$DIR/$NAME.c" -lm
"$BIN" "$W" "$H" "$SEED" "$BIN.ppm"
python3 -c "import sys; from PIL import Image; Image.open(sys.argv[1]).save(sys.argv[2])" "$BIN.ppm" "$OUT"
rm -f "$BIN.ppm"
