import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("catalog",Path(__file__).resolve().parents[1]/"tools/software-catalog.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class ChromeCatalog(unittest.TestCase):
    def test_entries(self):
        entries=m.collect(lambda args:(0,""))["entries"]
        chrome=next(e for e in entries if e["package"]=="google-chrome-stable")
        self.assertEqual(chrome["category"],"Internet")
        self.assertEqual(chrome["status"],"not-in-local-index")
        self.assertTrue(any(e["package"]=="firefox-esr" for e in entries))
