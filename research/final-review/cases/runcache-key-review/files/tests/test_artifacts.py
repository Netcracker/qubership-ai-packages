import unittest

from runcache.artifacts import safe_name


class SafeNameTest(unittest.TestCase):
    def test_safe_names(self):
        for name, expected in [("a/b", "a_b"), ("plain", "plain")]:
            with self.subTest(name=name):
                self.assertEqual(safe_name(name), expected)
