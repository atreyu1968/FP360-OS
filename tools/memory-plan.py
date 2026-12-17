#!/usr/bin/env python3
"""Read-only ZRAM planning; never changes swap or kernel settings."""
import argparse
import json
from pathlib import Path

def plan(ram_mib, profile):
    if ram_mib <= 0:
        raise ValueError("RAM must be positive")
    percent={"lite":50,"education":35,"studio":25}[profile]
    return {"schema":"fp360.memory-plan.v1","ram_mib":ram_mib,"profile":profile,"suggested_percent":percent,"suggested_logical_zram_mib":min(4096,ram_mib*percent//100),"algorithm_candidate":"lz4","applied":False}

def inspect():
    ram=int(next(l.split()[1] for l in Path("/proc/meminfo").read_text().splitlines() if l.startswith("MemTotal:")))//1024
    devices=[]
    for p in sorted(Path("/sys/block").glob("zram*")):
        d={"device":p.name}
        for name in ("disksize","comp_algorithm","mm_stat"):
            try: d[name]=(p/name).read_text().strip()
            except OSError: d[name]=None
        devices.append(d)
    return ram,devices,Path("/proc/swaps").read_text().splitlines()[1:]

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--profile",choices=["lite","education","studio"],default="lite")
    a=p.parse_args()
    ram,devices,swaps=inspect()
    r=plan(ram,a.profile)
    r["existing_zram"]=devices
    r["active_swap_count"]=len(swaps)
    r["requires_review"]=bool(devices or swaps)
    print(json.dumps(r,indent=2))
if __name__=="__main__":
    main()
