I added tests for `6da32e0` in `tests/test_importer.py` (commit `960f56a`). `stockroom/` is unchanged. All 10 tests pass, and they also passed in 20 shuffled orders.

**Please look at this first: a failed `COMMIT` leaves the transaction open.** `COMMIT` is outside the `try` in `import_batch`, so nothing rolls back if it fails. I reproduced it on a file database while a second connection held a read transaction, with `timeout=0`:

1. `import_batch(a, "monday", [("bolt", 1)])` raises `OperationalError: database is locked`, and `a.in_transaction` stays `True`.
2. After the reader commits, the same call raises `OperationalError: cannot start a transaction within a transaction`.

The connection stays unusable until someone rolls it back or closes it, and it keeps its write lock meanwhile. I'd move `COMMIT` inside the `try`. I left the code alone as asked, and added no test for this, so the green suite does not cover it.

**What the tests cover**
- Rejection for an unknown SKU and for taking more than is on hand: batch id, line number and SKU, with every table unchanged. Taking exactly what is on hand is accepted.
- A corrected batch under the rejected id, and a replay of an applied id.
- A malformed line, a `KeyboardInterrupt` and a failing outbox insert, each leaving nothing behind.
- A second connection can write after a rejection.

**Evidence that they can fail**
- Against the old importer, all 10 fail or have failing subtests. The old code has no `ImportRejected`, so for this run I added the class and the exception translation, without the transaction. That way the failures show partial writes and not a missing name.
- I also broke the current code by hand, one change at a time (no mutation tool). The tests caught: commit instead of rollback, `except Exception` instead of `BaseException`, line numbers from 0, a write before the transaction, a commit before the outbox insert, and no replay check.
- **Not caught:** `BEGIN` in place of `BEGIN IMMEDIATE`. Nothing tests two imports running concurrently.

**Change to existing code in the tests:** `ImportBatchTest.setUpClass` now uses the new `stocked_connection` helper. Its two tests are otherwise unchanged and still share one database; the new tests each get their own.
