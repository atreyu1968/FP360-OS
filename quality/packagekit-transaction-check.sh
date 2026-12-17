#!/bin/bash
set -euo pipefail
export LC_ALL=C
export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
mkdir -p /run/dbus
dbus-daemon --system --fork
trap 'if [[ -n "${daemon_pid:-}" ]]; then kill "$daemon_pid" 2>/dev/null || true; fi' EXIT
daemon="$(dpkg -L packagekit | grep -E '/packagekitd$' | head -n1)"
test -x "$daemon"
"$daemon" >/tmp/packagekit.log 2>&1 &
daemon_pid=$!
for i in $(seq 1 30); do
  if busctl --system --no-pager list | grep -q '^org.freedesktop.PackageKit '; then break; fi
  sleep 1
done
python3 /src/tools/store-packagekit.py > /tmp/probe.json
python3 -c 'import json; d=json.load(open("/tmp/probe.json")); assert d["available"],d; assert not d["applied"]'
dpkg-query -W > /tmp/before
timeout 90 pkcon --noninteractive resolve libreoffice-writer > /tmp/resolve.txt
cat /tmp/resolve.txt
grep -q 'libreoffice-writer' /tmp/resolve.txt
dpkg-query -W > /tmp/after
cmp /tmp/before /tmp/after
cat /tmp/probe.json

# Root-only integration fixture in a disposable container, never a desktop client.
test "$(id -u)" = 0
if dpkg-query -W -f='${Status}' hello 2>/dev/null | grep -Fxq 'install ok installed'; then
  echo "Fixture already installed" >&2
  exit 1
fi
timeout 180 pkcon --noninteractive install hello
dpkg-query -W -f='${Status}\n' hello | grep -Fx 'install ok installed'
/usr/bin/hello
timeout 180 pkcon --noninteractive remove hello
if dpkg-query -W -f='${Status}' hello 2>/dev/null | grep -Fxq 'install ok installed'; then
  echo "Fixture still installed" >&2
  exit 1
fi
dpkg-query -W > /tmp/after-transaction
diff -u /tmp/before /tmp/after-transaction || true
echo "FP360_PACKAGEKIT_TRANSACTION_OK"
