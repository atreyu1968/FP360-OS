import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("memory_plan",Path(__file__).resolve().parents[1]/"tools/memory-plan.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class MemoryTests(unittest.TestCase):
    def test_profiles(self):
        for profile,size in [("lite",2048),("education",1433),("studio",1024)]:
            r=m.plan(4096,profile)
            self.assertEqual(r["suggested_logical_zram_mib"],size)
            self.assertFalse(r["applied"])
    def test_cap(self):
        self.assertEqual(m.plan(32768,"lite")["suggested_logical_zram_mib"],4096)
    def test_invalid(self):
        with self.assertRaises(ValueError): m.plan(0,"lite")
    def test_live(self):
        ram,devices,swaps=m.inspect()
        self.assertGreater(ram,0)
        self.assertIsInstance(devices,list)
