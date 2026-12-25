This adds the tests for "Apply a batch whole or not at all". Only `tests/test_importer.py` changes, and all 14 tests
pass.

The tests follow the README: which line a rejection names, what a failed import leaves behind, sending a corrected
batch under the same id, writing from another connection after a rejection, and repeating an id that was applied. Two
tests go beyond rejected lines: a failure to queue the outbox message, and a `KeyboardInterrupt` in the middle of a
batch.

I moved the fixture from `setUpClass` to `setUp`, because the tests shared one database and the new ones depend on the
exact stock. The two existing tests are otherwise unchanged.

To see the tests fail on the old behavior, I ran them against the importer from `base` with only `ImportRejected`
added, since without it the test module does not import. Five fail: the four "changes nothing" tests for failed
batches find the first line still applied, and the corrected batch comes back as `already_imported=True`. The other
new tests pass there. They cover the reported line, the stock limit, repeated ids, and the lock, which the old code
could not leave held because it opened no transaction.

One gap: no test fails if `BEGIN IMMEDIATE` becomes a plain `BEGIN`. The difference shows only when two connections
import at the same time, and the README does not say what should happen then. If concurrent imports are meant to be
supported, that needs a stated behavior and a test.
