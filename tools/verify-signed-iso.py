#!/usr/bin/env python3
"""Verify a signed manifest with an explicitly trusted keyring, then ISO integrity."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
def verify(iso,manifest,signature,keyring):
    for path in (manifest,signature,keyring):
        if not path.is_file() or path.stat().st_size>1048576:
            raise ValueError("Missing or oversized verification input")
    if manifest.stat().st_size>4096:
        raise ValueError("Manifest too large")
    spec=importlib.util.spec_from_file_location("integrity",Path(__file__).with_name("verify-iso.py"))
    integrity=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(integrity)
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        for source,name in ((manifest,"manifest"),(signature,"signature"),(keyring,"trusted.gpg")):
            (root/name).write_bytes(source.read_bytes())
        proc=subprocess.run(["gpgv","--homedir",d,"--keyring",str(root/"trusted.gpg"),str(root/"signature"),str(root/"manifest")],capture_output=True,text=True,timeout=30)
        if proc.returncode:
            return {"schema":"fp360.signed-iso.v1","signature_valid":False,"verified":False}
        result=integrity.verify(iso,root/"manifest")
        return {"schema":"fp360.signed-iso.v1","signature_valid":True,"trust_basis":"caller-supplied keyring","verified":result["verified"],"integrity":result}
def main():
    p=argparse.ArgumentParser()
    for name in ("iso","manifest","signature","keyring"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    try:
        result=verify(a.iso,a.manifest,a.signature,a.keyring)
    except (OSError,ValueError,subprocess.TimeoutExpired) as e:
        p.exit(2,str(e)+"\n")
    print(json.dumps(result,indent=2))
    return 0 if result["verified"] else 1
if __name__=="__main__":
    raise SystemExit(main())
