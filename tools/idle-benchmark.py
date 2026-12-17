#!/usr/bin/env python3
"""Collect three idle series and evaluate Lite targets without system changes."""
import argparse
import importlib.util
import json
from pathlib import Path
import time
def load(name):
    s=importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+".py"))
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def benchmark(collect,evaluate,sleep=time.sleep,clock=time.monotonic):
    start=clock()
    sleep(120)
    settled=clock()-start
    reports=[];series=[]
    for i in range(3):
        raw=collect(60,1,"baseline")
        reports.append(raw)
        series.append({"schema":"fp360.idle-series.v1","duration_seconds":raw["elapsed_seconds"],"settled_seconds":settled,"mean_ram_mib":raw["summary"]["ram_used_mib"]["mean"],"mean_cpu_percent":raw["summary"]["cpu_busy_percent"]["mean"]})
    return {"schema":"fp360.idle-benchmark.v1","raw_reports":reports,"series":series,"acceptance":evaluate(series),"idle_condition_user_asserted":True,"applied":False}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--confirm-idle",action="store_true",required=True)
    a=p.parse_args()
    with a.output.open("x",encoding="utf-8") as f:
        result=benchmark(load("performance-monitor").collect,load("performance-acceptance").evaluate)
        json.dump(result,f,indent=2);f.write("\n")
    return 0 if result["acceptance"]["idle_targets_met"] else 1
if __name__=="__main__": raise SystemExit(main())
