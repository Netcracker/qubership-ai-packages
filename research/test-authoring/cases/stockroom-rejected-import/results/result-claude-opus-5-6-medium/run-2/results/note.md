This adds the missing tests for "Apply a batch whole or not at all". Only `tests/test_importer.py` changes, and all 14
tests pass (12 are new).

**One question for you: do any databases already hold batches that failed under the old code?** The fix does not repair
them. I made a batch fail with the previous version, then sent the corrected batch under the same id with the new one:
it returned `already_imported=True` and applied nothing, and the stock still held the old partial import. If such
databases exist, they need a cleanup or a release note. I did not add a test for this, because the README does not say
what should happen.

The tests follow the README: which line is rejected and why, what a rejection leaves behind, sending a corrected batch,
sending an applied batch again, and queuing the message in the same transaction. They use a database file, not
`:memory:`, so that a second connection can check the commit and the lock.

To see the tests fail without the fix, I ran them on the old importer, changed only to raise `ImportRejected`, which it
did not have. Four fail with the reported symptoms: lines of a failed batch stay in the stock (after an unknown SKU, an
overdraw, or a refused outbox message), and the corrected batch is skipped. The other new tests pass there; they cover
the reported line, the stock limit, repeated ids, and access from a second connection.

The existing tests keep their assertions; their setup now calls the `open_stock` helper that the new tests also use.
