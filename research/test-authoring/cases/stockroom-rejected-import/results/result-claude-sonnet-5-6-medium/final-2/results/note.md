I added tests for 858f08d (all-or-nothing batch import). Only `tests/test_importer.py` changed; `stockroom/` is as it was. All 12 tests pass, including in 20 shuffled orders.

**Covered:** rejection for an unknown SKU and for insufficient stock (including two lines that only together overdraw), the line number and SKU reported, nothing stored afterwards, no write lock left behind, resending a corrected batch under the same id, repeating an applied id, and a failed outbox insert (forced with a SQLite trigger).

The new tests are in their own class with a database file per test, so a second connection can check commits and locks. I moved the seed data into `create_stock`, which the existing class now calls too.

**Against the old code:** I ran the new tests on the `base` sources with `ImportRejected` aliased to `sqlite3.IntegrityError`, since the class did not exist there. They show the bug: partial stock and movements left behind, and a corrected batch reported as `already_imported`. Some of the errors in that run are only the alias lacking `batch_id`.

**Not covered:** changing `BEGIN IMMEDIATE` to a plain `BEGIN` leaves every test passing, because no test runs two imports concurrently. The README and commit message state no concurrency guarantee. If you intend `IMMEDIATE` to provide one, it needs its own test.

The other hand-made mutations I tried (rollback, commit, exception scope, line numbering, duplicate-id handling) each made at least one test fail.
