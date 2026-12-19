import unittest

from runcache.key import cache_key


class CacheKeyTest(unittest.TestCase):
    def test_source_change_changes_the_key(self):
        self.assertNotEqual(
            cache_key("pytest -q", "8.3.2", "aaa"),
            cache_key("pytest -q", "8.3.2", "bbb"),
        )
