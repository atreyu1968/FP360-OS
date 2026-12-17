import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("admission",Path(__file__).resolve().parents[1]/"tools/store-admission.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class AdmissionTest(unittest.TestCase):
    def setUp(self):
        self.rule=dict(origin="Debian",label="Debian",archive="stable",component="main",site="example.invalid")
        self.o=dict(schema="fp360.origin-report.v1",package="hello",version="1",architecture="amd64",applied=False,origins=[dict(self.rule,trusted=True)])
        self.r=dict(schema="fp360.package-id.v1",package="hello",unique=True,matches=["hello;1;amd64;main"],applied=False)
        self.p={"allowed_origins":[self.rule]}
    def test_allowed(self):
        d=m.assess(self.o,self.r,self.p)
        self.assertTrue(d["preflight_passed"])
        self.assertFalse(d["installation_enabled"])
    def test_empty_policy(self):
        self.assertFalse(m.assess(self.o,self.r,{})["preflight_passed"])
    def test_mixed_origin(self):
        self.o["origins"].append(dict(self.rule,site="other.invalid",trusted=True))
        self.assertFalse(m.assess(self.o,self.r,self.p)["preflight_passed"])
    def test_version(self):
        self.r["matches"]=["hello;2;amd64;main"]
        self.assertFalse(m.assess(self.o,self.r,self.p)["preflight_passed"])
