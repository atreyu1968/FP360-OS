#!/bin/bash
set -euo pipefail
export LC_ALL=C
mkdir -p /run/dbus
dbus-daemon --system --fork
daemon="$(dpkg -L packagekit | grep -E '/packagekitd$' | head -n1)"
"$daemon" >/tmp/packagekit.log 2>&1 &
trap 'kill "$!" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do
  if busctl --system --no-pager list | grep -q '^org.freedesktop.PackageKit '; then break; fi
  sleep 1
done
python3 -c 'import gi; gi.require_version("PackageKitGlib","1.0"); from gi.repository import PackageKitGlib as Pk; print(Pk.Client.resolve.__doc__)'
version=$(apt-cache policy libreoffice-writer | awk '/Candidate:/ {print $2; exit}')
dpkg-query -W >/tmp/before
timeout 90 python3 /src/tools/store-resolve.py libreoffice-writer "$version" amd64 >/tmp/result
cat /tmp/result
python3 -c 'import json; d=json.load(open("/tmp/result")); assert d["unique"] and not d["applied"] and not d["origin_verified"]'
dpkg-query -W >/tmp/after
cmp /tmp/before /tmp/after
