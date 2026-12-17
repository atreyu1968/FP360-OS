#!/usr/bin/env python3
"""Read-only checks of an installed FP360 candidate."""
import json
from pathlib import Path
import subprocess
def evaluate(cmdline,rootfs,firmware,packages):
    checks={"not_live":not any(x=="boot=live" or x.startswith("live-media") for x in cmdline.split()),"persistent_root_candidate":rootfs in ("ext4","btrfs","xfs"),"firmware_detected":firmware in ("bios","uefi"),"required_packages":all(packages.values()) and bool(packages)}
    return {"schema":"fp360.installed-check.v1","firmware":firmware,"root_filesystem":rootfs,"packages":packages,"checks":checks,"checks_passed":all(checks.values()),"persistence_verified":False,"applied":False}
def collect():
    root=subprocess.check_output(["findmnt","-n","-o","FSTYPE","/"],text=True,timeout=10).strip()
    packages={}
    for name in ("fp360-tools","lightdm","xfce4-session","linux-image-amd64"):
        p=subprocess.run(["dpkg-query","-W","-f=${Status}",name],capture_output=True,text=True,timeout=10)
        packages[name]=p.returncode==0 and p.stdout=="install ok installed"
    return evaluate(Path("/proc/cmdline").read_text(),root,"uefi" if Path("/sys/firmware/efi").is_dir() else "bios",packages)
if __name__=="__main__":
    d=collect();print(json.dumps(d,indent=2));raise SystemExit(0 if d["checks_passed"] else 1)
