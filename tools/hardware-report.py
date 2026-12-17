#!/usr/bin/env python3
"""Read-only, offline hardware report; no serial numbers, MACs or user names."""
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import time

def read(path):
    try:
        return path.read_text().strip()
    except OSError:
        return ""

def meminfo(proc):
    result = {}
    for line in read(proc / "meminfo").splitlines():
        key, sep, value = line.partition(":")
        fields = value.split()
        if sep and len(fields) == 2 and fields[1] == "kB":
            try:
                result[key] = int(fields[0]) // 1024
            except ValueError:
                pass
    return result

def cpu_ticks(proc):
    first = read(proc / "stat").splitlines()
    if not first or not first[0].startswith("cpu "):
        return None
    try:
        values = [int(x) for x in first[0].split()[1:9]]
        if len(values) < 5:
            return None
        return sum(values), values[3] + values[4]
    except ValueError:
        return None

def cpu_usage(before, after):
    if before is None or after is None:
        return None
    total, idle = after[0]-before[0], after[1]-before[1]
    if total <= 0 or idle < 0 or idle > total:
        return None
    return round(100*(total-idle)/total, 1)

def recommend(ram_mib, cpus, arch):
    if arch not in ("x86_64", "amd64"):
        return "unsupported"
    if ram_mib is None or not cpus:
        return "unknown"
    # Allow for RAM reserved by integrated graphics/firmware.
    if ram_mib < 1800:
        return "below-experimental-minimum"
    if ram_mib >= 15000 and cpus >= 4:
        return "studio"
    if ram_mib >= 7500 and cpus >= 4:
        return "education"
    return "lite"

def collect(proc=Path("/proc"), sysfs=Path("/sys"), sample=2.0):
    before = cpu_ticks(proc)
    time.sleep(sample)
    after = cpu_ticks(proc)
    mem = meminfo(proc)
    total, available = mem.get("MemTotal"), mem.get("MemAvailable")
    cpu_count = os.cpu_count()
    try:
        cpu_count = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        pass
    disks = {"rotational": 0, "nonrotational": 0, "unknown": 0}
    zram = 0
    for device in (sysfs / "block").glob("*"):
        if device.name.startswith("zram"):
            try:
                zram += int(read(device / "disksize")) // (1024*1024)
            except ValueError:
                pass
            continue
        if device.name.startswith(("loop", "ram", "dm-", "md", "sr", "fd")):
            continue
        flag = read(device / "queue" / "rotational")
        disks[{"1":"rotational","0":"nonrotational"}.get(flag,"unknown")] += 1
    arch = platform.machine()
    free_gib = round(shutil.disk_usage("/").free/(1024**3), 2)
    profile = recommend(total, cpu_count, arch)
    notes = ["Profile is advisory; Craft/FP360 compatibility and GPU performance are not certified.",
             "CPU usage is a short sample, not a benchmark. Root free space may refer to a Live overlay.",
             "Nonrotational devices can include USB or virtual disks; physical SSD is not guaranteed."]
    if total is not None and total < 3500:
        notes.append("Low RAM: test one application at a time; 2 GiB class is experimental.")
    return {"schema": "fp360.hardware.v1", "architecture": arch, "logical_cpus_available":cpu_count,
            "ram_total_mib": total, "ram_available_mib":available,
            "ram_used_mib": max(0,total-available) if total is not None and available is not None else None,
            "swap_total_mib":mem.get("SwapTotal"), "swap_free_mib":mem.get("SwapFree"),
            "zram_capacity_mib":zram, "cpu_sample_percent":cpu_usage(before,after),
            "cpu_sample_seconds":sample, "boot_mode":"uefi" if (sysfs/"firmware/efi").is_dir() else "bios-or-unknown",
            "block_device_counts":disks, "root_free_gib":free_gib,
            "recommended_profile":profile, "notes":notes}

def main():
    parser = argparse.ArgumentParser(description="Diagnóstico local FP360 OS, sin modificar el sistema.")
    parser.add_argument("--sample", type=float, default=2.0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not sys.platform.startswith("linux"):
        parser.error("Linux required")
    if not 0.1 <= args.sample <= 30:
        parser.error("Sample must be between 0.1 and 30 seconds")
    report = json.dumps(collect(sample=args.sample), ensure_ascii=False, indent=2)+"\n"
    if args.output:
        try:
            with args.output.open("x", encoding="utf-8") as file:
                file.write(report)
        except OSError as exc:
            parser.error(str(exc))
    else:
        print(report, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
