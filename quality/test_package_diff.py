import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("diff",Path(__file__).resolve().parents[1]/"tools/package-diff.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def inv(items):
    return {"schema":"fp360.package-inventory.v1","count":len(items),"packages":[dict(name=n,architecture="amd64",version=v) for n,v in items]}
class DiffTest(unittest.TestCase):
    def test_changes(self):
        a=inv([("aa","1:1"),("bb","2"),("cc","1"),("ee","1.0~rc1")])
        b=inv([("aa","2:0"),("bb","1"),("dd","1"),("ee","1.0")])
        d=m.compare(a,b)
        self.assertEqual({x["name"]:x["change"] for x in d["changes"]},{"aa":"upgraded","bb":"downgraded","cc":"removed","dd":"added","ee":"upgraded"})
        self.assertFalse(d["applied"])
    def test_duplicate(self):
        with self.assertRaises(ValueError): m.compare(inv([("aa","1"),("aa","2")]),inv([]))
