#!/usr/bin/env python3
"""Prepare a fresh read-only transaction preview; never install."""
import argparse
import importlib.util
import json
from pathlib import Path
import hashlib

spec = importlib.util.spec_from_file_location("planner", Path(__file__).with_name("store-install-plan.py"))
planner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(planner)

def preview(package, planner_fn=planner.plan):
    data = planner_fn(package)
    if data.get("schema") != "fp360.install-plan.v1" or data.get("applied") is not False or data.get("package") != package:
        raise ValueError("Invalid plan")
    changes = data["changes"]
    viable = data.get("simulation_ok") is True and all(c["action"] in ("Inst","Conf") for c in changes)
    canonical = json.dumps({"package":package,"changes":changes}, sort_keys=True, separators=(",",":"))
    return {"schema":"fp360.transaction-preview.v1","package":package,
            "viable":viable,"changes":changes,"plan_digest":hashlib.sha256(canonical.encode()).hexdigest(),
            "applied":False,"installation_enabled":False,"authorization_required":True}

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("package")
    args=parser.parse_args()
    try:
        result=preview(args.package)
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(2,str(exc)+"\n")
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["viable"] else 1)
