import tempfile
import unittest

from runcache.store import Store, run_cached


class RunCachedTest(unittest.TestCase):
    def test_second_run_with_the_same_key_reuses_the_result(self):
        store = Store(tempfile.mkdtemp())
        calls = []

        def run():
            calls.append(1)
            return {"passed": 3}

        self.assertEqual(run_cached(store, "k1", run), {"passed": 3})
        self.assertEqual(run_cached(store, "k1", run), {"passed": 3})
        self.assertEqual(len(calls), 1)
