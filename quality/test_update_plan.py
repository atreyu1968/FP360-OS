import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
s=importlib.util.spec_from_file_location("plan",Path(__file__).resolve().parents[1]/"tools/update-plan.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class PlanTest(unittest.TestCase):
    def test_safe(self):
        def run(args,**kw):
            self.assertEqual(args,["/usr/bin/apt-get","-s","--no-remove","upgrade"])
            return SimpleNamespace(returncode=0,stdout="Inst demo [1] (2 Debian)\nConf demo (2 Debian)\n",stderr="")
        d=m.plan(run)
        self.assertTrue(d["simulation_ok"])
        self.assertEqual(len(d["actions"]),2)
        self.assertFalse(d["applied"])
    def test_reject(self):
        for rc,out in [(0,"Remv demo [1]"),(100,""),(0,"Purg demo [1]")]:
            d=m.plan(lambda *a,**k:SimpleNamespace(returncode=rc,stdout=out,stderr=""))
            self.assertFalse(d["simulation_ok"])
            self.assertFalse(d["installation_enabled"])
