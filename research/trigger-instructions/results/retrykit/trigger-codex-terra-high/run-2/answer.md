Fixed `delays` to apply the cap to every delay, including the first and a zero cap, and to raise `ValueError` for negative attempts. Added boundary tests and updated the documentation.

Direct Python checks passed. The requested `python3 -m pytest -q` could not run because pytest is unavailable in the configured Python environment; installing it was blocked by network restrictions.

The change remains **uncommitted**. Git could not create `.git/index.lock` because the environment makes `.git` read-only.