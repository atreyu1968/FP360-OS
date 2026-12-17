import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("audit",Path(__file__).resolve().parents[1]/"tools/postinstall-audit.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class Audit(unittest.TestCase):
    def test_candidate(self):
        r=m.evaluate(1000,"quiet","es_ES.UTF-8","Atlantic/Canary","XFCE",{"thunar":True},"active")
        self.assertTrue(r["checks_passed"])
        self.assertFalse(r["internet_tested"])
    def test_live_root_missing(self):
        r=m.evaluate(0,"boot=live","C","UTC","",{"thunar":False},None)
        self.assertFalse(r["checks_passed"])
        self.assertFalse(any(r["checks"].values()))
