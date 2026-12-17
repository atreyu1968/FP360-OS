import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("chrome",Path(__file__).resolve().parents[1]/"tools/chrome-install-plan.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class Plan(unittest.TestCase):
    def test_candidate_not_authorized(self):
        r=m.evaluate("amd64","debian","trixie","123.0")
        self.assertTrue(all(r["checks"].values()))
        self.assertFalse(r["ready_to_install"])
    def test_unsupported(self):
        r=m.evaluate("arm64","debian","trixie","(none)")
        self.assertFalse(r["checks"]["amd64"])
        self.assertFalse(r["checks"]["candidate_available"])
