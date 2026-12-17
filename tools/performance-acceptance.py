#!/usr/bin/env python3
"""Evaluate repeated idle measurements against experimental Lite targets."""
import argparse
import json
import math
import statistics
from pathlib import Path
def evaluate(reports):
    if len(reports)<3: raise ValueError("At least three series required")
    ram=[];cpu=[]
    for report in reports:
        if report.get("schema")!="fp360.idle-series.v1": raise ValueError("Invalid schema")
        if report.get("duration_seconds",0)<60 or report.get("settled_seconds",0)<120: raise ValueError("Insufficient measurement period")
        for key,dest,limit in (("mean_ram_mib",ram,1048576),("mean_cpu_percent",cpu,100)):
            v=report[key]
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=limit: raise ValueError("Invalid measurement")
            dest.append(v)
    metrics={"ram_mib":statistics.median(ram),"cpu_percent":statistics.median(cpu)}
    checks={"ram_target_met":metrics["ram_mib"]<=650,"cpu_target_met":metrics["cpu_percent"]<=3}
    return {"schema":"fp360.idle-acceptance.v1","series":len(reports),"medians":metrics,"checks":checks,"idle_targets_met":all(checks.values()),"hardware_certified":False,"source":"submitted measurements"}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("reports",nargs="+",type=Path)
    a=p.parse_args()
    try: result=evaluate([json.loads(x.read_text()) for x in a.reports])
    except (ValueError,OSError,KeyError,TypeError) as e: p.exit(2,str(e)+"\n")
    print(json.dumps(result,indent=2))
    return 0 if result["idle_targets_met"] else 1
if __name__=="__main__": raise SystemExit(main())
