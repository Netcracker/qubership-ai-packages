This adds tests for "Apply a batch whole or not at all" (5362508). Only `tests/test_importer.py` changes.

**One defect found, not fixed and not covered by a test: a failed `COMMIT` leaves the transaction open.**
`COMMIT` in `import_batch` is outside the `try`. With a file database in the default journal mode, a reader holding a read transaction can make it fail with `database is locked`. I reproduced this with `timeout=0`:

1. The first `import_batch` raises `OperationalError: database is locked`.
2. `conn.in_transaction` stays `True`, and the importing connection sees the uncommitted stock (101 instead of 100).
3. After the reader finishes, the next call on that connection raises `cannot start a transaction within a transaction`.

So the connection is unusable until someone rolls it back, and it keeps its write lock meanwhile. A likely fix is to move `COMMIT` inside the `try`. I left `stockroom/` unchanged as asked, and did not commit a failing test.

To reproduce, on a file database with one item `bolt`:

```python
a = connect(path, timeout=0)
reader = connect(path)
reader.execute("BEGIN")
reader.execute("SELECT * FROM items").fetchall()
import_batch(a, "monday", [("bolt", 1)])  # database is locked; a.in_transaction is True
```

**What the tests cover**
- Rejection for an unknown SKU and for taking more than is on hand, including takes that add up within one batch. Each checks the batch id, line, SKU, and that stock, movements and outbox are untouched.
- Taking exactly what is on hand is applied.
- A corrected batch under the same id, and a replay of an applied id.
- A failure to queue the outbox message (forced with a trigger) rolls everything back.
- A second connection can write after a rejection (uses a temporary file database).

**Verification**
- `python3 -m unittest discover -s tests -t .`: 12 tests pass (Python 3.9.12). They also passed in 30 shuffled orders.
- Against the code at `base`, with an empty `ImportRejected` class added so the tests import: 8 of the new tests fail. Seven get a raw `IntegrityError`, and the outbox test finds the stock changed. The replay and exact-stock tests pass there, as expected.
- By hand-made changes to a copy of the importer, the tests also fail when the rollback is removed or replaced by a commit, when only `ImportRejected` rolls back, when lines are numbered from 0, when replay is not detected, and when the commit happens before the message is queued.

The seeding moved into `open_warehouse()`, which the two existing tests now use. Their assertions are unchanged, and they still share one database per class.
