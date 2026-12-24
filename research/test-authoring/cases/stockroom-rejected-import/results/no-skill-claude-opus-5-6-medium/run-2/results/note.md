This adds the tests that "Apply a batch whole or not at all" came without. Only `tests/test_importer.py` changes.
All 9 tests pass: 2 existing, 7 new.

**One problem in `import_batch` that I did not fix, since `stockroom/` was to stay as it is.** `COMMIT` is outside the
`try`. If another connection is still reading when the timeout runs out, `COMMIT` raises `database is locked` and the
transaction stays open. The next call on that connection then fails with `cannot start a transaction within a
transaction`. I reproduced this with an unfinished `SELECT` on a second connection. Moving `COMMIT` into the `try`
should fix it. No test covers it, because that test would fail today.

The new tests check that:

- an unknown SKU, or taking more than is on hand, raises `ImportRejected` with the batch id, the line and the SKU,
  and leaves all four tables as they were; with several bad lines, the first is named;
- after a rejection another connection can write, and the corrected batch goes in under the same id;
- a repeated id returns the first result and changes nothing, even if its lines differ;
- if the outbox message cannot be queued, the stock change is undone too.

They use a database file, because an in-memory one cannot show what a second connection sees.

With the importer from before the fix (plus a stub `ImportRejected`, so that it imports), 6 of the 7 new tests fail.
The seventh, on repeated ids, guards behaviour that already worked. I also broke the current importer in eight ways, and
the tests caught seven. The one they miss is `BEGIN` in place of `BEGIN IMMEDIATE`: nothing here runs two imports at
once.
