"""Read-only discovery of XFCE panel configuration in a trusted staging tree."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

def discover(root):
    matches=[]
    for path in sorted(Path(root).rglob("xfce4-panel.xml")):
        if path.is_symlink() or not path.is_file():
            continue
        tree=ET.parse(path)
        for node in tree.findall(".//property[@name='plugins']/property"):
            name=node.get("name","")
            if node.get("value")=="whiskermenu" and name.startswith("plugin-") and name[7:].isdigit():
                matches.append({"panel":str(path.relative_to(root)), "plugin_id":int(name[7:])})
    return {"schema":"fp360.panel-discovery.v1","matches":matches,"unique":len(matches)==1,"applied":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root",type=Path)
    a=p.parse_args()
    if not a.root.is_dir(): p.error("Directorio inexistente")
    result=discover(a.root)
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["unique"] else 1)
