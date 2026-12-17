import importlib.util
from pathlib import Path
import subprocess
import unittest
s=importlib.util.spec_from_file_location("browser",Path(__file__).resolve().parents[1]/"tools/browser-default.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class Default(unittest.TestCase):
    def test_explicit_apply(self):
        state=["firefox-esr.desktop"]
        def run(args,**kwargs):
            if args[1]=="set": state[0]=args[-1]
            return subprocess.CompletedProcess(args,0,state[0],"")
        self.assertFalse(m.configure("chrome",False,lambda x:x,run)["verified"])
        self.assertTrue(m.configure("chrome",True,lambda x:x,run)["verified"])
        self.assertTrue(m.configure("firefox",True,lambda x:x,run)["verified"])
    def test_missing(self):
        with self.assertRaises(ValueError): m.configure("chrome",True,lambda x:None)
