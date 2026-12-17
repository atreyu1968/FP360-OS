import json
from pathlib import Path
REQUIRED = {"build","install","remove","graphical","functional","persistence","performance","distribution"}
def eligible(app):
    checks=app.get("checks",{})
    return isinstance(checks,dict) and set(checks)==REQUIRED and all(v=="passed" for v in checks.values())
def main():
    data=json.loads((Path(__file__).resolve().parents[1]/"catalog/compatibility.json").read_text())
    if data["schema"]!="fp360.app-compatibility.v1":
        raise ValueError("schema")
    for app in data["apps"]:
        print(json.dumps({"id":app["id"],"version":app["version"],"eligible":eligible(app),"published":False},ensure_ascii=False))
if __name__=="__main__":
    main()
