import importlib.util
from pathlib import Path
import tempfile
import unittest
spec=importlib.util.spec_from_file_location("first",Path(__file__).resolve().parents[1]/"branding/xfce/first-wallpaper.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class First(unittest.TestCase):
    def test_once(self):
        with tempfile.TemporaryDirectory() as d:
            marker=Path(d)/"state/marker"
            calls=[]
            def query(args):
                calls.append(args)
                return "/backdrop/screen0/monitorHDMI-1/workspace0/last-image\n"
            self.assertEqual(m.apply_once(marker,query,True),"completed")
            self.assertEqual(len(calls),2)
            self.assertEqual(m.apply_once(marker,query,True),"already-configured")
            self.assertEqual(len(calls),2)
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            marker=Path(d)/"marker"
            self.assertEqual(m.apply_once(marker,lambda a:"",False),"missing-wallpaper")
            self.assertFalse(marker.exists())
