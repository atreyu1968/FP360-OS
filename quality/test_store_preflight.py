import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("preflight",Path(__file__).resolve().parents[1]/"tools/store-preflight.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class PreflightTest(unittest.TestCase):
    def execute(self,admit=True,changed=False):
        calls=[]
        def origin(p):
            calls.append(p)
            return {"version":"2" if changed and len(calls)>1 else "1","architecture":"amd64"}
        return m.run("hello",{},origin,lambda *a:{},lambda *a:{"preflight_passed":admit},
                     lambda p:{"viable":True,"applied":False,"package":p})
    def test_pass(self):
        r=self.execute()
        self.assertTrue(r["preflight_passed"])
        self.assertFalse(r["installation_enabled"])
    def test_denied(self):
        r=self.execute(False)
        self.assertFalse(r["preflight_passed"])
        self.assertNotIn("preview",r["checks"])
    def test_changed(self):
        self.assertFalse(self.execute(changed=True)["preflight_passed"])
    def test_error(self):
        def fail(p): raise RuntimeError("offline")
        r=m.run("hello",{},fail,None,None,None)
        self.assertFalse(r["preflight_passed"])
        self.assertEqual(r["error"],"offline")
