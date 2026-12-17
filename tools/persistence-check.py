#!/usr/bin/env python3
"""Explicit two-boot persistence test for a disposable installed lab."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
def boot_id():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
def digest(data):
    return hashlib.sha256(data).hexdigest()
def prepare(path,current_boot):
    token=secrets.token_hex(32)
    payload=json.dumps({"schema":"fp360.persistence.v1","boot":current_boot,"token":token}).encode()
    with path.open("xb") as f:
        f.write(payload)
        f.flush()
        os.fsync(f.fileno())
    return {"sha256":digest(payload),"boot":current_boot,"verified":False}
def verify(path,current_boot,expected):
    payload=path.read_bytes()
    record=json.loads(payload)
    checks={"schema":record.get("schema")=="fp360.persistence.v1","different_boot":record.get("boot")!=current_boot,"sha256":digest(payload)==expected}
    return {"checks":checks,"verified":all(checks.values())}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=["prepare","verify"])
    p.add_argument("--expected")
    a=p.parse_args()
    if os.geteuid()==0 or "boot=live" in Path("/proc/cmdline").read_text().split():
        p.error("Solo usuario normal en instalación de laboratorio")
    path=Path.home()/".fp360-persistence-lab.json"
    if a.phase=="prepare":
        result=prepare(path,boot_id())
    else:
        if not a.expected: p.error("Se requiere SHA-256 anotado antes de reiniciar")
        result=verify(path,boot_id(),a.expected)
    print(json.dumps(result,indent=2))
    return 0 if a.phase=="prepare" or result["verified"] else 1
if __name__=="__main__":
    raise SystemExit(main())
