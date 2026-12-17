import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location("wallpaper",Path(__file__).resolve().parents[1]/"branding/xfce/wallpaper-plan.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class Plan(unittest.TestCase):
    def test_multiple_monitors(self):
        a="/backdrop/screen0/monitorHDMI-1/workspace0/last-image"
        b="/backdrop/screen0/monitorDP-1/workspace1/last-image"
        result=m.plan([a,b,a,"/backdrop/screen0/monitorHDMI-1/workspace0/image-style","/other/last-image"])
        self.assertEqual(result["properties"],sorted([a,b]))
        self.assertFalse(result["applied"])
