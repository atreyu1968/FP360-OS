#!/usr/bin/env python3
"""Read-only XDG autostart inventory; never executes desktop entries."""
import configparser
import json
import os
from pathlib import Path

def inventory(dirs):
    entries={}
    for directory in dirs:
        for path in sorted(directory.glob("*.desktop")):
            if path.name in entries:
                continue
            item={"id":path.name,"scope":"user" if directory==dirs[0] else "system","status":"review","hidden":None}
            try:
                cfg=configparser.ConfigParser(interpolation=None,strict=False)
                with path.open(encoding="utf-8") as f:
                    cfg.read_file(f)
                section=cfg["Desktop Entry"]
                item["hidden"]=section.getboolean("Hidden",fallback=False)
                item["status"]="hidden" if item["hidden"] else "conditional-review"
                item["only_show_in"]=section.get("OnlyShowIn","")
                item["not_show_in"]=section.get("NotShowIn","")
                item["has_try_exec"]=bool(section.get("TryExec"))
            except (OSError,ValueError,KeyError,configparser.Error):
                item["status"]="invalid-review"
            entries[path.name]=item
    return {"schema":"fp360.startup-plan.v1","entries":list(entries.values()),"applied":False}

def main():
    home=Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config")
    system=[Path(p) for p in (os.environ.get("XDG_CONFIG_DIRS") or "/etc/xdg").split(":") if p.startswith("/")]
    print(json.dumps(inventory([home/"autostart"]+[p/"autostart" for p in system]),indent=2))
if __name__=="__main__":
    main()
