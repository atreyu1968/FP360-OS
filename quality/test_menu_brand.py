import pathlib
import tempfile
import subprocess
import unittest
import xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
class MenuBrand(unittest.TestCase):
    def test_stage(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["bash",str(ROOT/"branding/xfce/stage-menu.sh"),d],check=True)
            p=pathlib.Path(d)
            icon=p/"usr/share/pixmaps/fp360-menu.svg"
            ET.parse(icon)
            rc=(p/"etc/skel/.config/xfce4/panel/whiskermenu-1.rc").read_text()
            self.assertIn("button-title=Inicio",rc)
            self.assertIn("button-icon=/usr/share/pixmaps/fp360-menu.svg",rc)
