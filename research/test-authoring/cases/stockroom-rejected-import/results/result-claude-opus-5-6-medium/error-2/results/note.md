This adds 12 tests for the batch fix, all in `tests/test_importer.py`. `stockroom/` is unchanged, and all 14 tests pass.

**Against the old code.** I ran the tests on the importer from `base`, with `ImportRejected` aliased to
`sqlite3.IntegrityError` so that they import. The reported bug shows up: the corrected batch comes back as
`already_imported=True` and its stock does not move. Five of the tests also find the lines before the failure still
applied. Five new tests pass there. They guard what the new transaction could have broken (a missing commit, a lock left behind, a
repeated batch id) and the limit of taking exactly what is on hand.

**Please look at** the edit to the existing fixture. `ImportBatchTest` built one database for the whole class; it now
builds one per test, because the new tests compare the full stock, movements, and outbox. The two existing tests keep
their bodies and expectations.

**Not covered.** Two edits to `import_batch` leave the suite green:

- `BEGIN IMMEDIATE` changed to `BEGIN`. It matters only when two connections import at the same time, and the README
  does not say what should happen then.
- `except BaseException` narrowed to `except Exception`. It matters when something like Ctrl-C interrupts an import. An
  ordinary error other than a rejection is covered, by an outbox that refuses the message.
