#!/usr/bin/env python3
"""Generate proposed Chrome policies without modifying the operating system."""
import argparse
import json
def policy(profile):
    if profile not in ("lite","education","studio"):
        raise ValueError("Perfil desconocido")
    return {"BackgroundModeEnabled":False} if profile in ("lite","education") else {}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("profile",choices=["lite","education","studio"])
    a=p.parse_args()
    print(json.dumps({"schema":"fp360.chrome-policy-plan.v1","profile":a.profile,"target":"/etc/opt/chrome/policies/managed/60-fp360.json","policies":policy(a.profile),"applied":False},indent=2))
if __name__=="__main__": main()
