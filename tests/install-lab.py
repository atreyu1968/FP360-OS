#!/usr/bin/env python3
"""Launch an interactive installation or disk-only boot in an isolated lab."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
def command(directory,firmware,phase,iso=None):
    directory=directory.resolve(strict=True)
    disk=directory/(firmware+".qcow2")
    if disk.is_symlink() or not disk.is_file(): raise ValueError("Expected regular lab disk")
    info=json.loads(subprocess.check_output(["qemu-img","info","--output=json",str(disk)],text=True))
    if info.get("format")!="qcow2" or info.get("virtual-size")!=32*1024**3 or info.get("backing-filename") or info.get("full-backing-filename") or info.get("format-specific",{}).get("data",{}).get("data-file"): raise ValueError("Expected independent 32 GiB qcow2")
    args=["qemu-system-x86_64","-machine","q35","-accel","kvm" if os.access("/dev/kvm",os.R_OK|os.W_OK) else "tcg","-m","4096","-smp","2","-nic","none","-drive","file="+str(disk).replace(",",",,")+",format=qcow2,if=virtio","-boot","order=d" if phase=="install" else "order=c"]
    if phase=="install":
        if iso is None or not iso.is_file(): raise ValueError("ISO required")
        args+=["-cdrom",str(iso.resolve())]
    elif iso is not None: raise ValueError("Disk boot must not attach ISO")
    if firmware=="uefi":
        code=Path("/usr/share/OVMF/OVMF_CODE_4M.fd")
        template=Path("/usr/share/OVMF/OVMF_VARS_4M.fd")
        variables=directory/"uefi-vars.fd"
        if not code.is_file() or not template.is_file(): raise ValueError("Missing OVMF")
        if variables.is_symlink(): raise ValueError("Invalid variables file")
        if not variables.exists():
            if phase!="install": raise ValueError("Missing persistent UEFI variables")
            with variables.open("xb") as f: f.write(template.read_bytes())
        args+=["-drive",f"if=pflash,format=raw,readonly=on,file={code}","-drive","if=pflash,format=raw,file="+str(variables).replace(",",",,")]
    return args
def main():
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    p.add_argument("--firmware",choices=["bios","uefi"],required=True)
    p.add_argument("--phase",choices=["install","boot"],required=True)
    p.add_argument("--iso",type=Path)
    p.add_argument("--launch",action="store_true")
    a=p.parse_args()
    args=command(a.directory,a.firmware,a.phase,a.iso)
    print(json.dumps(args),flush=True)
    if a.launch: return subprocess.call(args)
    return 0
if __name__=="__main__": raise SystemExit(main())
