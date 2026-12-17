#!/usr/bin/env python3
"""Evaluate a simulated update against an explicit protected package policy."""
import argparse
import json
from pathlib import Path
import re
BASE={"linux-image-amd64","systemd","systemd-sysv","live-config","lightdm","xfce4-session","xfce4-panel","xfdesktop4","network-manager","fp360-tools","apt","dpkg","sudo"}
def assess(plan,extra=()):
    if plan.get("schema")!="fp360.update-plan.v1" or plan.get("applied") is not False or plan.get("installation_enabled") is not False:
        raise ValueError("Invalid simulation")
    protected=BASE|set(extra)
    if any(not isinstance(x,str) or not re.fullmatch(r"[a-z0-9][a-z0-9+.-]+",x) for x in protected): raise ValueError("Invalid protected package")
    reasons=[]
    if plan.get("simulation_ok") is not True: reasons.append("simulation-failed")
    blocked=[]
    for action in plan["actions"]:
        kind=action["action"]
        name=action["package"].split(":")[0]
        if kind not in ("Inst","Conf","Remv","Purg"): raise ValueError("Unknown action")
        if kind in ("Remv","Purg"):
            blocked.append({"package":name,"protected":name in protected,"action":kind})
    if blocked or plan.get("removals"): reasons.append("removal-forbidden")
    return {"schema":"fp360.update-protection.v1","policy_passed":not reasons,"reasons":reasons,"blocked":blocked,"protected_packages":sorted(protected),"applied":False,"installation_enabled":False}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("plan",type=Path)
    p.add_argument("--protect",action="append",default=[])
    a=p.parse_args()
    try: result=assess(json.loads(a.plan.read_text()),a.protect)
    except (OSError,ValueError,TypeError,KeyError) as e: p.exit(2,str(e)+"\n")
    print(json.dumps(result,indent=2))
    return 0 if result["policy_passed"] else 1
if __name__=="__main__": raise SystemExit(main())
