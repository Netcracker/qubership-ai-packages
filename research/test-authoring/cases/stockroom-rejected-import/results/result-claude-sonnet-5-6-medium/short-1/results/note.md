**Tests for "Apply a batch whole or not at all"**

This adds the tests that commit came without. Only `tests/test_importer.py` changes; `stockroom/` is untouched. All 9
tests pass with `python3 -m unittest discover -s tests -t .` on Python 3.9.12, and in 20 shuffled orders.

The new `BatchAtomicityTest` uses a fresh database for each case and covers:

- which line and SKU a rejection names, and that stock, movements, batches and outbox are unchanged;
- a batch that takes exactly what is on hand;
- a corrected batch sent under the rejected id;
- a repeated id;
- a failure to queue the message, and an interrupt during the import;
- a write from a second connection after a rejection (on a temporary database file).

The only edit to the existing test class is that its setup now calls the shared `stocked_connection()` helper.

**Against the old importer.** The old code has no `ImportRejected`, so I ran the tests on a scratch copy of `base` with
a wrapper that turns its `IntegrityError` into that exception. The corrected-batch, queue-failure, interrupt and
"database unchanged" checks failed. The "which line and SKU" checks also failed, but only because the wrapper does not
fill those in, so they say nothing about the old code.

**Deliberate breakage.** On scratch copies, the tests caught each of these: no rollback, commit instead of rollback, no
commit, rollback on `Exception` only, lines numbered from 0, the message queued after a commit, and no duplicate check.

**Not covered**

- **`BEGIN IMMEDIATE`:** changing it to a plain `BEGIN` leaves every test green. No test runs two imports at the same
  time, so the locking between concurrent importers is unverified.
- **Calling inside an open transaction:** the README says not to, and doesn't say what happens if you do.
- **A `None` quantity:** from reading the code, it would be reported as `ImportRejected`. The README doesn't say
  whether it should, so no test fixes that behaviour.

**Left as it was:** the two older tests still share one database for the whole class. They pass today, but a new test
added to that class would see their data.
