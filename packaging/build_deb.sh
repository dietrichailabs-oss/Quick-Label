#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
version='1.0.0'
test "$(dpkg --print-architecture)" = amd64
test -x dist/QuickLabel/QuickLabel
stage="$(mktemp -d)"
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/DEBIAN" "$stage/opt/quick-label" "$stage/usr/bin" \
    "$stage/usr/share/applications" "$stage/usr/share/icons/hicolor/scalable/apps" \
    "$stage/usr/share/doc/quick-label" packages
cp -a dist/QuickLabel/. "$stage/opt/quick-label/"
install -m 644 packaging/quick-label.desktop "$stage/usr/share/applications/quick-label.desktop"
install -m 644 packaging/quick-label.svg "$stage/usr/share/icons/hicolor/scalable/apps/quick-label.svg"
install -m 644 packaging/README.txt "$stage/usr/share/doc/quick-label/README.txt"
install -m 644 LICENSE "$stage/usr/share/doc/quick-label/copyright"
install -m 644 EULA.txt "$stage/usr/share/doc/quick-label/EULA.txt"
install -m 644 build/runtime-inventory.txt "$stage/usr/share/doc/quick-label/runtime-inventory.txt"
install -m 644 build/runtime-metadata.json "$stage/usr/share/doc/quick-label/runtime-metadata.json"
cp -a build/third-party-notices "$stage/usr/share/doc/quick-label/third-party-notices"
cat > "$stage/usr/bin/quick-label" <<'EOF'
#!/bin/sh
exec /opt/quick-label/QuickLabel "$@"
EOF
chmod 755 "$stage/usr/bin/quick-label"
cat > "$stage/DEBIAN/control" <<EOF
Package: quick-label
Version: $version
Section: graphics
Priority: optional
Architecture: amd64
Maintainer: Dietrich AI Labs
Depends: libc6 (>= 2.39), libegl1, libgl1, libxkbcommon0, libxkbcommon-x11-0, libxcb-cursor0, libxcb-icccm4, libxcb-image0, libxcb-keysyms1, libxcb-render-util0, libxcb-shape0, libxcb-xinerama0, libxcb-xkb1, libdbus-1-3, libfontconfig1, libfreetype6, libcups2t64
Description: Quick Label offline desktop label designer (engineering build)
 Development-only package; no production compatibility certification.
EOF
# No maintainer scripts modify user documents, templates or settings.
dpkg-deb --root-owner-group --build "$stage" "packages/quick-label_1.0.0_amd64.deb"
