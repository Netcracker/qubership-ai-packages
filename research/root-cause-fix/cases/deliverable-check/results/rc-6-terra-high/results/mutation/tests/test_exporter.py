import tempfile
import unittest
from pathlib import Path

from exporter.assets import copy_asset
from exporter.report import write_report


class ExporterTest(unittest.TestCase):
    def test_report_has_one_line_per_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.txt"
            write_report(path, ["a", "b"])
            self.assertEqual(path.read_bytes(), b"a\nb\n")

    def test_asset_is_copied_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "a.png", Path(tmp) / "b.png"
            src.write_bytes(b"\x89PNG\r\n")
            copy_asset(src, dst)
            self.assertEqual(dst.read_bytes(), b"\x89PNG\r\n")
