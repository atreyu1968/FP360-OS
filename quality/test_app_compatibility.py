import runpy
import unittest
from pathlib import Path
m=runpy.run_path(str(Path(__file__).resolve().parents[1]/"tools/app-compatibility.py"))
class Admission(unittest.TestCase):
    def test_gate(self):
        checks=dict.fromkeys(m["REQUIRED"],"passed")
        self.assertTrue(m["eligible"]({"checks":checks}))
        for key in checks:
            self.assertFalse(m["eligible"]({"checks":dict(checks,**{key:"pending"})}))
        self.assertFalse(m["eligible"]({"checks":{}}))
