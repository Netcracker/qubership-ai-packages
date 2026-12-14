Fixed both issues and added regression tests. The cap now applies to every delay, including when it is zero, and negative attempts raise `ValueError`.

All 6 tests passed with `python3 -m pytest -q` after adding the existing local pytest installation to `PYTHONPATH`. Without that adjustment, the session’s Python cannot find pytest.

The change **could not be committed**: the filesystem sandbox prevents Git from creating `.git/index.lock`. The changes remain uncommitted on the current branch.