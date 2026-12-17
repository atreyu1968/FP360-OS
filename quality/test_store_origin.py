import importlib.util
from pathlib import Path
from types import SimpleNamespace as N
import unittest
s=importlib.util.spec_from_file_location("origin",Path(__file__).resolve().parents[1]/"tools/store-origin.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class OriginTest(unittest.TestCase):
    def test_mixed(self):
        cache={"hello":N(candidate=N(version="1",architecture="amd64",origins=[N(site="a",trusted=True),N(site="b",trusted=False)]))}
        r=m.inspect("hello",cache)
        self.assertTrue(r["has_trusted_remote_origin"])
        self.assertFalse(r["all_remote_origins_trusted"])
        self.assertFalse(r["installation_enabled"])
    def test_missing(self):
        with self.assertRaises(ValueError): m.inspect("hello",{})
    def test_no_candidate(self):
        self.assertFalse(m.inspect("hello",{"hello":N(candidate=None)})["has_trusted_remote_origin"])
