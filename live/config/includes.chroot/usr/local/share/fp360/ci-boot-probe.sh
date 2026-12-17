#!/bin/sh
set -eu
# Only run in the expressly identified CI virtual machine, and only in live mode.
[ "$(cat /sys/class/dmi/id/product_name 2>/dev/null || true)" = FP360-CI ] || exit 0
grep -qw 'boot=live' /proc/cmdline || exit 0
[ -c /dev/ttyS0 ] || exit 1
for attempt in $(seq 1 180); do
  for pid in $(pgrep -x xfce4-session || true); do
    uid="$(stat -c %u "/proc/$pid" 2>/dev/null || true)"
    case "$uid" in ''|0) continue;; esac
    if systemctl is-active --quiet lightdm.service && pgrep -u "$uid" -x xfce4-panel >/dev/null && pgrep -u "$uid" -x xfdesktop >/dev/null; then
      printf '\nFP360_CI_GRAPHICAL_READY\n' > /dev/ttyS0
      exit 0
    fi
  done
  sleep 2
done
printf '\nFP360_CI_GRAPHICAL_TIMEOUT\n' > /dev/ttyS0
exit 1
