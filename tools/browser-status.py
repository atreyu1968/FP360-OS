#!/usr/bin/env python3
"""Read-only browser availability and default desktop handler."""
import json
import shutil
import subprocess
def query():
    try:
        p=subprocess.run(["xdg-settings","get","default-web-browser"],capture_output=True,text=True,timeout=10)
        return p.stdout.strip() if p.returncode==0 else None
    except (OSError,subprocess.TimeoutExpired):
        return None
def evaluate(chrome,firefox,default):
    return {"schema":"fp360.browser-status.v1","preferred":"google-chrome-stable","chrome_available":chrome,"firefox_available":firefox,"default_desktop":default,"preferred_configured":bool(chrome and default=="google-chrome.desktop"),"applied":False}
if __name__=="__main__":
    print(json.dumps(evaluate(bool(shutil.which("google-chrome-stable")),bool(shutil.which("firefox-esr")),query()),indent=2))
