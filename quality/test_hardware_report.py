import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("hardware", Path(__file__).resolve().parents[1]/"tools/hardware-report.py")
hw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hw)

class ReportTests(unittest.TestCase):
    def test_profiles(self):
        for ram, cpu, expected in [(1024,2,"below-experimental-minimum"),(1900,2,"lite"),(3800,2,"lite"),(7700,4,"education"),(15500,4,"studio"),(15500,2,"lite"),(None,4,"unknown")]:
            with self.subTest(ram=ram,cpu=cpu):
                self.assertEqual(hw.recommend(ram,cpu,"x86_64"),expected)
        self.assertEqual(hw.recommend(8192,4,"aarch64"),"unsupported")
    def test_meminfo(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"meminfo").write_text("MemTotal: 4194304 kB\nMemAvailable: 3145728 kB\nSwapTotal: 0 kB\nBroken: xxx kB\n")
            self.assertEqual(hw.meminfo(root),{"MemTotal":4096,"MemAvailable":3072,"SwapTotal":0})
    def test_cpu(self):
        self.assertEqual(hw.cpu_usage((100,80),(200,150)),30.0)
        self.assertIsNone(hw.cpu_usage((100,80),(100,80)))
        self.assertIsNone(hw.cpu_usage(None,(200,150)))
        self.assertIsNone(hw.cpu_usage((100,80),(200,200)))
    def test_live_report(self):
        result=hw.collect(sample=0.1)
        self.assertEqual(result["schema"],"fp360.hardware.v1")
        self.assertIn(result["recommended_profile"],("lite","education","studio","unknown","unsupported","below-experimental-minimum"))
        self.assertGreater(result["logical_cpus_available"],0)
        self.assertNotIn("hostname",result)
        self.assertNotIn("serial",result)

if __name__ == "__main__":
    unittest.main()
