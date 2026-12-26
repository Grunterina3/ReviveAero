#!/bin/sh
# Render every wallpaper master (2560x1440) into art/masters.
# Needs: gcc, python3 with bpy, opencv-python-headless, scipy. About 1-2 hours on two cores.
# usage: render-all.sh [scene...]
set -e
cd "$(dirname "$0")"; export ART_TMP=${ART_TMP:-/tmp/r}; export SKY=$ART_TMP/sky; mkdir -p "$ART_TMP" masters
for p in sky aurora; do gcc -O3 -march=native -ffast-math -fopenmp sky/$p.c -lm -o "$ART_TMP/$p.new" && { cmp -s "$ART_TMP/$p.new" "$ART_TMP/$p" || mv "$ART_TMP/$p.new" "$ART_TMP/$p"; }; done
for s in ${*:-hills city bubbles ribbons lagoon dew clouds ocean aurora}; do
    case $s in bubbles|dew) n=72 ;; lagoon) n=56 ;; *) n=36 ;; esac
    python3 blender/$s.py masters/$s.jpg 2560 1440 $n
done
