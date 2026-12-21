#!/bin/sh
# Give every ReviveAero package the same new version with one changelog line.
# All packages share a version so reviveaero-desktop's (>= version) pins hold.
#   tools/bump-version.sh 0.2.0 "Phase 2: Plasma, window and app themes."
set -eu
VER=$1; MSG=$2
ROOT=$(cd "$(dirname "$0")/.." && pwd)
MAINT=$(sed -n 's/^Maintainer: //p' "$ROOT/packages/reviveaero-branding/debian/control")
DATE=$(date -u -R)
for d in "$ROOT"/packages/reviveaero-*/; do
    pkg=$(basename "$d"); cl="$d/debian/changelog"
    if head -1 "$cl" | grep -q "($VER)"; then continue; fi
    { printf '%s (%s) trixie; urgency=medium\n\n  * %s\n\n -- %s  %s\n\n' "$pkg" "$VER" "$MSG" "$MAINT" "$DATE"; cat "$cl"; } > "$cl.new"
    mv "$cl.new" "$cl"
done
echo "all packages at $VER"
