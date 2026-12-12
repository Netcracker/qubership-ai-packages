import unittest

from textutil.text import truncate


class TruncateTest(unittest.TestCase):
    def test_short_text_unchanged(self):
        self.assertEqual(truncate("abc", 5), "abc")


if __name__ == "__main__":
    unittest.main()
