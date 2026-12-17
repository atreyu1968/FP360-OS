import unittest
from unittest.mock import patch
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from welcome import Welcome
class WelcomeLink(unittest.TestCase):
    def test_center(self):
        w=Welcome()
        try:
            self.assertTrue(w.center_button.get_sensitive())
            with patch("welcome.subprocess.Popen") as launch:
                w.center_button.clicked()
                args=launch.call_args.args[0]
                self.assertEqual(args[0],sys.executable)
                self.assertEqual(Path(args[1]).name,"system-center.py")
                self.assertTrue(Path(args[1]).is_file())
        finally:
            w.destroy()
