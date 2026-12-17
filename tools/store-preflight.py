#!/usr/bin/env python3
"""Orchestrate read-only checks. Never grant installation permission."""
import argparse
import importlib.util
import json
from pathlib import Path

def load(name):
    s=importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+".py"))
    m=importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

def run(package,policy,origin_fn,resolve_fn,admit_fn,preview_fn):
    result={"schema":"fp360.preflight.v1","package":package,"applied":False,
            "installation_enabled":False,"preflight_passed":False,"checks":{}}
    checks=result["checks"]
    try:
        o=origin_fn(package)
        checks["origin"]=o
        if not o.get("version") or not o.get("architecture"):
            raise ValueError("No candidate")
        r=resolve_fn(package,o["version"],o["architecture"])
        checks["resolution"]=r
        a=admit_fn(o,r,policy)
        checks["admission"]=a
        if a.get("preflight_passed") is not True:
            return result
        v=preview_fn(package)
        checks["preview"]=v
        after=origin_fn(package)
        checks["candidate_unchanged"]=after==o
        result["preflight_passed"]=(v.get("viable") is True and v.get("applied") is False
                                    and v.get("package")==package and after==o)
    except Exception as exc:
        result["error"]=str(exc)
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("package")
    p.add_argument("policy",nargs="?",help="Explicit laboratory fixture; never authorizes installation")
    a=p.parse_args()
    if a.policy:
        with open(a.policy) as f: policy=json.load(f)
    else:
        try: policy=load("store-policy").read_policy()
        except (OSError,ValueError) as exc:
            print(json.dumps({"schema":"fp360.preflight.v1","package":a.package,"applied":False,"installation_enabled":False,"preflight_passed":False,"checks":{},"error":str(exc)}))
            raise SystemExit(1)
    result=run(a.package,policy,load("store-origin").inspect,load("store-resolve").resolve,
               load("store-admission").assess,load("store-transaction-preview").preview)
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["preflight_passed"] else 1)
