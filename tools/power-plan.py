#!/usr/bin/env python3
"""Read-only CPU frequency and power supply capabilities."""
import json
from pathlib import Path

def read(p):
    try: return p.read_text().strip()
    except OSError: return None

def collect(sys=Path("/sys")):
    policies=[]
    for p in sorted((sys/"devices/system/cpu/cpufreq").glob("policy*")):
        policies.append({"policy":p.name,"driver":read(p/"scaling_driver"),"governor":read(p/"scaling_governor"),"available_governors":(read(p/"scaling_available_governors") or "").split(),"energy_preference":read(p/"energy_performance_preference"),"available_preferences":(read(p/"energy_performance_available_preferences") or "").split()})
    supplies=[]
    for p in sorted((sys/"class/power_supply").glob("*")):
        kind=read(p/"type")
        if kind in ("Battery","Mains","USB","USB_C"):
            supplies.append({"type":kind,"status":read(p/"status"),"capacity_percent":read(p/"capacity") if kind=="Battery" else None,"online":read(p/"online")})
    return {"schema":"fp360.power-plan.v1","policies":policies,"supplies":supplies,"applied":False,"recommendation":"Review available driver-specific settings; preserve thermal protections and existing power manager."}
if __name__=="__main__":
    print(json.dumps(collect(),indent=2))
