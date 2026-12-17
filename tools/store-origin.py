#!/usr/bin/env python3
"""Read-only APT candidate provenance inspection using python-apt."""
import argparse
import json
import apt

def inspect(package, cache=None):
    if cache is None:
        cache=apt.Cache()
    if package not in cache:
        raise ValueError("Package absent from APT cache")
    candidate=cache[package].candidate
    origins=[]
    if candidate is not None:
        for origin in candidate.origins:
            origins.append({key:getattr(origin,key,None) for key in
                            ("origin","label","archive","component","site","trusted")})
    trusted=[o for o in origins if o["trusted"] is True and o["site"]]
    return {"schema":"fp360.origin-report.v1","package":package,
            "version":candidate.version if candidate else None,
            "architecture":candidate.architecture if candidate else None,
            "origins":origins,"has_trusted_remote_origin":bool(trusted),
            "all_remote_origins_trusted":bool(trusted) and all(o["trusted"] is True for o in origins if o["site"]),
            "applied":False,"installation_enabled":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("package")
    a=p.parse_args()
    try: result=inspect(a.package)
    except (ValueError,KeyError) as exc: p.error(str(exc))
    print(json.dumps(result,indent=2))
