import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("bench",Path(__file__).resolve().parents[1]/"tools/idle-benchmark.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class BenchmarkTest(unittest.TestCase):
    def test_pipeline(self):
        calls=[]
        def collect(*args):
            calls.append(args)
            return {"elapsed_seconds":60,"summary":{"ram_used_mib":{"mean":600},"cpu_busy_percent":{"mean":2}}}
        ticks=iter([0,120])
        result=m.benchmark(collect,m.load("performance-acceptance").evaluate,lambda n:self.assertEqual(n,120),lambda:next(ticks))
        self.assertEqual(calls,[(60,1,"baseline")]*3)
        self.assertTrue(result["acceptance"]["idle_targets_met"])
        self.assertFalse(result["applied"])
