#!/usr/bin/env python3
"""Validate PackageKit identifiers against an explicitly selected candidate."""
import argparse
import json

def select(package, version, architecture, identifiers):
    if not package or not version or architecture not in ("amd64","all"):
        raise ValueError("Invalid candidate")
    matches=set()
    for identifier in identifiers:
        fields=identifier.split(";")
        if len(fields)!=4 or not all(fields):
            raise ValueError("Malformed PackageKit identifier")
        name,ver,arch,origin=fields
        if (name,ver,arch)==(package,version,architecture) and origin!="installed" and not origin.startswith("installed:"):
            matches.add(identifier)
    return {"schema":"fp360.package-id.v1","package":package,"matches":sorted(matches),
            "unique":len(matches)==1,"applied":False,"installation_enabled":False,
            "origin_verified":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("package")
    p.add_argument("version")
    p.add_argument("architecture")
    p.add_argument("identifiers",nargs="+")
    a=p.parse_args()
    try: result=select(a.package,a.version,a.architecture,a.identifiers)
    except ValueError as exc: p.error(str(exc))
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["unique"] else 1)
