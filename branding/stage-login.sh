#!/bin/bash
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
target="${1:?Specify a staging directory}"
test -d "$target"
test "$(realpath "$target")" != /
install -Dm644 "$root/wallpaper.svg" "$target/usr/share/backgrounds/fp360/fp360-corporate.svg"
install -Dm644 "$root/lightdm-gtk-greeter.conf" "$target/etc/lightdm/lightdm-gtk-greeter.conf.d/60-fp360-brand.conf"
