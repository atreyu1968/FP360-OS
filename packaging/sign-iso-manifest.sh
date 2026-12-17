#!/bin/bash
set -euo pipefail
if [ "$#" -ne 3 ]; then echo "Usage: $0 MANIFEST FINGERPRINT NEW_SIGNATURE" >&2; exit 2; fi
manifest=$1
fingerprint=$2
output=$3
[[ "$fingerprint" =~ ^[0-9A-Fa-f]{40}$ ]] || exit 2
test -s "$manifest"
umask 077
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
gpg --batch --local-user "$fingerprint" --armor --detach-sign --output "$tmp/signature" -- "$manifest"
# noclobber protects existing signatures.
(set -o noclobber; cat "$tmp/signature" > "$output")
