#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
profile="${1:-lite}"
case "$profile" in lite|education|studio) ;; *) exit 2;; esac
# Run only in Debian 13 build environment after apt update with all configured components.
mapfile -t all < <(cat live/config/package-lists/base.list.chroot profiles/*.list.chroot | awk 'NF && $1 !~ /^#/ {print $1}' | sort -u)
missing=0
for pkg in "${all[@]}"; do
  candidate="$(LC_ALL=C apt-cache policy "$pkg" | awk '/Candidate:/ {print $2; exit}')"
  if [[ -z "$candidate" || "$candidate" == "(none)" ]]; then
    echo "Sin candidato de instalación: $pkg" >&2
    missing=1
  fi
done
(( missing == 0 )) || exit 1
mapfile -t selected < <(cat live/config/package-lists/base.list.chroot "profiles/$profile.list.chroot" | awk 'NF && $1 !~ /^#/ {print $1}' | sort -u)
apt-get -s --no-install-recommends install "${selected[@]}" >/tmp/fp360-apt-plan.txt || { cat /tmp/fp360-apt-plan.txt; exit 1; }
echo "Candidatos disponibles para los tres perfiles; simulación APT correcta para $profile."
