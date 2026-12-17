#!/usr/bin/env python3
"""D-Bus authorization adapter. Never executes package transactions."""
import re
ACTION="org.fp360.store.install"
def authorize(sender,check):
    # sender must originate from the server-side D-Bus method metadata.
    if not isinstance(sender,str) or not re.fullmatch(r":[0-9]+(?:\.[0-9]+)+",sender):
        return False
    try:
        return check(sender,ACTION) is True
    except Exception:
        return False
def check_polkit(sender,action):
    import dbus
    bus=dbus.SystemBus()
    authority=dbus.Interface(bus.get_object("org.freedesktop.PolicyKit1","/org/freedesktop/PolicyKit1/Authority"),"org.freedesktop.PolicyKit1.Authority")
    subject=dbus.Struct(("system-bus-name",dbus.Dictionary({"name":dbus.String(sender,variant_level=1)},signature="sv")),signature="sa{sv}")
    authorized,challenge,details=authority.CheckAuthorization(subject,action,dbus.Dictionary({},signature="ss"),dbus.UInt32(1),"",timeout=120)
    return bool(authorized)
def review_authorization(sender,check=check_polkit):
    return {"authorized":authorize(sender,check),"installation_enabled":False,"applied":False}
