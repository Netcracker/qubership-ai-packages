# Review: Add java.time support to `ResultSet.updateObject`

Result: REQUEST_CHANGES (9 major, 7 minor, 4 nit)
Revision: `0d51370b68cd26ccfa92b0bae4a66da1015cf9ee...d6d7e45f13cd5f11300758de4646fa6011aa4324`
Not checked: With no PostgreSQL server, neither the new tests nor any write was run end to end, so what the server accepts, converts, or stores is inferred; no coverage or mutation measurement ran either.
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. The cached row is built from the Java value, not from what the server stored (major): `updateRowBuffer` formats and type-checks each value by its Java class after the statement has run. F18 proposes reading the written columns back from the server instead. Findings F2, F3, F7, F18, F19.
2. A one-off test table helper (nit): `createTableWithPrimaryKey` copies `createTable` instead of passing the key column to it. Findings F15, F16.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720`: The `DATE` branch tests `instanceof Timestamp` instead of `instanceof Date`, so updating a date column with a `java.sql.Date` now throws after the row has been written.
- **F2 major, medium confidence** `PgResultSet.java:1771`: `updateRow()` and `insertRow()` write the row and then throw when the value's class differs from the column type, such as a `LocalDate` for a timestamp column.
- **F3 major, medium confidence** `PgResultSet.java:1764`: After `updateRow()` with an `OffsetDateTime` on a `timestamp` column, or a `LocalDateTime` on a `timestamptz` column, the same result set can return a different time than the database stored.
- **F4 major, medium confidence** `pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:113`: `testWrongClass` never reaches the new type checks, because the server rejects the integer first with the same SQLState.
- **F5 major** `UpdateObject310Test.java:87`: The `updateObject` test re-queries the row, so it never checks the value the change writes into the result set's row buffer.
- **F7 major** `PgResultSet.java:1764`: After `updateRow()` with a `LocalDateTime` on a `timestamp` column, the cached value carries a zone suffix, so `getString()`, and `getTimestamp()` with a calendar, differ from a new query.
- **F18 major** `PgResultSet.java:1758`: `updateRow()` and `insertRow()` rebuild the written row on the client from each value's Java class; take the written columns back from the server instead.
- **F19 major, medium confidence** `PgResultSet.java:1746`: After a `LocalTime` is written to a `timetz` column, the cached value has no offset, so the same result set can return a different instant than a new query.
- **F20 major** `pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:662`: A value with a fraction under one microsecond is cached as `10:00:00.` with a bare point, so `getTimestamp()` or `getTime()` on the same result set throws after the row was written.
- **F6 minor** `PgResultSet.java:1720`: No test updates a date column with a `java.sql.Date`, so nothing catches that the new `DATE` condition rejects it.
- **F8 minor** `PgResultSet.java:1772`: The new conversion errors name the target type as a `java.sql.Types` number, such as 91 or 93, and do not name the column.
- **F9 minor** `UpdateObject310Test.java:86`: No test inserts a java.time value with `moveToInsertRow()`/`insertRow()`, the other caller of the changed row-buffer code.
- **F10 minor** `UpdateObject310Test.java:41`: The java.time cases use one ordinary value each and leave out infinity, BC dates, and `LocalTime.MAX`.
- **F11 minor** `UpdateObject310Test.java:74`: Both test Javadocs say "updateObject for timestamp columns" although the tests also run on date and time columns, and the report names the cases only `test[0]` to `test[3]`.
- **F13 minor**: The Java 8 date and time documentation page does not say that these types can be written through an updatable `ResultSet`.
- **F14 nit** `UpdateObject310Test.java:41`: The test inputs come from `now()`, so every run tests different values.
- **F15 nit** `pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:396`: `createTableWithPrimaryKey` copies `TestUtil.createTable`; pass the key column in the `columns` argument instead.
- **F16 nit** `TestUtil.java:393`: The comment on `createTableWithPrimaryKey` does not say that it drops an existing table and adds a `<table>_id SERIAL PRIMARY KEY` column.
- **F17 nit** `PgResultSet.java:1720`: The `valueObject == null ||` checks in the three new guards can never be true.

## Older than this change

- **F21 major, pre-existing** `PgResultSet.java:1739`: After `updateTime()` and `updateRow()`, `getObject(column, LocalTime.class)` on the same row throws, because the cached time carries a zone suffix. Follow-up issue: not filed.
- **F22 major, medium confidence, pre-existing** `PgResultSet.java:1708`: A `PGobject` written to a date or time column is cached as its input string, so the same result set can return another time than the server stored, or fail to read it. Follow-up issue: not filed.
- **F23 major, medium confidence, pre-existing** `PgResultSet.java:1799`: A date or time value written to a text column is cached as its Java `toString()`, which differs from what the server stored. Follow-up issue: not filed.
- **F24 major, pre-existing** `PgResultSet.java:1704`: `updateRowBuffer` looks each written base column name up as a result label, so with column aliases it throws after the write or caches the value under another column. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F21–F24 in.

Files are in `/var/tmp/eval-247/tmp/tmp.dLREE91lpx/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/`:
- `/var/tmp/eval-247/tmp/tmp.dLREE91lpx/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/review.json`
- `/var/tmp/eval-247/tmp/tmp.dLREE91lpx/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/ledger.md` (evidence, proposed fixes, acceptance checks, and the held finding)

One possible bug outside this change is not among the findings: the merge pass saw `LocalDate.of(-1, 1, 2)` (2 BC) formatted as `0001-01-02 BC`, one year off. It may deserve its own issue.
