"""Prepare native XFCE launchers in a trusted staging tree."""
import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
def stage(root):
    root=Path(root).resolve()
    if root==Path("/") or not root.is_dir():
        raise ValueError("Invalid staging root")
    panel=root/"etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml"
    tree=ET.parse(panel)
    plugins=tree.find("./property[@name='plugins']")
    ids=tree.find("./property[@name='panels']/property[@name='panel-1']/property[@name='plugin-ids']")
    if plugins is None or ids is None:
        raise ValueError("Panel structure missing")
    entries=json.loads((HERE/"quick-launchers.json").read_text())
    existing={x.get("name") for x in plugins}
    used={x.get("value") for x in ids}
    if any(f"plugin-{e['id']}" in existing or str(e["id"]) in used for e in entries):
        raise ValueError("Launcher ID collision")
    for offset,e in enumerate(entries):
        n=str(e["id"])
        filename=f"fp360-{n}.desktop"
        target=root/f"etc/skel/.config/xfce4/panel/launcher-{n}/{filename}"
        if not target.resolve().is_relative_to(root):
            raise ValueError("Invalid target")
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text("[Desktop Entry]\nType=Application\nName="+e["name"]+"\nExec="+e["exec"]+"\nIcon="+e["icon"]+"\nTerminal=false\n")
        node=ET.SubElement(plugins,"property",name="plugin-"+n,type="string",value="launcher")
        items=ET.SubElement(node,"property",name="items",type="array")
        ET.SubElement(items,"value",type="string",value=filename)
        ids.insert(2+offset,ET.Element("value",type="int",value=n))
    tree.write(panel,encoding="utf-8",xml_declaration=True)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root",type=Path)
    stage(p.parse_args().root)
