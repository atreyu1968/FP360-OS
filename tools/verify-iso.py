#!/usr/bin/env python3
"""Verify a downloaded ISO against its companion SHA256 manifest."""
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
def verify(iso, manifest):
    if manifest.stat().st_size > 4096:
        raise ValueError("Manifest too large")
    match=re.fullmatch(r"([0-9a-fA-F]{64}) [ *]([^\r\n]+)\n?",manifest.read_text(encoding="utf-8"))
    if not match or match[2]!=iso.name:
        raise ValueError("Invalid manifest or filename mismatch")
    digest=hashlib.sha256()
    size=0
    with iso.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            digest.update(chunk)
            size+=len(chunk)
    actual=digest.hexdigest()
    return {"schema":"fp360.iso-verification.v1","filename":iso.name,"bytes":size,"expected_sha256":match[1].lower(),"actual_sha256":actual,"verified":size>0 and hmac.compare_digest(actual,match[1].lower()),"publisher_authenticated":False}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("iso",type=Path)
    p.add_argument("manifest",type=Path)
    a=p.parse_args()
    try:
        result=verify(a.iso,a.manifest)
    except (OSError,ValueError) as e:
        p.exit(2,str(e)+"\n")
    print(json.dumps(result,indent=2))
    return 0 if result["verified"] else 1
if __name__=="__main__":
    raise SystemExit(main())
