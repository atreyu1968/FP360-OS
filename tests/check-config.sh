#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash -n build.sh
sh -n live/config/includes.chroot/usr/local/share/fp360/first-session.sh
sh -n live/config/includes.chroot/usr/local/share/fp360/ci-boot-probe.sh
sh -n live/config/hooks/live/0900-fp360-ci-probe.hook.chroot
python3 - <<'PY'
from pathlib import Path
import ast
ast.parse(Path('tests/boot-smoke.py').read_text())
import xml.etree.ElementTree as ET
for p in Path("live").rglob("*"):
    if p.suffix in (".xml", ".svg"):
        ET.parse(p)
for profile in ("lite", "education", "studio"):
    p = Path("profiles") / (profile + ".list.chroot")
    assert p.is_file() and p.read_text().strip()
for p in [*Path("profiles").glob("*.list.chroot"), *Path("live").rglob("*.list.chroot")]:
    lines = p.read_text().splitlines()
    assert len(lines) == len(set(lines)), p
print("Configuración estática válida; no equivale a una ISO probada.")
PY
