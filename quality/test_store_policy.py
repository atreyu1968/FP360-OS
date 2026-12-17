import importlib.util
from pathlib import Path
from types import SimpleNamespace
import stat
import unittest
s=importlib.util.spec_from_file_location("policy",Path(__file__).resolve().parents[1]/"tools/store-policy.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class PolicyTest(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(m.validate({"schema":"fp360.store-policy.v1","allowed_origins":[]})["allowed_origins"],[])
    def test_invalid(self):
        for d in ({},{"schema":"fp360.store-policy.v1","allowed_origins":[{}]}):
            with self.assertRaises(ValueError): m.validate(d)
    def test_permissions(self):
        m.secure(SimpleNamespace(st_uid=0,st_mode=stat.S_IFREG|0o644))
        for uid,mode in [(1000,0o644),(0,0o666),(0,0o664)]:
            with self.assertRaises(ValueError): m.secure(SimpleNamespace(st_uid=uid,st_mode=stat.S_IFREG|mode))
