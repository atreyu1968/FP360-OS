#!/usr/bin/env python3
"""Read-only Chrome installation readiness check; no network or privilege escalation."""
import json
import subprocess
from pathlib import Path
def run(args):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=20)
        return p.stdout.strip() if p.returncode==0 else None
    except (OSError,subprocess.TimeoutExpired):
        return None
def evaluate(arch,os_id,codename,candidate):
    checks={"amd64":arch=="amd64","debian_trixie":os_id=="debian" and codename=="trixie","candidate_available":bool(candidate and candidate!="(none)")}
    return {"schema":"fp360.chrome-plan.v1","package":"google-chrome-stable","official_download":"https://www.google.com/chrome/","checks":checks,"candidate":candidate,"origin_verified":False,"signature_verified":False,"installation_authorized":False,"ready_to_install":False,"applied":False}
def collect():
    osinfo={}
    for line in Path("/etc/os-release").read_text().splitlines():
        if "=" in line:
            k,v=line.split("=",1)
            osinfo[k]=v.strip('"')
    policy=run(["apt-cache","policy","google-chrome-stable"]) or ""
    candidate=next((x.split(":",1)[1].strip() for x in policy.splitlines() if x.strip().startswith("Candidate:")),None)
    return evaluate(run(["dpkg","--print-architecture"]),osinfo.get("ID"),osinfo.get("VERSION_CODENAME"),candidate)
if __name__=="__main__":
    print(json.dumps(collect(),indent=2))
