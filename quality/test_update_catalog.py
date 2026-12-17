import importlib.util
from pathlib import Path
from types import SimpleNamespace as N
import unittest
s=importlib.util.spec_from_file_location("updates",Path(__file__).resolve().parents[1]/"tools/update-catalog.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class UpdateTest(unittest.TestCase):
    def test_catalog(self):
        origin=N(origin="Debian",label="Debian-Security",archive="stable-security",component="main",site="example.invalid",trusted=True)
        pkg=N(name="demo",is_installed=True,is_upgradable=True,installed=N(version="1"),candidate=N(version="2",architecture="amd64",size=123,origins=[origin]))
        d=m.collect([pkg,N(is_installed=False)])
        self.assertEqual(d["count"],1)
        self.assertTrue(d["updates"][0]["security_origin_hint"])
        self.assertFalse(d["applied"])
        origin.trusted=False
        self.assertFalse(m.collect([pkg])["updates"][0]["security_origin_hint"])
