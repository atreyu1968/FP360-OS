#!/usr/bin/env python3
"""Experimental PackageKit capability probe; no privileged transaction."""
import json
import gi
gi.require_version("Gio","2.0")
from gi.repository import Gio,GLib
def probe():
    result={"schema":"fp360.packagekit.v1","available":False,"applied":False,"installation_enabled":False}
    try:
        proxy=Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SYSTEM,Gio.DBusProxyFlags.DO_NOT_AUTO_START,None,"org.freedesktop.PackageKit","/org/freedesktop/PackageKit","org.freedesktop.PackageKit",None)
        if not proxy.get_name_owner():
            result["reason"]="Servicio no activo"
            return result
        for key in ("BackendName","VersionMajor","VersionMinor","VersionMicro","Roles","Locked"):
            value=proxy.get_cached_property(key)
            if value is not None: result[key]=value.unpack()
        result["available"]=True
    except GLib.Error as exc:
        result["reason"]=str(exc)
    return result
if __name__=="__main__":
    print(json.dumps(probe(),ensure_ascii=False,indent=2))
