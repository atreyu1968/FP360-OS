#!/usr/bin/env python3
"""Read-only authorization check for the calling desktop user."""
import json
import os
import subprocess

ACTION = "org.freedesktop.packagekit.package-install"

def classify(code, output):
    if code == 0:
        return "authorized"
    if code == 1:
        return "denied"
    if code == 2 and "Authorization requires authentication" in output:
        return "authentication-required"
    return "unavailable"

def check():
    result = {"schema": "fp360.store-authorization.v1", "action": ACTION,
              "state": "unavailable", "applied": False, "installation_enabled": False}
    if os.getuid() == 0:
        result["reason"] = "Desktop client must not run as root"
        return result
    try:
        with open("/proc/self/stat") as stream:
            start = stream.read().rsplit(")", 1)[1].split()[19]
        subject = f"{os.getpid()},{start},{os.getuid()}"
        proc = subprocess.run(["/usr/bin/pkcheck", "--action-id", ACTION, "--process", subject],
                              capture_output=True, text=True, timeout=15,
                              env={**os.environ, "LC_ALL": "C"})
        result["state"] = classify(proc.returncode, proc.stdout + proc.stderr)
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired) as exc:
        result["reason"] = type(exc).__name__
    return result

if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
