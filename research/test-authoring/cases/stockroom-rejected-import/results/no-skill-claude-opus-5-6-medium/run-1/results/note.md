This adds the tests that "Apply a batch whole or not at all" (996d6f7) came without. Only `tests/test_importer.py`
changes. All 10 tests pass: 8 new, 2 existing.

The new `BatchAtomicityTest` covers what the README promises:

- An unknown SKU, or taking more than is on hand, raises `ImportRejected` with the batch id, the first bad line and its
  SKU. Stock, movements, batch ids and outbox stay as they were. Taking exactly what is on hand is accepted.
- After a rejection another connection can write, and a corrected batch is applied under the same id.
- A batch id that was already applied returns the first result and changes nothing, even if the lines differ.
- If the outbox message cannot be queued, the batch is not applied. A trigger that refuses the insert stands in for the
  failure.

The new class creates a database file for each test, unlike the shared in-memory one in `ImportBatchTest`, because some
tests need a second connection and exact table contents.

To check that the tests can fail, I ran them against the importer from before the fix (with a stub `ImportRejected` so
that the import works): 6 of the 8 fail. The other two, taking exactly what is on hand and resending an applied batch,
describe behaviour the fix did not change. I also broke the current importer in ten ways, such as no rollback, no
commit, and queuing the message outside the transaction; each made at least one test fail.

Not covered: calling `import_batch` inside an open transaction, which the README tells callers not to do.
