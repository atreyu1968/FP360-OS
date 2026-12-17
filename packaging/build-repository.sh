#!/bin/bash
set -euo pipefail
# Build an isolated, signed APT repository. Never generate or publish a production key here.
[[ $# == 3 ]] || { echo "Usage: $0 PACKAGE_DIR NEW_REPO_DIR SIGNING_FINGERPRINT" >&2; exit 2; }
src=$(realpath "$1")
dest=$(realpath -m "$2")
key="$3"
[[ "$key" =~ ^[A-Fa-f0-9]{40,64}$ ]] || exit 2
[[ ! -e "$dest" ]] || { echo "Destination already exists" >&2; exit 2; }
for cmd in apt-ftparchive gpg dpkg-deb gzip; do command -v "$cmd" >/dev/null; done
shopt -s nullglob
packages=("$src"/*.deb)
(( ${#packages[@]} > 0 ))
mkdir -p "$dest/pool/main" "$dest/dists/trixie/main/binary-amd64"
for pkg in "${packages[@]}"; do
  arch=$(dpkg-deb -f "$pkg" Architecture)
  [[ "$arch" == all || "$arch" == amd64 ]] || exit 2
  cp -- "$pkg" "$dest/pool/main/"
done
cd "$dest"
index=dists/trixie/main/binary-amd64/Packages
apt-ftparchive packages pool/main > "$index"
gzip -n -c "$index" > "$index.gz"
apt-ftparchive -o APT::FTPArchive::Release::Origin=FP360 -o APT::FTPArchive::Release::Label=FP360-Experimental -o APT::FTPArchive::Release::Suite=trixie -o APT::FTPArchive::Release::Codename=trixie -o APT::FTPArchive::Release::Architectures=amd64 -o APT::FTPArchive::Release::Components=main release dists/trixie > Release.tmp
mv Release.tmp dists/trixie/Release
gpg --batch --local-user "$key" --clearsign --output dists/trixie/InRelease dists/trixie/Release
gpg --batch --local-user "$key" --armor --detach-sign --output dists/trixie/Release.gpg dists/trixie/Release
gpg --batch --export "$key" > fp360-archive-keyring.gpg
test -s fp360-archive-keyring.gpg
