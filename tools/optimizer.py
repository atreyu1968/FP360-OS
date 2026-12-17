#!/usr/bin/env python3
"""Explicit, reversible per-user XFCE compositor settings."""
import argparse
import json
import os
from pathlib import Path
import subprocess

CHANNEL="xfwm4"
PROPERTY="/general/use_compositing"
PROFILES={"lite":False,"education":True,"studio":True}

def xf(*args):
    return subprocess.run(["xfconf-query","-c",CHANNEL,"-p",PROPERTY,*args],check=True,capture_output=True,text=True).stdout.strip()

def current():
    value=xf()
    if value not in ("true","false"):
        raise ValueError("Unexpected compositor setting")
    return value=="true"

def change(value):
    xf("-s",str(value).lower())
    if current()!=value:
        raise RuntimeError("Setting verification failed")

def apply(profile, backup):
    old=current()
    new=PROFILES[profile]
    # Exclusive creation: never overwrite the original recovery state.
    with backup.open("x",encoding="utf-8") as f:
        json.dump({"schema":"fp360.optimizer.v1","compositor":old},f)
        f.flush()
        os.fsync(f.fileno())
    try:
        change(new)
    except Exception:
        try:
            change(old)
        except Exception:
            pass
        raise
    return {"before":old,"after":new,"backup":str(backup)}

def restore(backup):
    data=json.loads(backup.read_text())
    if data.get("schema")!="fp360.optimizer.v1" or type(data.get("compositor")) is not bool:
        raise ValueError("Invalid backup")
    change(data["compositor"])
    return {"restored":data["compositor"],"backup_retained":True}

def main():
    parser=argparse.ArgumentParser(description="FP360 Optimizer: compositor XFCE, reversible")
    parser.add_argument("action",choices=["plan","apply","restore"])
    parser.add_argument("--profile",choices=PROFILES,default="lite")
    parser.add_argument("--backup",type=Path)
    args=parser.parse_args()
    if args.action=="plan":
        print(json.dumps({"profile":args.profile,"compositor":PROFILES[args.profile],"changes_applied":False}))
        return 0
    if os.geteuid()==0:
        parser.error("Run as the desktop user, not root")
    if args.backup is None:
        parser.error("--backup is required")
    try:
        result=apply(args.profile,args.backup) if args.action=="apply" else restore(args.backup)
        print(json.dumps(result))
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as exc:
        parser.exit(1,f"Optimizer: {exc}; retain any backup for recovery\n")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
