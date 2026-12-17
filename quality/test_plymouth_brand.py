import configparser
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]/"branding/plymouth"
class ThemeTest(unittest.TestCase):
    def test_descriptor(self):
        c=configparser.ConfigParser()
        c.read(ROOT/"fp360.plymouth")
        self.assertEqual(c["Plymouth Theme"]["Name"],"FP360 OS")
        self.assertEqual(c["Plymouth Theme"]["ModuleName"],"script")
        self.assertTrue((ROOT/Path(c["script"]["ScriptFile"]).name).is_file())
        self.assertIn('Image.Text("FP360 OS"',(ROOT/"fp360.script").read_text())
