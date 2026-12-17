#!/bin/bash
set -euo pipefail
export LC_ALL=C
mkdir -p /run/dbus
dbus-daemon --system --fork
daemon="$(dpkg -L packagekit | grep -E '/packagekitd$' | head -n1)"
"$daemon" >/tmp/packagekit.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do
  if busctl --system --no-pager list | grep -q '^org.freedesktop.PackageKit '; then break; fi
  sleep 1
done
python3 /src/tools/store-origin.py libreoffice-writer >/tmp/origin.json
# Laboratory fixture only: derive policy from this disposable container.
python3 - <<'PY'
import json
d=json.load(open("/tmp/origin.json"))
fields=("origin","label","archive","component","site")
rules=[{k:o[k] for k in fields} for o in d["origins"] if o["site"] and o["trusted"]]
assert rules and all(all(r.values()) for r in rules)
json.dump({"allowed_origins":rules},open("/tmp/allowed.json","w"))
json.dump({"allowed_origins":[]},open("/tmp/denied.json","w"))
PY
dpkg-query -W >/tmp/before
timeout 180 python3 /src/tools/store-preflight.py libreoffice-writer /tmp/allowed.json >/tmp/allowed-result.json
cat /tmp/allowed-result.json
set +e
timeout 180 python3 /src/tools/store-preflight.py libreoffice-writer /tmp/denied.json >/tmp/denied-result.json
rc=$?
set -e
test "$rc" = 1
python3 - <<'PY'
import json
a=json.load(open("/tmp/allowed-result.json"))
b=json.load(open("/tmp/denied-result.json"))
assert a["preflight_passed"] and a["checks"]["candidate_unchanged"]
assert not b["preflight_passed"] and "preview" not in b["checks"]
assert "origin-not-allowed" in b["checks"]["admission"]["reasons"]
for d in (a,b):
    assert not d["applied"] and not d["installation_enabled"]
PY
dpkg-query -W >/tmp/after
cmp /tmp/before /tmp/after
