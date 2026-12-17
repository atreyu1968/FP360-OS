#!/bin/sh
set -eu
marker="${XDG_CONFIG_HOME:-$HOME/.config}/fp360/wallpaper-initialized"
[ ! -e "$marker" ] || exit 0
# Wait for xfdesktop to initialize monitor-specific settings.
for attempt in 1 2 3 4 5; do
  props="$(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep '/last-image$' || true)"
  if [ -n "$props" ]; then
    printf '%s\n' "$props" | while IFS= read -r prop; do
      xfconf-query -c xfce4-desktop -p "$prop" -s /usr/share/backgrounds/fp360/fp360.svg
    done
    mkdir -p "$(dirname "$marker")"
    touch "$marker"
    exit 0
  fi
  sleep 2
done
