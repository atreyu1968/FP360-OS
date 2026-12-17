#!/usr/bin/env python3
"""Pure, fail-closed preflight; never authorizes or installs."""
import json
import argparse

FIELDS=("origin","label","archive","component","site")

def assess(origin, resolved, policy):
    reasons=[]
    if origin.get("schema")!="fp360.origin-report.v1" or resolved.get("schema")!="fp360.package-id.v1":
        reasons.append("invalid-schema")
    if origin.get("applied") is not False or resolved.get("applied") is not False:
        reasons.append("invalid-state")
    if origin.get("package")!=resolved.get("package"):
        reasons.append("package-mismatch")
    matches=resolved.get("matches",[])
    if resolved.get("unique") is not True or len(matches)!=1:
        reasons.append("ambiguous-candidate")
    else:
        fields=matches[0].split(";")
        if len(fields)!=4 or fields[:3]!=[origin.get("package"),origin.get("version"),origin.get("architecture")]:
            reasons.append("candidate-mismatch")
    allowed=policy.get("allowed_origins",[])
    remote=[o for o in origin.get("origins",[]) if o.get("site")]
    if not remote:
        reasons.append("no-remote-origin")
    for item in remote:
        if item.get("trusted") is not True or not any(all(isinstance(rule.get(k),str) and rule[k] and rule[k]==item.get(k) for k in FIELDS) for rule in allowed):
            reasons.append("origin-not-allowed")
    return {"schema":"fp360.admission.v1","preflight_passed":not reasons,"reasons":sorted(set(reasons)),
            "applied":False,"installation_enabled":False,"authorization_required":True,
            "packagekit_origin_binding_verified":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("origin","resolved","policy"): p.add_argument(name)
    a=p.parse_args()
    with open(a.origin) as f: origin=json.load(f)
    with open(a.resolved) as f: resolved=json.load(f)
    with open(a.policy) as f: policy=json.load(f)
    result=assess(origin,resolved,policy)
    print(json.dumps(result,indent=2))
    raise SystemExit(0 if result["preflight_passed"] else 1)
