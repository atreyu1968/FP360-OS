import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("check",Path(__file__).resolve().parents[1]/"tools/installed-check.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
class InstalledTest(unittest.TestCase):
    def test_candidate(self):
        d=m.evaluate("root=UUID=test ro","ext4","uefi",{"fp360-tools":True})
        self.assertTrue(d["checks_passed"])
        self.assertFalse(d["persistence_verified"])
    def test_live(self):
        self.assertFalse(m.evaluate("boot=live","overlay","bios",{"fp360-tools":True})["checks_passed"])
    def test_missing(self):
        self.assertFalse(m.evaluate("ro","ext4","bios",{"fp360-tools":False})["checks_passed"])
