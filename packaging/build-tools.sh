#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
version="${1:-0.1.0~alpha1}"
[[ "$version" =~ ^[0-9][0-9A-Za-z.+~:-]*$ ]] || exit 2
dpkg --validate-version "$version"
out="$PWD/packages"
mkdir -p "$out"
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
install -d "$stage/DEBIAN" "$stage/usr/share/fp360-tools" "$stage/usr/bin" "$stage/usr/share/applications"
install -m 644 tools/hardware-report.py tools/welcome.py "$stage/usr/share/fp360-tools/"
cat > "$stage/DEBIAN/control" <<EOF
Package: fp360-tools
Version: $version
Section: utils
Priority: optional
Architecture: all
Maintainer: FP360 OS Project
Depends: python3, python3-gi, gir1.2-gtk-3.0
Description: FP360 OS welcome and offline hardware diagnostics
 Lightweight educational desktop utilities for FP360 OS.
EOF
for pair in 'fp360-welcome welcome.py' 'fp360-hardware hardware-report.py'; do
 read -r name script <<< "$pair"
 printf '#!/bin/sh\nexec /usr/bin/python3 /usr/share/fp360-tools/%s "$@"\n' "$script" > "$stage/usr/bin/$name"
 chmod 755 "$stage/usr/bin/$name"
done
cat > "$stage/usr/share/applications/fp360-welcome.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Centro de Bienvenida FP360
Comment=Diagnóstico y acceso a aplicaciones
Exec=fp360-welcome
Icon=preferences-system
Terminal=false
Categories=System;Settings;
EOF
dpkg-deb --root-owner-group --build "$stage" "$out/fp360-tools_${version}_all.deb"
cd "$out"
sha256sum "fp360-tools_${version}_all.deb" > "fp360-tools_${version}_all.deb.sha256"
