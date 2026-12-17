import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch
s=importlib.util.spec_from_file_location("pk",Path(__file__).resolve().parents[1]/"tools/store-packagekit.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class TestProbe(unittest.TestCase):
    def test_inactive(self):
        with patch.object(m.Gio.DBusProxy,"new_for_bus_sync") as create:
            create.return_value.get_name_owner.return_value=None
            self.assertFalse(m.probe()["available"])
    def test_active(self):
        with patch.object(m.Gio.DBusProxy,"new_for_bus_sync") as create:
            proxy=create.return_value
            proxy.get_name_owner.return_value=":1.2"
            proxy.get_cached_property.return_value=None
            result=m.probe()
            self.assertTrue(result["available"])
            self.assertFalse(result["installation_enabled"])
            self.assertFalse(result["applied"])
if __name__=="__main__": unittest.main()
