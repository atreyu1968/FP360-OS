#!/bin/bash
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "Requiere administrador de VM dedicada" >&2; exit 1; }
[[ "${1:-}" == "--disposable-vm" ]] || exit 2
. /etc/os-release
[[ "$ID" == debian && "$VERSION_CODENAME" == trixie ]] || exit 2
systemd-detect-virt --vm --quiet || { echo "Se requiere VM" >&2; exit 2; }
if systemd-detect-virt --container --quiet; then exit 2; fi
root="$(cd "$(dirname "$0")/.." && pwd)"
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends ca-certificates curl gnupg xvfb xauth dbus-x11
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
bash "$root/tools/chrome-repo-stage.sh" "$stage"
cp -a "$stage/etc/apt/." /etc/apt/
apt-get -o APT::Update::Error-Mode=any update
apt-get install -y --no-remove google-chrome-stable
useradd -m -s /bin/bash fp360chromelab
home=/home/fp360chromelab
printf '%s\n' '<!doctype html><html lang="es"><meta charset="utf-8"><p id="result">pending</p><script>document.getElementById("result").textContent="FP360_JS_OK"</script></html>' > "$home/index.html"
chmod 644 "$home/index.html"
google-chrome-stable --version
runuser -u fp360chromelab -- env HOME="$home" xvfb-run -a timeout 120 google-chrome-stable --headless --disable-background-networking --no-first-run --user-data-dir="$home/profile" --dump-dom "file://$home/index.html" > "$stage/dom.html"
grep -F '<p id="result">FP360_JS_OK</p>' "$stage/dom.html"
echo FP360_CHROME_VM_JS_OK
