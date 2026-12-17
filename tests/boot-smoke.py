#!/usr/bin/env python3
"""Boot a candidate ISO in isolated QEMU VMs, with no guest disk or network."""
import argparse
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time

READY = b"FP360_CI_GRAPHICAL_READY"
FAIL = b"FP360_CI_GRAPHICAL_TIMEOUT"

def screenshot(sockpath, destination):
    try:
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(4)
            s.connect(str(sockpath))
            with s.makefile("rwb") as stream:
                stream.readline()
                for request in [
                    {"execute": "qmp_capabilities", "id": 1},
                    {"execute": "screendump", "arguments": {"filename": str(destination)}, "id": 2},
                ]:
                    stream.write((json.dumps(request) + "\n").encode())
                    stream.flush()
                    while True:
                        raw = stream.readline()
                        if not raw:
                            raise RuntimeError("QMP closed")
                        reply = json.loads(raw)
                        if reply.get("id") == request["id"]:
                            if "error" in reply:
                                raise RuntimeError(reply["error"])
                            break
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"Screenshot unavailable: {exc}")

def select_live(sockpath):
    # The default menu entry is Live system. Send Enter once after firmware startup.
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(10)
        s.connect(str(sockpath))
        with s.makefile("rwb") as stream:
            stream.readline()
            for request in [
                {"execute":"qmp_capabilities","id":1},
                {"execute":"send-key","arguments":{"keys":[{"type":"qcode","data":"ret"}]},"id":2},
            ]:
                stream.write((json.dumps(request)+"\n").encode())
                stream.flush()
                while True:
                    raw=stream.readline()
                    if not raw:
                        raise RuntimeError("QMP closed")
                    reply=json.loads(raw)
                    if reply.get("id")==request["id"]:
                        if "error" in reply:
                            raise RuntimeError(str(reply["error"]))
                        break

def run(iso, out, firmware, timeout, ram_mib=3072):
    serial = out / f"{firmware}.serial.log"
    serial.write_bytes(b"")
    error = out / f"{firmware}.qemu.log"
    start = time.monotonic()
    acceleration = "kvm" if os.access("/dev/kvm", os.R_OK | os.W_OK) else "tcg"
    with tempfile.TemporaryDirectory(prefix="fp360-qemu-") as tmp:
        tmp = Path(tmp)
        qmp = tmp / "qmp.sock"
        cmd = ["qemu-system-x86_64", "-machine", "q35", "-accel", acceleration,
               "-m", str(ram_mib), "-smp", "2", "-cdrom", str(iso), "-boot", "order=d",
               "-nic", "none", "-display", "none", "-serial", f"file:{serial}",
               "-qmp", f"unix:{qmp},server=on,wait=off", "-monitor", "none",
               "-no-reboot", "-smbios", "type=1,product=FP360-CI"]
        if firmware == "uefi":
            code = Path("/usr/share/OVMF/OVMF_CODE_4M.fd")
            template = Path("/usr/share/OVMF/OVMF_VARS_4M.fd")
            if not code.is_file() or not template.is_file():
                raise RuntimeError("Missing OVMF 4M firmware")
            variables = tmp / "vars.fd"
            shutil.copyfile(template, variables)
            cmd += ["-drive", f"if=pflash,format=raw,readonly=on,file={code}",
                    "-drive", f"if=pflash,format=raw,file={variables}"]
        result = "timeout"
        with error.open("wb") as log:
            proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT)
            try:
                # Alpha.4 timed out; a waiting boot menu is an unverified hypothesis.
                time.sleep(45 if acceleration == "tcg" else 15)
                if proc.poll() is None:
                    screenshot(qmp, out / f"{firmware}-before-selection.ppm")
                    select_live(qmp)
                    print(f"{firmware}: sent Enter to default Live menu entry", flush=True)
                while time.monotonic() - start < timeout:
                    data = serial.read_bytes()
                    if READY in data:
                        result = "pass"
                        break
                    if FAIL in data:
                        result = "guest-timeout"
                        break
                    if proc.poll() is not None:
                        result = f"qemu-exit-{proc.returncode}"
                        break
                    time.sleep(2)
                if proc.poll() is None:
                    screenshot(qmp, out / f"{firmware}.ppm")
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait()
        return {"firmware": firmware, "result": result,
                "seconds": round(time.monotonic()-start, 1),
                "acceleration": acceleration, "ram_mib": ram_mib}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("iso", type=Path)
    parser.add_argument("--out", type=Path, default=Path("boot-evidence"))
    parser.add_argument("--timeout", type=int, default=720)
    parser.add_argument("--ram-mib", type=int, choices=(2048,3072,4096,8192), default=3072)
    args = parser.parse_args()
    iso = args.iso.resolve(strict=True)
    if not iso.is_file():
        parser.error("ISO must be a file")
    out = args.out.resolve()
    try:
        out.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=out):
            pass
    except OSError as exc:
        parser.error(f"Cannot write evidence directory {out}: {exc}")
    results = []
    for firmware in ("bios", "uefi"):
        try:
            result = run(iso, out, firmware, args.timeout, args.ram_mib)
        except (OSError, RuntimeError) as exc:
            result = {"firmware": firmware, "result": "infrastructure-error", "detail": str(exc)}
        results.append(result)
        print(json.dumps(result), flush=True)
    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    return 0 if all(r["result"] == "pass" for r in results) else 1

if __name__ == "__main__":
    raise SystemExit(main())
