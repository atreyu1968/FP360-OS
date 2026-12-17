import importlib.util
import pathlib
import unittest
from unittest.mock import patch
spec = importlib.util.spec_from_file_location("authorization", pathlib.Path(__file__).resolve().parents[1] / "tools/store-authorization.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class AuthorizationTest(unittest.TestCase):
    def test_states(self):
        for code, output, expected in [(0,"","authorized"),(1,"","denied"),(2,"Authorization requires authentication","authentication-required"),(2,"bus error","unavailable"),(127,"","unavailable")]:
            self.assertEqual(module.classify(code, output), expected)
    def test_root(self):
        with patch.object(module.os, "getuid", return_value=0):
            result = module.check()
        self.assertEqual(result["state"], "unavailable")
        self.assertFalse(result["installation_enabled"])
        self.assertFalse(result["applied"])
