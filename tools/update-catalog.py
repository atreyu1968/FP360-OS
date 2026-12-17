#!/usr/bin/env python3
"""Read available upgrades from the existing local APT cache."""
import json
def collect(cache=None):
    if cache is None:
        import apt
        cache=apt.Cache()
    entries=[]
    for pkg in cache:
        if not pkg.is_installed or not pkg.is_upgradable or pkg.candidate is None: continue
        candidate=pkg.candidate
        origins=[{k:getattr(o,k,None) for k in ("origin","label","archive","component","site","trusted")} for o in candidate.origins]
        entries.append({"name":pkg.name,"installed":pkg.installed.version,"candidate":candidate.version,"architecture":candidate.architecture,"download_bytes":candidate.size,"origins":origins,"security_origin_hint":any(o["trusted"] is True and o["origin"]=="Debian" and (o["label"]=="Debian-Security" or str(o["archive"]).endswith("-security")) for o in origins)})
    return {"schema":"fp360.update-catalog.v1","source":"local-apt-cache","cache_refreshed":False,"applied":False,"count":len(entries),"updates":sorted(entries,key=lambda x:(x["name"],x["architecture"]))}
if __name__=="__main__":
    print(json.dumps(collect(),indent=2))
