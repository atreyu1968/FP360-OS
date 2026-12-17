"""Stage the menu only when a unique panel plugin is found."""
import argparse
import importlib.util
from pathlib import Path
import shutil

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("discover_panel",HERE/"discover-panel.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def stage(root):
    root=Path(root).resolve()
    if root==Path("/") or not root.is_dir():
        raise ValueError("Se requiere un directorio de preparación")
    result=module.discover(root)
    if not result["unique"]:
        raise ValueError("Panel ausente o ambiguo")
    plugin=result["matches"][0]["plugin_id"]
    targets=[(HERE/"fp360-menu.svg",root/"usr/share/pixmaps/fp360-menu.svg"),(HERE/"whiskermenu.rc",root/f"etc/skel/.config/xfce4/panel/whiskermenu-{plugin}.rc")]
    for source,target in targets:
        if not target.resolve().is_relative_to(root):
            raise ValueError("Ruta fuera del directorio de preparación")
    for source,target in targets:
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
        target.chmod(0o644)
    return plugin

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("root",type=Path)
    a=p.parse_args()
    print("Menú preparado para complemento",stage(a.root))
