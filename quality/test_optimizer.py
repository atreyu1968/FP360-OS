import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
spec=importlib.util.spec_from_file_location("optimizer",Path(__file__).resolve().parents[1]/"tools/optimizer.py")
opt=importlib.util.module_from_spec(spec)
spec.loader.exec_module(opt)

class OptimizerTests(unittest.TestCase):
    def test_apply_restore(self):
        with tempfile.TemporaryDirectory() as d:
            backup=Path(d)/"backup.json"
            with patch.object(opt,"current",return_value=True), patch.object(opt,"change") as change:
                opt.apply("lite",backup)
                change.assert_called_with(False)
                opt.restore(backup)
                change.assert_called_with(True)
                with self.assertRaises(FileExistsError):
                    opt.apply("lite",backup)
    def test_invalid_backup(self):
        with tempfile.TemporaryDirectory() as d:
            backup=Path(d)/"backup.json"
            backup.write_text('{"schema":"fp360.optimizer.v1","compositor":"false"}')
            with patch.object(opt,"change") as change:
                with self.assertRaises(ValueError):
                    opt.restore(backup)
                change.assert_not_called()
    def test_rollback_attempt(self):
        with tempfile.TemporaryDirectory() as d:
            backup=Path(d)/"backup.json"
            with patch.object(opt,"current",return_value=True),patch.object(opt,"change",side_effect=[RuntimeError("failure"),None]) as change:
                with self.assertRaises(RuntimeError):
                    opt.apply("lite",backup)
                self.assertEqual(change.call_count,2)
                change.assert_called_with(True)
                self.assertTrue(backup.exists())
