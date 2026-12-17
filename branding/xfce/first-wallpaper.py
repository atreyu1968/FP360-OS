"""One-time wallpaper setup for a new XFCE user; not yet enabled."""
import importlib.util
import os
from pathlib import Path
import subprocess
import time
spec=importlib.util.spec_from_file_location("wallpaper_plan",Path(__file__).with_name("wallpaper-plan.py"))
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def apply_once(marker, query, available, pause=time.sleep):
    if marker.exists():
        return "already-configured"
    if not available:
        return "missing-wallpaper"
    for attempt in range(10):
        paths=m.plan(query(["-l"]).splitlines())["properties"]
        if paths:
            break
        pause(2)
    else:
        return "no-properties"
    marker.parent.mkdir(parents=True,exist_ok=True)
    # Reserve before writing so a later login cannot overwrite user preferences.
    try:
        with marker.open("x") as f:
            f.write("attempted\n")
    except FileExistsError:
        return "already-configured"
    for path in paths:
        query(["-p",path,"-s",m.WALLPAPER])
    marker.write_text("completed\n")
    return "completed"

def main():
    if os.geteuid()==0:
        raise SystemExit("No ejecutar como root")
    state=Path(os.environ.get("XDG_STATE_HOME") or Path.home()/".local/state")
    def query(args):
        return subprocess.run(["xfconf-query","-c","xfce4-desktop",*args],check=True,capture_output=True,text=True,timeout=10).stdout
    print(apply_once(state/"fp360/wallpaper-v1",query,Path(m.WALLPAPER).is_file()))

if __name__=="__main__":
    main()
