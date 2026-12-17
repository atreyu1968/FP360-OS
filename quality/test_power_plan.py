import importlib.util
from pathlib import Path
import tempfile
import unittest
s=importlib.util.spec_from_file_location("power",Path(__file__).resolve().parents[1]/"tools/power-plan.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class PowerTests(unittest.TestCase):
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            r=m.collect(Path(d))
            self.assertEqual(r["policies"],[])
            self.assertFalse(r["applied"])
    def test_policy(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/"devices/system/cpu/cpufreq/policy0"
            p.mkdir(parents=True)
            (p/"scaling_available_governors").write_text("powersave performance")
            (p/"scaling_governor").write_text("powersave")
            b=root/"class/power_supply/BAT0"
            b.mkdir(parents=True)
            (b/"type").write_text("Battery")
            (b/"capacity").write_text("80")
            r=m.collect(root)
            self.assertEqual(r["policies"][0]["available_governors"],["powersave","performance"])
            self.assertEqual(r["supplies"][0]["capacity_percent"],"80")
    def test_live(self):
        self.assertEqual(m.collect()["schema"],"fp360.power-plan.v1")
