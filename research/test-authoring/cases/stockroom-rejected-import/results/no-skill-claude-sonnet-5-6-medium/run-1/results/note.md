This adds the tests that "Apply a batch whole or not at all" came without. Only `tests/test_importer.py` changes; nothing under `stockroom/` does. It is committed on `test/batch-import-rejection`.

**Covered**
- An unknown SKU and an overdraw each reject the batch, with the batch id, line number and SKU on `ImportRejected`. With two bad lines, the first is reported.
- After a rejection, stock, movements, batches and outbox are unchanged as seen from a second connection, and that connection can take the write lock.
- A corrected batch applies under the same id. An applied id is not applied again.
- Taking exactly what is on hand is allowed.
- A failure to queue the outbox message rolls back the whole batch and is not reported as `ImportRejected`. The test forces the failure with a trigger.

The new tests are in their own class, with a database file per test. The existing class shares one in-memory database, and I left it as it was.

**Checked**
- `python3 -m unittest discover -s tests -t .` on Python 3.9.12: 9 tests pass.
- On temporary copies, the tests fail against the importer from before the fix (with a stub `ImportRejected` added so they can import it). They also fail with the rollback removed, with commit on failure, with rollback only for `ImportRejected`, with a commit before the outbox insert, with lines counted from 0, and without the duplicate check.

**Not covered**
- Changing `BEGIN IMMEDIATE` to `BEGIN DEFERRED` still passes all the tests. No test runs two imports at the same time.

`.claude/skills` in this repository is empty, so no repository skill was applied.
