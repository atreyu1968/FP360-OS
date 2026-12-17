#!/usr/bin/env python3
"""Laboratory D-Bus service: authorization only, no package execution."""
import importlib.util
from pathlib import Path
import dbus
import logging
import json
import dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib
spec=importlib.util.spec_from_file_location("auth",Path(__file__).with_name("store-bus-auth.py"))
auth=importlib.util.module_from_spec(spec)
spec.loader.exec_module(auth)
NAME="org.fp360.Store"
class Service(dbus.service.Object):
    @dbus.service.method(NAME,in_signature="",out_signature="b",sender_keyword="sender")
    def CheckInstallAuthorization(self,sender=None):
        result=auth.review_authorization(str(sender))
        logging.getLogger("fp360.store").info(json.dumps({
            "event":"install-authorization-check",
            "state":result["state"],
            "installation_enabled":False
        },separators=(",",":")))
        return result["authorized"]
    @dbus.service.method(NAME,in_signature="",out_signature="b")
    def InstallationEnabled(self):
        return False
def main():
    logging.basicConfig(level=logging.INFO,format='%(name)s %(message)s')
    DBusGMainLoop(set_as_default=True)
    bus=dbus.SystemBus()
    name=dbus.service.BusName(NAME,bus=bus,do_not_queue=True)
    service=Service(name,"/org/fp360/Store")
    GLib.MainLoop().run()
if __name__=="__main__": main()
