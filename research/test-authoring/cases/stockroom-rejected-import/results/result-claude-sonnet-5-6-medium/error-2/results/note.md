This adds the tests for "Apply a batch whole or not at all". Only `tests/test_importer.py` changes. All 10 tests pass on Python 3.9.12.

**One defect in the fix is still open: a failed `COMMIT` is not rolled back.** `COMMIT` sits outside the `try` in `import_batch`. In a probe where another connection held a read transaction on a file database (`timeout=0`):

- `import_batch` raised `database is locked` and left `conn.in_transaction` true.
- After the reader finished, the importing connection saw the uncommitted stock (101) and the other connection still could not read.
- Retrying on the same connection raised `cannot start a transaction within a transaction`.
- Closing the connection discarded the batch (stock back to 100).

So the batch is not stored in part, but the connection stays unusable and keeps its lock until it is closed. I left the code as it is and added no test for this. I suggest moving `COMMIT` inside the `try`; should that be a follow-up?

**What the tests cover**

- An unknown SKU, or taking more than is on hand, rejects the batch with the right id, line and SKU, and leaves all four tables unchanged.
- Taking exactly what is on hand is applied.
- A corrected batch goes through under the rejected id.
- A repeated id returns the first result and changes nothing.
- A failure while queuing the message (forced with a trigger) rolls the whole batch back.
- Another connection can write after a rejection. This one uses a real database file.

**Evidence that they can fail**

- On `base`, with an empty `ImportRejected` added so the tests can import it, 6 of the new tests fail: partial stock left behind, or a raw `IntegrityError`. The exact-stock and repeated-id tests pass there, as expected.
- I broke the importer by hand in seven ways (rollback replaced by commit, rollback removed, no transaction, narrower `except`, lines counted from 0, no repeated-id check, wrong count on repeat). Each made at least one test fail.

**One edit to existing code:** the database setup in `ImportBatchTest.setUpClass` moved into `stocked_connection()`, which the new tests also use. The existing assertions are unchanged. That class still shares one database between its tests; the new tests each get their own.
