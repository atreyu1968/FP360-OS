#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends dbus dbus-daemon python3-dbus python3-gi polkitd
mkdir -p /run/dbus
dbus-uuidgen --ensure
install -m 644 /src/security/org.fp360.Store.conf /etc/dbus-1/system.d/org.fp360.Store.conf
install -m 644 /src/security/org.fp360.store.policy /usr/share/polkit-1/actions/org.fp360.store.policy
dbus-daemon --system --fork
useradd -m fp360lab
/usr/bin/python3 /src/tools/store-bus-service.py &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do
  if runuser -u fp360lab -- dbus-send --system --print-reply --dest=org.fp360.Store /org/fp360/Store org.fp360.Store.InstallationEnabled >/tmp/status 2>/dev/null; then break; fi
  sleep 1
done
grep -F 'boolean false' /tmp/status
runuser -u fp360lab -- timeout 30 dbus-send --system --print-reply --dest=org.fp360.Store /org/fp360/Store org.fp360.Store.CheckInstallAuthorization >/tmp/auth
grep -F 'boolean false' /tmp/auth
if runuser -u fp360lab -- dbus-send --system --print-reply --dest=org.fp360.Store /org/fp360/Store org.fp360.Store.CheckInstallAuthorization string:root; then
  echo 'Unexpected acceptance of identity argument' >&2
  exit 1
fi
echo FP360_BUS_DENIAL_OK
