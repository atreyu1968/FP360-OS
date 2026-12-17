import importlib.util
from pathlib import Path
import unittest
s=importlib.util.spec_from_file_location("browser",Path(__file__).resolve().parents[1]/"tools/browser-status.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class Browser(unittest.TestCase):
    def test_preferred(self):
        self.assertTrue(m.evaluate(True,True,"google-chrome.desktop")["preferred_configured"])
        self.assertFalse(m.evaluate(False,True,"google-chrome.desktop")["preferred_configured"])
        self.assertFalse(m.evaluate(True,True,"firefox-esr.desktop")["preferred_configured"])
