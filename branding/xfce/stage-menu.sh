#!/bin/bash
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
target="${1:?Specify a trusted staging directory}"
test -d "$target"
test "$(realpath "$target")" != /
install -Dm644 "$root/fp360-menu.svg" "$target/usr/share/pixmaps/fp360-menu.svg"
install -Dm644 "$root/whiskermenu.rc" "$target/etc/skel/.config/xfce4/panel/whiskermenu-1.rc"
