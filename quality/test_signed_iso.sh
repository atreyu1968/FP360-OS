#!/bin/bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export GNUPGHOME="$tmp/gnupg"
mkdir -m 700 "$GNUPGHOME"
gpg --batch --passphrase '' --quick-generate-key 'FP360 disposable verification key' ed25519 sign 1d
fingerprint=$(gpg --batch --with-colons --list-secret-keys | awk -F: '$1=="fpr"{print $10;exit}')
gpg --batch --export "$fingerprint" > "$tmp/trusted.gpg"
printf fixture > "$tmp/test.iso"
(cd "$tmp"; sha256sum test.iso > test.sha256)
bash packaging/sign-iso-manifest.sh "$tmp/test.sha256" "$fingerprint" "$tmp/test.asc"
check() { python3 tools/verify-signed-iso.py "$tmp/test.iso" "$tmp/test.sha256" "$tmp/test.asc" "$tmp/trusted.gpg"; }
check
printf altered >> "$tmp/test.iso"
if check; then exit 1; fi
printf fixture > "$tmp/test.iso"
printf altered >> "$tmp/test.sha256"
if check; then exit 1; fi
