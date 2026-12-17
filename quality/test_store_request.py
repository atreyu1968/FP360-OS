import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("request",Path(__file__).resolve().parents[1]/"tools/store-request.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class Request(unittest.TestCase):
    def test_strict(self):
        d={"schema":"fp360.install-request.v1","package":"google-chrome-stable","plan_digest":"a"*64}
        self.assertEqual(m.validate(d),d)
        for changes in ({"package":"--help"},{"plan_digest":"bad"},{"uid":0},{"package":"a;id"}):
            with self.assertRaises(ValueError): m.validate({**d,**changes})
    def test_report(self):
        d={"schema":"fp360.preflight.v1","package":"hello","preflight_passed":True,"applied":False,"installation_enabled":False,"checks":{"preview":{"package":"hello","viable":True,"plan_digest":"b"*64}}}
        self.assertEqual(m.from_preflight(d)["package"],"hello")
        with self.assertRaises(ValueError): m.from_preflight({**d,"preflight_passed":False})
