import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("ids",Path(__file__).resolve().parents[1]/"tools/store-package-id.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class TestIds(unittest.TestCase):
    def test_exact(self):
        r=m.select("hello","1","amd64",["hello;1;amd64;main","hello;2;amd64;main","hello;1;amd64;installed"])
        self.assertEqual(r["matches"],["hello;1;amd64;main"])
        self.assertTrue(r["unique"])
        self.assertFalse(r["origin_verified"])
    def test_ambiguous(self):
        self.assertFalse(m.select("hello","1","amd64",["hello;1;amd64;a","hello;1;amd64;b"])["unique"])
    def test_invalid(self):
        with self.assertRaises(ValueError): m.select("hello","1","amd64",["bad"])
    def test_missing(self):
        self.assertFalse(m.select("hello","1","amd64",["hello;1;arm64;main"])["unique"])
