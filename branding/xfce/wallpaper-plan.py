"""Read-only plan for existing XFCE wallpaper properties."""
import argparse
import json
import re
import subprocess
from pathlib import Path
WALLPAPER="/usr/share/backgrounds/fp360/fp360-corporate.svg"
def plan(properties):
    paths=sorted(set(p.strip() for p in properties if re.fullmatch(r"/backdrop/screen[0-9]+/monitor[^/]+/(?:workspace[0-9]+/)?last-image",p.strip())))
    return {"schema":"fp360.wallpaper-plan.v1","wallpaper":WALLPAPER,"available":Path(WALLPAPER).is_file(),"properties":paths,"applied":False}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.parse_args()
    try:
        result=subprocess.run(["xfconf-query","-c","xfce4-desktop","-l"],capture_output=True,text=True,timeout=10,check=True)
        print(json.dumps(plan(result.stdout.splitlines()),indent=2))
    except (OSError,subprocess.SubprocessError) as exc:
        p.exit(1,"No se pudo consultar XFCE: "+str(exc)+"\n")
