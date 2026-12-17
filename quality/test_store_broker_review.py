import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("broker",Path(__file__).resolve().parents[1]/"tools/store-broker-review.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class Review(unittest.TestCase):
    def test_revalidation(self):
        req={"schema":"fp360.install-request.v1","package":"hello","plan_digest":"a"*64}
        def report(package,digest="a"*64):
            return {"schema":"fp360.preflight.v1","package":package,"preflight_passed":True,"applied":False,"installation_enabled":False,"checks":{"preview":{"package":package,"viable":True,"plan_digest":digest}}}
        good=m.review(req,report)
        self.assertTrue(good["review_passed"])
        self.assertFalse(good["installation_enabled"])
        self.assertFalse(m.review(req,lambda p:report(p,"b"*64))["review_passed"])
        self.assertFalse(m.review(req,lambda p:report("other"))["review_passed"])
        self.assertFalse(m.review({**req,"uid":0},report)["review_passed"])
        self.assertFalse(m.review(req,lambda p:{})["review_passed"])
