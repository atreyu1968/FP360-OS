#!/usr/bin/env python3
"""Offline catalog based on local dpkg and APT metadata; no installation."""
import json
import os
import subprocess
CATALOG=[
("libreoffice-writer","Procesador de textos","Ofimática"),
("libreoffice-calc","Hoja de cálculo","Ofimática"),
("libreoffice-impress","Presentaciones","Ofimática"),
("evince","Visor PDF","Ofimática"),
("google-chrome-stable","Google Chrome (preferente)","Internet"),
("firefox-esr","Firefox ESR (alternativo)","Internet"),
("gimp","Edición de imágenes","Multimedia"),
("inkscape","Diseño vectorial","Multimedia"),
("audacity","Edición de audio","Multimedia"),
("obs-studio","Grabación y emisión","Multimedia"),
("geany","Editor de código","Desarrollo"),
("qgis","QGIS","Agraria y cartografía"),
("freecad","FreeCAD","Diseño técnico"),
("librecad","LibreCAD","Diseño técnico"),
("kicad","KiCad","Electricidad y electrónica"),
("qelectrotech","QElectroTech","Electricidad y electrónica"),
("blender","Blender","Multimedia"),
("kdenlive","Kdenlive","Multimedia"),
("sqlitebrowser","DB Browser for SQLite","Desarrollo"),
("fp360-tools","Herramientas FP360","Sistema"),
]
def query(args):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=10,env={**os.environ,"LC_ALL":"C"},check=False)
        return p.returncode,p.stdout
    except (OSError,subprocess.TimeoutExpired):
        return None,""
def inspect(package,runner=query):
    rc,out=runner(["dpkg-query","-W","-f=${Status}\\n${Version}\\n",package])
    lines=out.splitlines()
    installed=lines[1] if rc==0 and len(lines)>1 and lines[0]=="install ok installed" else None
    rc,out=runner(["apt-cache","policy",package])
    candidate=None
    for line in out.splitlines():
        if line.strip().startswith("Candidate:"):
            value=line.split(":",1)[1].strip()
            candidate=value if value!="(none)" else None
    return {"installed_version":installed,"candidate_version":candidate,"status":"installed" if installed else "candidate" if candidate else "unknown" if rc is None or rc!=0 else "not-in-local-index"}
def details(package,runner=query):
    if package not in {p for p,_,_ in CATALOG}:
        raise ValueError("Paquete fuera del catálogo")
    rc,out=runner(["apt-cache","show","--no-all-versions",package])
    fields={}
    allowed={"Package","Version","Architecture","Installed-Size","Size","Homepage","Description","Description-en","Section"}
    if rc==0:
        for line in out.splitlines():
            if not line.strip(): break
            if ":" in line and not line.startswith((" ","\t")):
                key,value=line.split(":",1)
                if key in allowed: fields[key]=value.strip()
    return {"package":package,"metadata":fields,"source":"local-apt-cache","license":None,"hardware_requirements":None}
def collect(runner=query):
    return {"schema":"fp360.software-catalog.v1","source":"local-apt-cache","entries":[{"package":p,"name":n,"category":c,**inspect(p,runner),"details":details(p,runner)} for p,n,c in CATALOG],"applied":False}
if __name__=="__main__":
    print(json.dumps(collect(),ensure_ascii=False,indent=2))
