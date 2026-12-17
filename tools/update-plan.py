#!/usr/bin/env python3
"""Simulate conservative APT upgrades without changing the system."""
import json
import subprocess
def plan(runner=subprocess.run):
    proc=runner(["/usr/bin/apt-get","-s","--no-remove","upgrade"],capture_output=True,text=True,timeout=120,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"})
    actions=[]
    for line in proc.stdout.splitlines():
        parts=line.split(maxsplit=2)
        if len(parts)>=2 and parts[0] in ("Inst","Conf","Remv","Purg"):
            actions.append({"action":parts[0],"package":parts[1],"detail":parts[2] if len(parts)>2 else ""})
    removals=[x for x in actions if x["action"] in ("Remv","Purg")]
    return {"schema":"fp360.update-plan.v1","mode":"conservative-upgrade","simulation_ok":proc.returncode==0 and not removals,"actions":actions,"removals":removals,"output":proc.stdout,"errors":proc.stderr,"applied":False,"installation_enabled":False}
def main():
    try: result=plan()
    except (OSError,subprocess.TimeoutExpired) as e:
        print(json.dumps({"schema":"fp360.update-plan.v1","simulation_ok":False,"applied":False,"installation_enabled":False,"error":str(e)}))
        return 2
    print(json.dumps(result,indent=2))
    return 0 if result["simulation_ok"] else 1
if __name__=="__main__": raise SystemExit(main())
