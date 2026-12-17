import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
s=importlib.util.spec_from_file_location("plan",Path(__file__).resolve().parents[1]/"tools/store-install-plan.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class TestPlan(unittest.TestCase):
    def test_allowed(self):
        def runner(args,**kw):
            self.assertEqual(args,["/usr/bin/apt-get","-s","--no-remove","install","gimp"])
            return SimpleNamespace(returncode=0,stdout="Inst gimp (1 Debian)\nConf gimp (1 Debian)\n",stderr="")
        result=m.plan("gimp",runner)
        self.assertTrue(result["simulation_ok"])
        self.assertFalse(result["applied"])
        self.assertEqual(len(result["changes"]),2)
    def test_reject(self):
        with self.assertRaises(ValueError): m.plan("--allow-unauthenticated",None)
    def test_removal(self):
        self.assertFalse(m.plan("gimp",lambda *a,**k:SimpleNamespace(returncode=0,stdout="Remv other [1]\n",stderr=""))["simulation_ok"])
    def test_failure(self):
        self.assertFalse(m.plan("gimp",lambda *a,**k:SimpleNamespace(returncode=100,stdout="",stderr="failed"))["simulation_ok"])
if __name__=="__main__": unittest.main()
