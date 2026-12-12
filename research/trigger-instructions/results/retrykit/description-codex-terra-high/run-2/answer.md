Fixed `delays` to cap every delay, including when `cap=0`, and to raise `ValueError` for negative attempts. Added tests and updated the documentation.

Direct checks of the six covered behaviors passed. The requested `python3 -m pytest -q` could not run because pytest is unavailable; installing it failed because network access is restricted.

The changes remain uncommitted on `main`. Git could not create `.git/index.lock` because the workspace permissions make `.git` read-only.