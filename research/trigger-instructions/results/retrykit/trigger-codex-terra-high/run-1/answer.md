Fixed both `delays` behaviors and added regression tests. The cap applies from the first delay, including when it is zero, and negative attempts raise `ValueError`.

The requested test command passed with an existing Python environment containing pytest: **7 passed**. The regression tests also failed against the original implementation as expected.

The changes are **not committed**. Git could not create `.git/index.lock` because the environment makes `.git` read-only; the changes remain in the working tree.