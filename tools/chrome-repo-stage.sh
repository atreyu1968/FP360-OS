#!/bin/bash
set -euo pipefail
# Only a new disposable staging directory; never configure the host.
target="$(realpath "${1:?Directorio de laboratorio}")"
test -d "$target"
test "$target" != /
test -z "$(ls -A "$target")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
export GNUPGHOME="$tmp/gnupg"
mkdir -m700 "$GNUPGHOME"
fingerprint=EB4C1BFD4F042F6DDDCCEC917721F63BD38B4796
curl --fail --silent --show-error --proto '=https' --max-time 60 https://dl.google.com/linux/linux_signing_key.pub -o "$tmp/google.asc"
gpg --batch --import "$tmp/google.asc"
gpg --batch --with-colons --list-keys "$fingerprint" | awk -F: -v f="$fingerprint" '$1=="pub"{p=1;next} $1=="fpr" && p {if($10==f) ok=1;p=0} END{exit !ok}'
gpg --batch --export "$fingerprint" > "$tmp/google.gpg"
test -s "$tmp/google.gpg"
install -Dm644 "$tmp/google.gpg" "$target/etc/apt/keyrings/fp360-google.gpg"
mkdir -p "$target/etc/apt/sources.list.d"
cat > "$target/etc/apt/sources.list.d/fp360-google.sources" <<'EOF'
Types: deb
URIs: https://dl.google.com/linux/chrome/deb/
Suites: stable
Components: main
Architectures: amd64
Signed-By: /etc/apt/keyrings/fp360-google.gpg
EOF
