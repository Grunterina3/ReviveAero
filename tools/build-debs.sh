#!/bin/sh
# Build every ReviveAero package (or the ones named) into out/debs/.
#
# Each package is copied to build/<pkg>/ together with the shared design
# sources (as _design/), so packages stay self-contained native sources.
#
#   tools/build-debs.sh                      build all
#   tools/build-debs.sh reviveaero-branding  build one
#   LINTIAN=1 tools/build-debs.sh            also run lintian
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT="$ROOT/out/debs"
STAGE="$ROOT/build"
mkdir -p "$OUT" "$STAGE"

if [ $# -gt 0 ]; then
    PKGS="$*"
else
    PKGS=$(cd "$ROOT/packages" && ls -d reviveaero-* | sort)
fi

for pkg in $PKGS; do
    src="$ROOT/packages/$pkg"
    [ -f "$src/debian/control" ] || { echo "!! $pkg has no debian/control" >&2; exit 1; }
    echo "==> $pkg"
    rm -rf "$STAGE/$pkg"
    mkdir -p "$STAGE/$pkg"
    cp -a "$src/." "$STAGE/$pkg/"
    cp -a "$ROOT/design" "$STAGE/$pkg/_design"
    rm -rf "$STAGE/$pkg/_design/styleboard"      # previews are not shipped
    ( cd "$STAGE/$pkg" && dpkg-buildpackage -b -us -uc --no-sign >"$STAGE/$pkg.log" 2>&1 ) || {
        echo "!! build failed for $pkg; last lines of $STAGE/$pkg.log:" >&2
        tail -25 "$STAGE/$pkg.log" >&2
        exit 1
    }
    mv "$STAGE"/"$pkg"_*.deb "$OUT"/
    rm -f "$STAGE"/"$pkg"_*.buildinfo "$STAGE"/"$pkg"_*.changes
done

if [ "${LINTIAN:-0}" = 1 ] && command -v lintian >/dev/null; then
    echo "==> lintian"
    lintian --no-tag-display-limit --suppress-tags-from-file "$ROOT/tools/lintian-suppress" "$OUT"/*.deb || true
fi

echo "==> built $(ls "$OUT"/*.deb | wc -l) packages in $OUT"
