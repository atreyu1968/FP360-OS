#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
version="${1:-0.1.0~alpha10}"
[[ "$version" =~ ^[0-9][0-9A-Za-z.+~:-]*$ ]] || exit 2
dpkg --validate-version "$version"
out="$PWD/packages"
mkdir -p "$out"
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
install -d "$stage/DEBIAN" "$stage/usr/share/fp360-tools" "$stage/usr/bin" "$stage/usr/share/applications"
install -m 644 tools/hardware-report.py tools/welcome.py tools/system-center.py tools/optimizer.py tools/performance-monitor.py tools/memory-plan.py tools/storage-plan.py tools/startup-plan.py tools/power-plan.py tools/software-center.py tools/software-catalog.py tools/store-install-plan.py tools/store-authorization.py tools/store-transaction-preview.py tools/store-package-id.py tools/store-resolve.py tools/store-origin.py tools/store-admission.py tools/store-preflight.py tools/store-policy.py "$stage/usr/share/fp360-tools/"
install -m 644 tools/browser-status.py tools/chrome-install-plan.py tools/chrome-policy-plan.py tools/browser-default.py "$stage/usr/share/fp360-tools/"
install -Dm644 branding/fp360.css "$stage/usr/share/fp360/branding/fp360.css"
install -Dm644 branding/palette.json "$stage/usr/share/fp360/branding/palette.json"
cat > "$stage/DEBIAN/control" <<EOF
Package: fp360-tools
Version: $version
Section: utils
Priority: optional
Architecture: all
Maintainer: FP360 OS Project
Depends: python3, python3-gi, gir1.2-gtk-3.0, python3-apt, gir1.2-packagekitglib-1.0, packagekit
Description: FP360 OS welcome and system diagnostics
 Lightweight educational desktop utilities for FP360 OS.
EOF
for pair in 'fp360-welcome welcome.py' 'fp360-hardware hardware-report.py' 'fp360-system-center system-center.py' 'fp360-optimizer optimizer.py' 'fp360-performance performance-monitor.py' 'fp360-memory memory-plan.py' 'fp360-storage storage-plan.py' 'fp360-startup startup-plan.py' 'fp360-power power-plan.py' 'fp360-software-center software-center.py' 'fp360-software-catalog software-catalog.py' 'fp360-store-plan store-install-plan.py' 'fp360-store-authorization store-authorization.py' 'fp360-store-preview store-transaction-preview.py' 'fp360-store-preflight store-preflight.py'; do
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
cat > "$stage/usr/share/applications/fp360-system-center.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Centro de administración FP360
Comment=Diagnóstico y rendimiento del sistema
Exec=fp360-system-center
Icon=preferences-system
Terminal=false
Categories=System;Settings;
EOF
cat > "$stage/usr/share/applications/fp360-software-center.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=FP360 Store
Comment=Consultar y simular instalaciones
Exec=fp360-software-center
Icon=system-software-install
Terminal=false
Categories=System;Settings;
EOF
dpkg-deb --root-owner-group --build "$stage" "$out/fp360-tools_${version}_all.deb"
cd "$out"
sha256sum "fp360-tools_${version}_all.deb" > "fp360-tools_${version}_all.deb.sha256"
