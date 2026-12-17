#!/usr/bin/env python3
"""Read-only Linux performance sampling, no personal identifiers."""
import argparse
import json
from pathlib import Path
import statistics
import time

def snapshot():
    mem={}
    for line in Path("/proc/meminfo").read_text().splitlines():
        key, value=line.split(":",1)
        mem[key]=int(value.split()[0])
    cpu=list(map(int,Path("/proc/stat").read_text().splitlines()[0].split()[1:9]))
    return {"total":sum(cpu),"idle":cpu[3]+cpu[4],"ram_used_mib":round((mem["MemTotal"]-mem["MemAvailable"])/1024,2),"ram_total_mib":round(mem["MemTotal"]/1024,2),"swap_used_mib":round((mem["SwapTotal"]-mem["SwapFree"])/1024,2)}

def interval(a,b):
    total=b["total"]-a["total"]
    idle=b["idle"]-a["idle"]
    if total<=0 or not 0<=idle<=total:
        raise ValueError("Invalid CPU counter delta")
    return {"cpu_busy_percent":round(100*(total-idle)/total,2),"ram_used_mib":b["ram_used_mib"],"swap_used_mib":b["swap_used_mib"]}

def summarize(samples):
    return {key:{"mean":round(statistics.mean(s[key] for s in samples),2),"max":max(s[key] for s in samples)} for key in samples[0]}

def collect(count,delay,label):
    start=time.monotonic()
    prev=snapshot()
    ram=prev["ram_total_mib"]
    samples=[]
    for _ in range(count):
        time.sleep(delay)
        now=snapshot()
        samples.append(interval(prev,now))
        prev=now
    return {"schema":"fp360.performance.v1","label":label,"sample_count":count,"interval_seconds":delay,"elapsed_seconds":round(time.monotonic()-start,2),"ram_total_mib":ram,"samples":samples,"summary":summarize(samples),"scope":"system-wide Linux counters; not application-specific"}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--count",type=int,default=10)
    p.add_argument("--interval",type=float,default=1)
    p.add_argument("--label",choices=["baseline","optimized","restored"],default="baseline")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if not 2<=a.count<=120 or not 0.2<=a.interval<=10:
        p.error("count 2–120; interval 0.2–10 seconds")
    report=collect(a.count,a.interval,a.label)
    data=json.dumps(report,indent=2)+"\n"
    if a.output:
        with a.output.open("x",encoding="utf-8") as f:
            f.write(data)
    else:
        print(data,end="")
if __name__=="__main__":
    main()
