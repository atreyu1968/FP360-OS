import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("auth",Path(__file__).resolve().parents[1]/"tools/store-bus-auth.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class Authorization(unittest.TestCase):
    def test_sender(self):
        calls=[]
        def check(sender,action):
            calls.append((sender,action))
            return True
        self.assertFalse(m.authorize("root",check))
        self.assertFalse(m.authorize("org.fp360.Store",check))
        self.assertEqual(calls,[])
        result=m.review_authorization(":1.42",check)
        self.assertTrue(result["authorized"])
        self.assertFalse(result["installation_enabled"])
        self.assertEqual(calls,[(":1.42",m.ACTION)])
    def test_denial(self):
        self.assertFalse(m.authorize(":1.42",lambda *a:False))
        self.assertFalse(m.authorize(":1.42",lambda *a:1))
        def broken(*a): raise RuntimeError("unavailable")
        self.assertFalse(m.authorize(":1.42",broken))
