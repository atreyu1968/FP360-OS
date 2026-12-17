#!/usr/bin/env python3
"""Read-only block-device capability report; no serials, mount paths or writes."""
import json
from pathlib import Path
import shutil

def read(path):
    try:
        return path.read_text().strip()
    except OSError:
        return None

def number(path):
    value=read(path)
    try:
        return int(value)
    except (ValueError,TypeError):
        return None

def classify(rotational,discard):
    return {"media":{0:"nonrotational",1:"rotational"}.get(rotational,"unknown"),
            "discard_advertised":None if discard is None else discard>0,
            "recommendation":"review periodic TRIM compatibility" if rotational==0 and discard is not None and discard>0 else "no automatic storage changes"}

def collect(root=Path("/sys/block")):
    devices=[]
    for p in sorted(root.iterdir()):
        if p.name.startswith(("loop","ram","zram","dm-","md","sr","fd")):
            continue
        r=number(p/"queue/rotational")
        d=number(p/"queue/discard_max_bytes")
        sectors=number(p/"size")
        devices.append({"device_index":len(devices)+1,"capacity_bytes":None if sectors is None else sectors*512,**classify(r,d)})
    usage=shutil.disk_usage("/")
    return {"schema":"fp360.storage-plan.v1","devices":devices,"root_free_bytes":usage.free,"root_total_bytes":usage.total,"applied":False,"notes":["Root may be a live overlay or container filesystem.","Nonrotational does not prove SSD; advertised discard does not prove filesystem TRIM safety."]}
if __name__=="__main__":
    print(json.dumps(collect(),indent=2))
