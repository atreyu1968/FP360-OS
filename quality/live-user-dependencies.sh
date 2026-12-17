#!/bin/bash
set -euo pipefail
export LC_ALL=C DEBIAN_FRONTEND=noninteractive
base=/src/live/config/package-lists/base.list.chroot
for pkg in live-config live-config-systemd user-setup lightdm; do
  grep -Fx "$pkg" "$base"
done
apt-get install -y --no-install-recommends live-config live-config-systemd user-setup
for pkg in live-config live-config-systemd user-setup; do
  dpkg-query -W -f='${Status} ${Package} ${Version}\n' "$pkg" | grep '^install ok installed '
done
echo '=== live-config metadata ==='
apt-cache depends live-config
echo '=== user-setup installed files ==='
dpkg -L user-setup
echo '=== live-config user-setup integration ==='
grep -R -n 'user-setup' /lib/live/config /usr/lib/live/config /usr/share/live/config 2>/dev/null | sort -u > /tmp/live-user-references || true
cat /tmp/live-user-references
test -s /tmp/live-user-references
