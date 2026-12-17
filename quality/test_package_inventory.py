import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("inv",Path(__file__).resolve().parents[1]/"tools/package-inventory.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class InventoryTest(unittest.TestCase):
    def test_inventory(self):
        raw=b"Package: test\nStatus: install ok installed\nVersion: 1:2-3\nArchitecture: amd64\nDescription: demo\n continuation\n\nPackage: old\nStatus: deinstall ok config-files\n"
        result=m.inventory(raw)
        self.assertEqual(result["count"],1)
        self.assertEqual(result["packages"][0]["version"],"1:2-3")
        with self.assertRaises(ValueError): m.inventory(raw+b"\n"+raw)
    def test_empty(self):
        with self.assertRaises(ValueError): m.inventory(b"")
