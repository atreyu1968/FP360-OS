import importlib.util
import hashlib
from pathlib import Path
import tempfile
import unittest
s=importlib.util.spec_from_file_location("verify",Path(__file__).resolve().parents[1]/"tools/verify-iso.py")
m=importlib.util.module_from_spec(s)
s.loader.exec_module(m)
class VerifyTest(unittest.TestCase):
    def test_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            iso=Path(d)/"test.iso"
            manifest=Path(d)/"test.sha256"
            iso.write_bytes(b"fixture")
            manifest.write_text(hashlib.sha256(b"fixture").hexdigest()+"  test.iso\n")
            self.assertTrue(m.verify(iso,manifest)["verified"])
            self.assertFalse(m.verify(iso,manifest)["publisher_authenticated"])
            iso.write_bytes(b"changed")
            self.assertFalse(m.verify(iso,manifest)["verified"])
            manifest.write_text("0"*64+"  other.iso\n")
            with self.assertRaises(ValueError): m.verify(iso,manifest)
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            iso=Path(d)/"empty.iso"
            iso.touch()
            manifest=Path(d)/"empty.sha256"
            manifest.write_text(hashlib.sha256(b"").hexdigest()+"  empty.iso\n")
            self.assertFalse(m.verify(iso,manifest)["verified"])
