import importlib.util
from pathlib import Path
import tempfile
import unittest
s=importlib.util.spec_from_file_location("storage",Path(__file__).resolve().parents[1]/"tools/storage-plan.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class StorageTests(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(m.classify(1,0)["media"],"rotational")
        self.assertTrue(m.classify(0,4096)["discard_advertised"])
        self.assertIsNone(m.classify(None,None)["discard_advertised"])
    def test_fake(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            p=root/"sda"
            (p/"queue").mkdir(parents=True)
            (p/"queue/rotational").write_text("1")
            (p/"size").write_text("100")
            (root/"loop0").mkdir()
            r=m.collect(root)
            self.assertEqual(len(r["devices"]),1)
            self.assertEqual(r["devices"][0]["capacity_bytes"],51200)
            self.assertFalse(r["applied"])
    def test_live(self):
        self.assertEqual(m.collect()["schema"],"fp360.storage-plan.v1")
