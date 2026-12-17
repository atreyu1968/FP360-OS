import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
import tempfile
import json
s=importlib.util.spec_from_file_location("boot",Path(__file__).resolve().parents[1]/"tests/boot-smoke.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class MemoryTest(unittest.TestCase):
    def test_matrix(self):
        for ram in (2048,3072,4096,8192):
            with tempfile.TemporaryDirectory() as d:
                p=Path(d)
                iso=p/"test.iso"
                iso.touch()
                with patch("sys.argv",["boot",str(iso),"--out",str(p/"out"),"--ram-mib",str(ram)]), patch.object(m,"run",return_value={"result":"pass"}) as run:
                    self.assertEqual(m.main(),0)
                    self.assertEqual(run.call_count,2)
                    self.assertTrue(all(c.args[-1]==ram for c in run.call_args_list))
    def test_invalid(self):
        with patch("sys.argv",["boot","test.iso","--ram-mib","512"]):
            with self.assertRaises(SystemExit) as e: m.main()
            self.assertEqual(e.exception.code,2)
