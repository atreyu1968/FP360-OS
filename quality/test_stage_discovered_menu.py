import importlib.util
from pathlib import Path
import tempfile
import unittest
spec=importlib.util.spec_from_file_location("stage",Path(__file__).resolve().parents[1]/"branding/xfce/stage-discovered-menu.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
class Stage(unittest.TestCase):
    def test_stage(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaises(ValueError): m.stage(root)
            (root/"xfce4-panel.xml").write_text('<channel><property name="plugins"><property name="plugin-7" value="whiskermenu"/></property></channel>')
            self.assertEqual(m.stage(root),7)
            self.assertTrue((root/"etc/skel/.config/xfce4/panel/whiskermenu-7.rc").is_file())
            self.assertFalse((root/"etc/skel/.config/xfce4/panel/whiskermenu-1.rc").exists())
            self.assertTrue((root/"usr/share/pixmaps/fp360-menu.svg").is_file())
