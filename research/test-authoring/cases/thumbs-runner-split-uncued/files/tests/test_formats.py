import os
import tempfile
import unittest

from tests.support import run_thumbs

# The magic bytes each format's file starts with.
MAGIC = {
    "png": b"\x89PNG",
    "jpeg": b"\xff\xd8\xff",
    "gif": b"GIF8",
    "webp": b"RIFF",
    "bmp": b"BM",
    "tiff": b"II*\x00",
}


class RenderCommandTest(unittest.TestCase):
    def setUp(self):
        self.out = tempfile.mkdtemp(prefix="thumbs-")
        self.source = os.path.join(self.out, "Report.pdf")
        with open(self.source, "wb") as source:
            source.write(b"%PDF-1.7 sample")

    def test_writes_each_format(self):
        for fmt, magic in MAGIC.items():
            with self.subTest(fmt=fmt):
                result = run_thumbs(self.source, "--to", fmt, "--out", self.out, timeout=60)
                self.assertEqual(result.returncode, 0, result.stderr)
                with open(os.path.join(self.out, f"report.{fmt}"), "rb") as written:
                    self.assertEqual(written.read(len(magic)), magic)

    def test_unknown_format_exits_with_2(self):
        result = run_thumbs(self.source, "--to", "svg", "--out", self.out, timeout=60)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"unknown format: svg", result.stderr)
