Tests for 133db27 (Apply a batch whole or not at all). Only `tests/test_importer.py` changes; `stockroom/` is untouched.

**One problem in the code, not fixed here.** `COMMIT` in `import_batch` is outside the `try`. I held a read transaction
open on a second connection (file database, default journal mode) and imported a batch:

- the import raised `OperationalError: database is locked`;
- the connection stayed `in_transaction`;
- after the reader finished, a retry on the same connection raised `cannot start a transaction within a transaction`;
- another connection's write raised `database is locked`.

So a busy database at commit time leaves the importer holding its lock until the connection is rolled back or closed.
Moving `COMMIT` inside the `try` should fix it (I have not tried it). No test covers this: it would fail today.

**What the new tests cover**

- Rejections (unknown SKU, one more than on hand, two lines that together take too much, a take that only a later line
  would cover, two bad lines): the batch id, line and SKU reported, and stock, movements and outbox unchanged.
- Taking exactly what is on hand is accepted.
- After a rejection, a corrected batch applies under the same id, and another connection can write.
- A malformed line, `KeyboardInterrupt`, and a failed outbox insert leave nothing behind.
- A repeated id returns the first result and changes nothing.

The new class builds a fresh database per test. The setup it shares with the existing class is now
`stocked_connection()`; the two existing tests are otherwise unchanged and still share one database between them.

**Verification** (Python 3.9.12)

- `python3 -m unittest discover -s tests -t .`: 9 tests pass.
- Against the pre-fix `stockroom/`, with `ImportRejected` aliased to `sqlite3.IntegrityError` so the tests can import:
  the leftover-state, resend, interrupted and outbox tests fail on what was left behind. The `check='error'` rows error
  only because the alias has no `line` or `sku`.
- Hand-made mutants in a scratch copy: removing the rollback, committing on error, removing the commit, catching only
  `Exception`, numbering lines from 0, committing before the outbox insert, and dropping the duplicate check each fail
  at least one test.
- One mutant survives: `BEGIN IMMEDIATE` changed to `BEGIN`. It matters for concurrent importers, which these tests do
  not exercise.
