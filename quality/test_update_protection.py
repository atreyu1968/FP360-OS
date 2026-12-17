import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("protect",Path(__file__).resolve().parents[1]/"tools/update-protection.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def plan(actions):
    return dict(schema="fp360.update-plan.v1",applied=False,installation_enabled=False,simulation_ok=True,actions=actions,removals=[])
class ProtectionTest(unittest.TestCase):
    def test_allowed(self):
        self.assertTrue(m.assess(plan([dict(action="Inst",package="fp360-tools")]))["policy_passed"])
    def test_removal(self):
        for name,protected in [("lightdm:amd64",True),("craft-demo",True),("other",False)]:
            d=m.assess(plan([dict(action="Remv",package=name)]),["craft-demo"])
            self.assertFalse(d["policy_passed"])
            self.assertEqual(d["blocked"][0]["protected"],protected)
            self.assertFalse(d["installation_enabled"])
    def test_invalid(self):
        with self.assertRaises(ValueError): m.assess({})
