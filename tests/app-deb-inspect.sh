#!/bin/bash
set -euo pipefail
[[ $# == 1 && -f "$1" && ! -L "$1" ]] || exit 2
file=$(realpath -- "$1")
sha256sum -- "$file"
dpkg-deb --field "$file" Package Version Architecture Depends
arch=$(dpkg-deb --field "$file" Architecture)
[[ "$arch" == amd64 || "$arch" == all ]] || exit 3
dpkg-deb --contents "$file"
echo "Inspección informativa; no instala ni autoriza el paquete."
