import ast
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
class Service(unittest.TestCase):
    def test_interface(self):
        tree=ast.parse((ROOT/"tools/store-bus-service.py").read_text())
        cls=next(n for n in tree.body if isinstance(n,ast.ClassDef))
        self.assertEqual({n.name for n in cls.body if isinstance(n,ast.FunctionDef)},{"CheckInstallAuthorization","InstallationEnabled"})
        method=cls.body[0]
        self.assertTrue(any(k.arg=="sender_keyword" and k.value.value=="sender" for k in method.decorator_list[0].keywords))
    def test_bus_policy(self):
        root=ET.parse(ROOT/"security/org.fp360.Store.conf").getroot()
        self.assertEqual(root.find("./policy[@user='root']/allow").get("own"),"org.fp360.Store")
        self.assertEqual(root.find("./policy[@context='default']/deny").get("own"),"org.fp360.Store")
