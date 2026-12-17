import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("catalog",Path(__file__).resolve().parents[1]/"tools/software-catalog.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class CatalogTests(unittest.TestCase):
    def test_installed(self):
        def fake(args):
            return (0,"install ok installed\n1.0\n") if args[0]=="dpkg-query" else (0,"  Candidate: 2.0\n")
        r=m.inspect("demo",fake)
        self.assertEqual(r["installed_version"],"1.0")
        self.assertEqual(r["candidate_version"],"2.0")
    def test_candidate(self):
        self.assertEqual(m.inspect("demo",lambda a:(1,"") if a[0]=="dpkg-query" else (0," Candidate: 1.0"))["status"],"candidate")
    def test_missing(self):
        self.assertEqual(m.inspect("demo",lambda a:(0," Candidate: (none)"))["status"],"not-in-local-index")
        self.assertEqual(m.inspect("demo",lambda a:(None,""))["status"],"unknown")
    def test_catalog(self):
        r=m.collect(lambda a:(0,""))
        self.assertFalse(r["applied"])
        self.assertEqual(len(r["entries"]),len(m.CATALOG))
