#!/usr/bin/env python3
"""Read-only APT installation preview. Never elevates privileges."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess
spec=importlib.util.spec_from_file_location("catalog",Path(__file__).with_name("software-catalog.py"))
catalog=importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)

def plan(package,runner=subprocess.run):
    if package not in {p for p,_,_ in catalog.CATALOG}:
        raise ValueError("Paquete fuera del catálogo")
    args=["/usr/bin/apt-get","-s","--no-remove","install",package]
    result=runner(args,capture_output=True,text=True,timeout=60,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"},check=False)
    changes=[]
    for line in result.stdout.splitlines():
        if line.startswith(("Inst ","Conf ","Remv ","Purg ")):
            action,name,*rest=line.split()
            changes.append({"action":action,"package":name,"detail":" ".join(rest)})
    removal=any(c["action"] in ("Remv","Purg") for c in changes)
    return {"schema":"fp360.install-plan.v1","package":package,"simulation_ok":result.returncode==0 and not removal,"changes":changes,"output":result.stdout,"errors":result.stderr,"applied":False,"authorization_required":True}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("package")
    args=parser.parse_args()
    try:
        result=plan(args.package)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        raise SystemExit(0 if result["simulation_ok"] else 1)
    except (ValueError,OSError,subprocess.TimeoutExpired) as exc:
        parser.exit(1,str(exc)+"\n")
