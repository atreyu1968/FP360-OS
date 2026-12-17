import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("preflight",Path(__file__).resolve().parents[1]/"tools/update-preflight.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class PreflightTest(unittest.TestCase):
    def test_allowed(self):
        d=m.run(lambda:dict(simulation_ok=True,applied=False),lambda p:dict(policy_passed=True,applied=False))
        self.assertTrue(d["preflight_passed"])
        self.assertFalse(d["installation_enabled"])
        self.assertFalse(d["origin_verified"])
    def test_denied(self):
        d=m.run(lambda:dict(simulation_ok=True,applied=False),lambda p:dict(policy_passed=False,applied=False))
        self.assertFalse(d["preflight_passed"])
    def test_error(self):
        def fail(): raise RuntimeError("test")
        self.assertFalse(m.run(fail,lambda p:None)["preflight_passed"])
