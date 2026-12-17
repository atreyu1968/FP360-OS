import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("preview",Path(__file__).resolve().parents[1]/"tools/store-transaction-preview.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def fixture(action="Inst"):
    return {"schema":"fp360.install-plan.v1","package":"gimp","applied":False,"simulation_ok":True,"changes":[{"action":action,"package":"gimp","detail":"version"}]}

class PreviewTest(unittest.TestCase):
    def test_valid(self):
        a=m.preview("gimp",lambda _:fixture())
        self.assertTrue(a["viable"])
        self.assertFalse(a["installation_enabled"])
        self.assertEqual(a["plan_digest"],m.preview("gimp",lambda _:fixture())["plan_digest"])
    def test_removal(self):
        self.assertFalse(m.preview("gimp",lambda _:fixture("Remv"))["viable"])
    def test_mismatch(self):
        with self.assertRaises(ValueError): m.preview("other",lambda _:fixture())
    def test_digest_changes(self):
        self.assertNotEqual(m.preview("gimp",lambda _:fixture())["plan_digest"],m.preview("gimp",lambda _:fixture("Conf"))["plan_digest"])
