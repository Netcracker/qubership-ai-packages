# Tests for "Apply a batch whole or not at all"

I added `tests/test_rejection.py`; nothing under `stockroom/` changed. All 10 tests pass
(`python3 -m unittest discover -s tests -t .`).

The new tests cover:
- rejection for an unknown SKU and for short stock, including two lines that only together take too much;
- the batch id, first failing line and SKU on `ImportRejected`;
- stock, movements, batches and outbox unchanged afterwards, as read from a second connection;
- another connection writing after a rejection, and a corrected batch applying under the same id;
- a repeated batch id changing nothing;
- a failed outbox insert rolling the whole batch back.

Against the code before the fix, 7 of the 8 new tests fail; the repeated-id test passes, as that behaviour is not new.
For that run I added a stub `ImportRejected` to a temporary copy of the old code so the tests could import it.

## Worth fixing: a failed COMMIT leaves the transaction open

`import_batch` runs `COMMIT` outside the `try` (`stockroom/importer.py`, end of `import_batch`). I reproduced this with a
file database in the default journal mode while a second connection held an open read transaction:

1. The import raises `OperationalError: database is locked`, and `conn.in_transaction` stays `True`.
2. After the reader finishes, the next call on the same connection raises
   `OperationalError: cannot start a transaction within a transaction`.

The batch is not committed, but the connection can't import again until someone rolls it back or closes it, and it
may keep blocking others meanwhile. Moving `COMMIT` inside the `try` should fix it. I left the code as it is, as
asked, and added no test for this case.

No repository skill was used: `.claude/skills` is empty.
