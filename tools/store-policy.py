#!/usr/bin/env python3
"""Read administrator policy without following symlinks."""
import os
import stat
import json

FIELDS=("origin","label","archive","component","site")

def validate(data):
    if not isinstance(data,dict) or data.get("schema")!="fp360.store-policy.v1":
        raise ValueError("Invalid policy schema")
    rules=data.get("allowed_origins")
    if not isinstance(rules,list) or len(rules)>100:
        raise ValueError("Invalid origin list")
    for rule in rules:
        if not isinstance(rule,dict) or set(rule)!=set(FIELDS) or not all(isinstance(rule[k],str) and 0<len(rule[k])<=512 for k in FIELDS):
            raise ValueError("Invalid origin rule")
    return data

def secure(st,directory=False):
    if st.st_uid!=0 or st.st_mode & 0o022 or not (stat.S_ISDIR(st.st_mode) if directory else stat.S_ISREG(st.st_mode)):
        raise ValueError("Unsafe policy ownership, permissions or type")

def read_policy():
    flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
    fd=os.open("/etc",flags)
    try:
        secure(os.fstat(fd),True)
        child=os.open("fp360",flags,dir_fd=fd)
        try:
            secure(os.fstat(child),True)
            f=os.open("store-policy.json",os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=child)
            with os.fdopen(f,"rb") as stream:
                secure(os.fstat(stream.fileno()))
                raw=stream.read(65537)
                if len(raw)>65536: raise ValueError("Policy too large")
                return validate(json.loads(raw))
        finally: os.close(child)
    finally: os.close(fd)
