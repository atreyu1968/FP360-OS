from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
class Policy(unittest.TestCase):
    def test_defaults(self):
        root=ET.parse(Path(__file__).resolve().parents[1]/"security/org.fp360.store.policy").getroot()
        actions=root.findall("action")
        self.assertEqual(len(actions),1)
        self.assertEqual(actions[0].get("id"),"org.fp360.store.install")
        self.assertEqual({e.tag:e.text for e in actions[0].find("defaults")},{"allow_any":"no","allow_inactive":"no","allow_active":"auth_admin"})
