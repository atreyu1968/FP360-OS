import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("monitor",Path(__file__).resolve().parents[1]/"tools/performance-monitor.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class MonitorTests(unittest.TestCase):
    def test_interval(self):
        a={"total":100,"idle":50}
        b={"total":200,"idle":125,"ram_used_mib":500,"swap_used_mib":0}
        self.assertEqual(m.interval(a,b)["cpu_busy_percent"],25)
        with self.assertRaises(ValueError):
            m.interval(b,b)
    def test_summary(self):
        self.assertEqual(m.summarize([{"x":2},{"x":4}]),{"x":{"mean":3,"max":4}})
    def test_live(self):
        r=m.collect(2,.2,"baseline")
        self.assertEqual(r["schema"],"fp360.performance.v1")
        self.assertEqual(len(r["samples"]),2)
        self.assertTrue(all(0<=s["cpu_busy_percent"]<=100 for s in r["samples"]))
