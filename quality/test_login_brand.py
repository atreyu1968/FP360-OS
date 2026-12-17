import configparser
import pathlib
import subprocess
import tempfile
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class LoginBrand(unittest.TestCase):
    def test_stage(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["bash",str(ROOT/"branding/stage-login.sh"),d],check=True)
            root=pathlib.Path(d)
            c=configparser.ConfigParser(interpolation=None)
            c.read(root/"etc/lightdm/lightdm-gtk-greeter.conf.d/60-fp360-brand.conf")
            self.assertEqual((root/c["greeter"]["background"].lstrip("/")).read_bytes(),(ROOT/"branding/wallpaper.svg").read_bytes())
            self.assertIn("~a11y",c["greeter"]["indicators"])
