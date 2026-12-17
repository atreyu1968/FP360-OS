#!/usr/bin/env python3
"""Read-only PackageKit resolution through its introspected client API."""
import argparse
import importlib.util
import json
from pathlib import Path
import gi
gi.require_version("PackageKitGlib","1.0")
from gi.repository import PackageKitGlib as Pk, GLib

def load(name):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+".py"))
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def resolve(package,version,architecture):
    catalog=load("software-catalog")
    if package not in {p for p,_,_ in catalog.CATALOG}:
        raise ValueError("Paquete fuera del catálogo")
    client=Pk.Client.new()
    results=client.resolve(0,[package],None,lambda *_: None,None)
    error=results.get_error_code()
    if error is not None:
        raise ValueError(error.get_details())
    identifiers=[item.get_id() for item in results.get_package_array()]
    result=load("store-package-id").select(package,version,architecture,identifiers)
    result["source"]="PackageKit Resolve"
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("package")
    p.add_argument("version")
    p.add_argument("architecture")
    a=p.parse_args()
    try: result=resolve(a.package,a.version,a.architecture)
    except (ValueError,GLib.Error) as exc: p.exit(2,str(exc)+"\n")
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["unique"] else 1)
