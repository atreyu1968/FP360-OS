#!/bin/bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
export GNUPGHOME="$tmp/gnupg"
mkdir -m 700 "$GNUPGHOME"
gpg --batch --passphrase '' --quick-generate-key 'FP360 disposable CI key' ed25519 sign 1d
fingerprint=$(gpg --batch --with-colons --list-secret-keys | awk -F: '$1=="fpr"{print $10;exit}')
gpg --batch --export "$fingerprint" > "$tmp/trusted.gpg"
printf fixture > "$tmp/test.iso"
(cd "$tmp"; sha256sum test.iso > test.sha256)
bash packaging/sign-iso-manifest.sh "$tmp/test.sha256" "$fingerprint" "$tmp/test.asc"
gpgv --keyring "$tmp/trusted.gpg" "$tmp/test.asc" "$tmp/test.sha256"
python3 tools/verify-iso.py "$tmp/test.iso" "$tmp/test.sha256"
cp "$tmp/test.asc" "$tmp/original.asc"
if bash packaging/sign-iso-manifest.sh "$tmp/test.sha256" "$fingerprint" "$tmp/test.asc"; then exit 1; fi
cmp "$tmp/original.asc" "$tmp/test.asc"
printf changed >> "$tmp/test.sha256"
if gpgv --keyring "$tmp/trusted.gpg" "$tmp/test.asc" "$tmp/test.sha256"; then exit 1; fi
