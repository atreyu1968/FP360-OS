import importlib.util
from pathlib import Path
import tempfile
import unittest
spec=importlib.util.spec_from_file_location("persistence",Path(__file__).resolve().parents[1]/"tools/persistence-check.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class Persistence(unittest.TestCase):
    def test_two_boots(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"marker"
            result=m.prepare(p,"boot-a")
            self.assertFalse(m.verify(p,"boot-a",result["sha256"])["verified"])
            self.assertTrue(m.verify(p,"boot-b",result["sha256"])["verified"])
            self.assertFalse(m.verify(p,"boot-b","0"*64)["verified"])
            with self.assertRaises(FileExistsError): m.prepare(p,"boot-b")
