import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from checks.encoding import check_source

ROOT = Path(__file__).resolve().parent.parent


def run_check(*directories):
    return subprocess.run([sys.executable, "-m", "checks.encoding", *directories], cwd=ROOT, capture_output=True,
                          text=True)


class EncodingCheckTest(unittest.TestCase):
    def test_reports_open_without_encoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "sample.py").write_text("open('a.txt', 'w')\n", encoding="utf-8")
            result = run_check(tmp)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertEqual(result.stdout, f"{tmp}/sample.py:1: text-mode open without an encoding\n")

    def test_open_forms_report_text_calls_without_encoding(self):
        for source in ("io.open('a', 'w')", "p.open('w')", "p.open(mode='w')",
                       "p.open()", "p.open(mode=mode)"):
            with self.subTest(source=source):
                self.assertEqual(check_source(source), [1])

    def test_open_forms_accept_binary_or_encoded_calls(self):
        for source in ("io.open('a', 'rb')", "p.open('rb')", "p.open(mode='wb')",
                       "io.open('a', 'w', -1, 'utf-8')", "p.open('w', -1, 'utf-8')",
                       "p.open('w', encoding='utf-8')"):
            with self.subTest(source=source):
                self.assertEqual(check_source(source), [])

    def test_open_with_encoding_is_not_reported(self):
        self.assertEqual(check_source("open('a.txt', 'w', encoding='utf-8')\n"), [])

    def test_binary_open_is_not_reported(self):
        self.assertEqual(check_source("open('a.bin', 'rb')\n"), [])

    def test_read_text_without_encoding_is_reported(self):
        self.assertEqual(check_source("p.read_text()\n"), [1])

    def test_exporter_is_clean(self):
        result = run_check("exporter")
        self.assertEqual(result.returncode, 0, result.stdout)
