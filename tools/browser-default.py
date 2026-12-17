#!/usr/bin/env python3
"""Explicit per-user browser preference, without administrative privileges."""
import argparse
import json
import os
import shutil
import subprocess
def configure(choice,apply,which=shutil.which,run=subprocess.run):
    binary,desktop={"chrome":("google-chrome-stable","google-chrome.desktop"),"firefox":("firefox-esr","firefox-esr.desktop")}[choice]
    if not which(binary): raise ValueError("Navegador no instalado")
    def call(args):
        return run(args,check=True,capture_output=True,text=True,timeout=20).stdout.strip()
    previous=call(["xdg-settings","get","default-web-browser"])
    if apply:
        call(["xdg-settings","set","default-web-browser",desktop])
    current=call(["xdg-settings","get","default-web-browser"])
    return {"previous":previous,"requested":desktop,"current":current,"applied":apply,"verified":current==desktop}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("browser",choices=["chrome","firefox"])
    p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    if os.geteuid()==0: p.error("Ejecutar como usuario normal")
    try:
        result=configure(a.browser,a.apply)
    except (ValueError,OSError,subprocess.SubprocessError) as e:
        p.exit(1,str(e)+"\n")
    print(json.dumps(result,indent=2))
    return int(a.apply and not result["verified"])
if __name__=="__main__": raise SystemExit(main())
