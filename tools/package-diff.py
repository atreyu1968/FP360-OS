#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import subprocess
def index(data):
    if data.get("schema")!="fp360.package-inventory.v1": raise ValueError("Invalid schema")
    entries={}
    for item in data["packages"]:
        key=(item["name"],item["architecture"])
        if key in entries or not all(isinstance(v,str) and v for v in (*key,item["version"])): raise ValueError("Invalid package")
        entries[key]=item["version"]
    if len(entries)!=data["count"]: raise ValueError("Count mismatch")
    return entries
def compare(old,new):
    a,b=index(old),index(new)
    changes=[]
    for key in sorted(a.keys()|b.keys()):
        x,y=a.get(key),b.get(key)
        if x==y: continue
        if x is None: kind="added"
        elif y is None: kind="removed"
        else:
            rc=subprocess.run(["dpkg","--compare-versions",x,"lt",y],capture_output=True,timeout=5).returncode
            if rc==0: kind="upgraded"
            elif rc==1:
                rc=subprocess.run(["dpkg","--compare-versions",x,"gt",y],capture_output=True,timeout=5).returncode
                if rc not in (0,1): raise ValueError("Invalid Debian version")
                kind="downgraded" if rc==0 else "equivalent-version"
            else: raise ValueError("Invalid Debian version")
        changes.append(dict(name=key[0],architecture=key[1],before=x,after=y,change=kind))
    return {"schema":"fp360.package-diff.v1","changes":changes,"count":len(changes),"applied":False}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("old",type=Path);p.add_argument("new",type=Path)
    a=p.parse_args()
    try: print(json.dumps(compare(json.loads(a.old.read_text()),json.loads(a.new.read_text())),indent=2))
    except (ValueError,OSError,KeyError,TypeError,subprocess.TimeoutExpired) as e: p.exit(2,str(e)+"\n")
if __name__=="__main__": main()
