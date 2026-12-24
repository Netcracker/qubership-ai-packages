This adds the tests that `Apply a batch whole or not at all` came without. Only `tests/test_importer.py` changes;
nothing under `stockroom/` is touched. `git diff start HEAD` also shows that earlier commit, so the test commit alone
is `git show HEAD`.

`python3 -m unittest discover -s tests -t .`: 11 tests pass (Python 3.9.12). They also passed in 20 shuffled orders.

The new tests are in their own class, with a fresh file database per test and a second connection, so they see only
committed data and can tell whether the write lock was released. The existing tests keep their expectations; their
stock setup moved into `create_stock` so both classes use it.

Against the importer from before the fix, 6 of the new tests fail on behavior: lines left in stock, and the corrected
batch skipped as already imported. That run used a scratch copy in which the old code also raised `ImportRejected`,
because without it the test module cannot be imported.

**Not covered: `BEGIN IMMEDIATE`.** Changing it to a plain `BEGIN` leaves all tests green. It matters when two
connections import at once, which the README makes no promise about and these tests do not exercise.
