import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("policy",Path(__file__).resolve().parents[1]/"tools/chrome-policy-plan.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class Policy(unittest.TestCase):
    def test_profiles(self):
        for profile in ("lite","education"):
            self.assertEqual(m.policy(profile),{"BackgroundModeEnabled":False})
        self.assertEqual(m.policy("studio"),{})
        with self.assertRaises(ValueError): m.policy("unknown")
