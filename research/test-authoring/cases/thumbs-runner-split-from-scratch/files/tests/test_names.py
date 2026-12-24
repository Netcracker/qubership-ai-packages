import unittest

from thumbs.render import normalize_name


class NormalizeNameTest(unittest.TestCase):
    def test_names(self):
        for name, expected in [
            ("Report.pdf", "report"),
            ("notes", "notes"),
            ("archive.tar.gz", "archive.tar"),
        ]:
            with self.subTest(name=name):
                self.assertEqual(normalize_name(name), expected)
