#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends ca-certificates curl gnupg xvfb xauth dbus-x11
stage=$(mktemp -d)
bash /src/tools/chrome-repo-stage.sh "$stage"
cp -a "$stage/etc/apt/." /etc/apt/
apt-get -o APT::Update::Error-Mode=any update
apt-get install -y --no-remove google-chrome-stable
useradd -m -s /bin/bash fp360lab
install -d -o fp360lab -g fp360lab /home/fp360lab/lab
printf '%s\n' '<!doctype html><html lang="es"><meta charset="utf-8"><title>FP360 Lab</title><body><p id="result">pending</p><script>document.getElementById("result").textContent="FP360_JS_OK"</script></body></html>' > /home/fp360lab/lab/index.html
chmod 644 /home/fp360lab/lab/index.html
runuser -u fp360lab -- env HOME=/home/fp360lab xvfb-run -a timeout 90 google-chrome-stable --headless --disable-background-networking --no-first-run --user-data-dir=/home/fp360lab/lab/profile --dump-dom file:///home/fp360lab/lab/index.html > /tmp/fp360-dom.html
grep -F '<p id="result">FP360_JS_OK</p>' /tmp/fp360-dom.html
