import importlib.util
from pathlib import Path
import tempfile
import unittest
spec=importlib.util.spec_from_file_location("discover",Path(__file__).resolve().parents[1]/"branding/xfce/discover-panel.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class Discovery(unittest.TestCase):
    def test_unique_and_ambiguous(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            self.assertFalse(m.discover(root)["unique"])
            xml='<channel><property name="plugins"><property name="plugin-7" value="whiskermenu"/></property></channel>'
            (root/"xfce4-panel.xml").write_text(xml)
            self.assertEqual(m.discover(root)["matches"][0]["plugin_id"],7)
            (root/"other").mkdir()
            (root/"other/xfce4-panel.xml").write_text(xml)
            self.assertFalse(m.discover(root)["unique"])
