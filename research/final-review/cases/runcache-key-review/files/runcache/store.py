"""A directory of cached results, shared by every CI host through a network mount."""

import json
import os


class Store:
    def __init__(self, root):
        self.root = root

    def get(self, key):
        try:
            with open(os.path.join(self.root, key + ".json"), encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return None

    def put(self, key, result):
        os.makedirs(self.root, exist_ok=True)
        with open(os.path.join(self.root, key + ".json"), "w", encoding="utf-8") as f:
            json.dump(result, f)


def run_cached(store, key, run):
    """Return the stored result under ``key``, or call ``run()`` and store what it returns."""
    cached = store.get(key)
    if cached is not None:
        return cached
    result = run()
    store.put(key, result)
    return result
