#!/usr/bin/env python3
"""Combine conservative simulation and protected-package evaluation."""
import importlib.util
import json
from pathlib import Path
def load(name):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+".py"))
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def run(plan_fn,protect_fn):
    result={"schema":"fp360.update-preflight.v1","applied":False,"installation_enabled":False,"preflight_passed":False,"origin_verified":False}
    try:
        plan=plan_fn()
        result["plan"]=plan
        protection=protect_fn(plan)
        result["protection"]=protection
        result["preflight_passed"]=plan.get("simulation_ok") is True and protection.get("policy_passed") is True and plan.get("applied") is False and protection.get("applied") is False
    except Exception as exc:
        result["error"]=str(exc)
    return result
def main():
    result=run(load("update-plan").plan,load("update-protection").assess)
    print(json.dumps(result,indent=2))
    return 0 if result["preflight_passed"] else 1
if __name__=="__main__": raise SystemExit(main())
