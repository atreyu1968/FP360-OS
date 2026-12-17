import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("accept",Path(__file__).resolve().parents[1]/"tools/performance-acceptance.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def report(ram=650,cpu=3):
    return dict(schema="fp360.idle-series.v1",duration_seconds=60,settled_seconds=120,mean_ram_mib=ram,mean_cpu_percent=cpu)
class AcceptanceTest(unittest.TestCase):
    def test_boundary(self):
        self.assertTrue(m.evaluate([report(),report(),report(900,9)])["idle_targets_met"])
        self.assertFalse(m.evaluate([report(651)]*3)["idle_targets_met"])
    def test_invalid(self):
        for rows in ([report()], [report(cpu=float("nan"))]*3,[dict(report(),duration_seconds=5)]*3):
            with self.assertRaises(ValueError): m.evaluate(rows)
