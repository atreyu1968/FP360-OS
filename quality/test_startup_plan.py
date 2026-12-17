import importlib.util
from pathlib import Path
import tempfile
import unittest
s=importlib.util.spec_from_file_location("startup",Path(__file__).resolve().parents[1]/"tools/startup-plan.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class StartupTests(unittest.TestCase):
    def test_precedence(self):
        with tempfile.TemporaryDirectory() as d:
            u=Path(d)/"user"; s=Path(d)/"system"
            u.mkdir(); s.mkdir()
            (s/"a.desktop").write_text("[Desktop Entry]\nExec=never-run\n")
            (u/"a.desktop").write_text("[Desktop Entry]\nHidden=true\n")
            (s/"b.desktop").write_text("[Desktop Entry]\nOnlyShowIn=XFCE;\n")
            (s/"c.desktop").write_text("invalid")
            r=m.inventory([u,s])
            self.assertEqual(len(r["entries"]),3)
            self.assertEqual(r["entries"][0]["status"],"hidden")
            self.assertEqual(r["entries"][1]["only_show_in"],"XFCE;")
            self.assertEqual(r["entries"][2]["status"],"invalid-review")
            self.assertFalse(r["applied"])
    def test_missing(self):
        self.assertEqual(m.inventory([Path("/nonexistent-fp360")])["entries"],[])
