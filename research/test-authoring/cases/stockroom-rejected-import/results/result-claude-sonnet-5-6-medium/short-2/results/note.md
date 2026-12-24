Tests for 4465b73, "Apply a batch whole or not at all". Only `tests/test_importer.py` changes; `stockroom/` and the two existing tests are as they were.

**Please look at this first: a failed `COMMIT` leaves the connection stuck.** `COMMIT` in `import_batch` is outside the `try`. With another connection holding a read transaction on the same file, `COMMIT` raised `database is locked`, the transaction stayed open, and after the reader had finished, the next call on that connection raised `cannot start a transaction within a transaction`. I reproduced this with a script; no test covers it and I did not change the code. A likely fix is to move `COMMIT` inside the `try`.

**What the new tests cover** (`WholeOrNothingImportTest`, on a database file per case):
- rejection for an unknown SKU or too little stock, with the batch id, line and SKU of the first bad line, and stock, movements and outbox unchanged
- taking exactly what is on hand, including stock added by an earlier line
- resending a corrected batch under the rejected id
- a write from another connection after a rejection
- a repeated id returning the first result
- a failing outbox insert (forced with a trigger) leaving nothing behind

**Results**
- All 8 tests pass, also in 30 shuffled orders (run before the commit).
- Against the code before the fix, with `ImportRejected` aliased to `sqlite3.IntegrityError` so that the tests can import it: the corrected resend is reported as `already_imported=True`, and the failed outbox insert leaves stock and movements changed. The six rejection rows error on the missing `batch_id` attribute, so that run does not show their state checks failing.
- By hand-made breakages of the current code: removing the rollback or the transaction, numbering lines from 0, reporting the wrong SKU, returning the new length on a resend, and committing before the outbox insert each fail at least one test.

**Not covered** (both breakages pass the suite)
- `BEGIN IMMEDIATE` changed to `BEGIN`: nothing tests two connections importing at once. The README promises nothing about that case.
- `except BaseException` changed to `except Exception`: nothing tests an interrupt such as `KeyboardInterrupt` during an import.
