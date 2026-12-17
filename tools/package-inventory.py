#!/usr/bin/env python3
"""Read Debian dpkg status exported from the actual ISO filesystem."""
import argparse
import hashlib
import json
from pathlib import Path
import re
def inventory(raw):
    entries={}
    for stanza in re.split(r"\n\s*\n",raw.decode("utf-8")):
        fields={}
        for line in stanza.splitlines():
            if line.startswith((" ","\t")) or not line: continue
            key,sep,value=line.partition(":")
            if not sep or key in fields: raise ValueError("Malformed status stanza")
            fields[key]=value.strip()
        if fields.get("Status")!="install ok installed": continue
        name,version,arch=(fields.get(k,"") for k in ("Package","Version","Architecture"))
        if not re.fullmatch(r"[a-z0-9][a-z0-9+.-]+",name) or not version or not re.fullmatch(r"[a-z0-9-]+",arch):
            raise ValueError("Invalid installed package")
        key=(name,arch)
        if key in entries: raise ValueError("Duplicate installed package")
        entries[key]={"name":name,"version":version,"architecture":arch,"source":fields.get("Source",name)}
    if not entries: raise ValueError("No installed packages")
    return {"schema":"fp360.package-inventory.v1","source":"dpkg-status","status_sha256":hashlib.sha256(raw).hexdigest(),"count":len(entries),"packages":[entries[k] for k in sorted(entries)]}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("status",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        result=inventory(a.status.read_bytes())
        with a.output.open("x",encoding="utf-8") as f: json.dump(result,f,indent=2);f.write("\n")
    except (OSError,ValueError) as e: p.exit(2,str(e)+"\n")
if __name__=="__main__": main()
