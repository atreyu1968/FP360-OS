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

# Check the actual distribution policy without installing a package.
useradd -m fp360test
polkitd_path="$(dpkg -L polkitd | grep -E '/polkitd$' | head -n1)"
test -x "$polkitd_path"
"$polkitd_path" >/tmp/polkit.log 2>&1 &
for i in $(seq 1 30); do
  if busctl --system --no-pager list | grep -q '^org.freedesktop.PolicyKit1 '; then break; fi
  sleep 1
done
pkaction --action-id org.freedesktop.packagekit.package-install --verbose
# An ordinary user without a desktop authentication agent must not be authorized.
runuser -u fp360test -- bash -s <<'CHECK_POLICY'
set -eu
pid=$$
start=$(awk '{print $22}' "/proc/$pid/stat")
uid=$(id -u)
set +e
output=$(pkcheck --action-id org.freedesktop.packagekit.package-install --process "$pid,$start,$uid" 2>&1)
rc=$?
set -e
printf 'pkcheck exit=%s\n%s\n' "$rc" "$output"
case "$rc" in
  1) exit 0 ;;
  2) printf '%s\n' "$output" | grep -Fq 'Authorization requires authentication' ;;
  *) exit 1 ;;
esac
CHECK_POLICY
dpkg-query -W > /tmp/after-policy
cmp /tmp/before /tmp/after-policy
echo FP360_POLICY_DENIAL_OK
