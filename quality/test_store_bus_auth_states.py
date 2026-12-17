import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("auth",Path(__file__).resolve().parents[1]/"tools/store-bus-auth.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class States(unittest.TestCase):
    def test_states(self):
        for value,state in [(True,"authorized"),(False,"denied"),(1,"invalid-response"),(None,"invalid-response")]:
            self.assertEqual(m.authorization_state(":1.2",lambda *a:value),state)
        self.assertEqual(m.authorization_state("root",lambda *a:True),"invalid-sender")
        def broken(*a): raise OSError("offline")
        self.assertEqual(m.authorization_state(":1.2",broken),"unavailable")
        self.assertFalse(m.authorize(":1.2",broken))
