#!/usr/bin/env python3
"""Offline, read-only installed desktop audit; run as a normal desktop user."""
import json
import os
from pathlib import Path
import shutil
import subprocess
def run(args):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=10)
        return p.stdout.strip() if p.returncode==0 else None
    except (OSError,subprocess.TimeoutExpired):
        return None
def evaluate(uid,cmdline,locale,zone,desktop,commands,network):
    checks={"normal_user":uid!=0,"not_live":"boot=live" not in cmdline.split(),"spanish_locale":bool(locale and locale.startswith("es_ES")),"canary_timezone":zone=="Atlantic/Canary","xfce_session":bool(desktop and "xfce" in desktop.lower()),"required_commands":all(commands.values()) and bool(commands)}
    return {"schema":"fp360.postinstall.v1","checks":checks,"commands":commands,"network_manager_active":network=="active","checks_passed":all(checks.values()),"internet_tested":False,"persistence_verified":False,"applied":False}
def collect():
    names=("thunar","firefox-esr","xfce4-panel","libreoffice","fp360-software-center")
    return evaluate(os.geteuid(),Path("/proc/cmdline").read_text(),os.environ.get("LC_ALL") or os.environ.get("LANG"),run(["timedatectl","show","-p","Timezone","--value"]),os.environ.get("XDG_CURRENT_DESKTOP"),{n:shutil.which(n) is not None for n in names},run(["systemctl","is-active","NetworkManager"]))
if __name__=="__main__":
    result=collect()
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["checks_passed"] else 1)
