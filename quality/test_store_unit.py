import configparser
import unittest
from pathlib import Path
class Unit(unittest.TestCase):
    def test_unit(self):
        c=configparser.ConfigParser(interpolation=None)
        c.read(Path(__file__).resolve().parents[1]/"security/fp360-store.service")
        s=c["Service"]
        for key,value in {"Type":"dbus","BusName":"org.fp360.Store","NoNewPrivileges":"yes","ProtectSystem":"strict","CapabilityBoundingSet":"","StandardError":"journal","RestrictAddressFamilies":"AF_UNIX"}.items():
            self.assertEqual(s[key],value)
        self.assertNotIn("Install",c)
