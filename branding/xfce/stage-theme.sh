#!/bin/bash
set -euo pipefail
root="$(cd "$(dirname "$0")" && pwd)"
target="${1:?Directorio de preparación}"
test -d "$target"
test "$(realpath "$target")" != /
dest="$target/etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml"
test ! -e "$dest"
install -Dm644 "$root/xsettings.xml" "$dest"
