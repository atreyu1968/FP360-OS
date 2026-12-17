import runpy
import tempfile
import unittest
from pathlib import Path
sample=runpy.run_path(str(Path(__file__).resolve().parents[1]/"tools/app-memory.py"))["sample"]
class Memory(unittest.TestCase):
    def test_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            for pid,parent,pss in [(10,1,100),(11,10,200),(12,11,300),(13,1,900)]:
                d=p/str(pid); d.mkdir()
                (d/"stat").write_text(f"{pid} (test name) S {parent} 0")
                (d/"smaps_rollup").write_text(f"Pss: {pss} kB\n")
            self.assertEqual(sample(10,p)["pss_kib"],600)
            (p/"11"/"smaps_rollup").unlink()
            self.assertFalse(sample(10,p)["complete"])
