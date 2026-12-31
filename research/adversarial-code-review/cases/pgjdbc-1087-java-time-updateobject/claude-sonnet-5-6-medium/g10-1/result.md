# Review: Support java.time objects in ResultSet.updateObject

Result: REQUEST_CHANGES (7 major, 7 minor, 4 nit)
Revision: `0d51370b68cd26ccfa92b0bae4a66da1015cf9ee...d6d7e45f13cd5f11300758de4646fa6011aa4324`
Not checked: neither the project build nor any test was run, and nothing was tried against a database, because Maven and a PostgreSQL server were not available. What the server accepts and stores, and whether the new tests pass, is inferred from the code.
Held until the code is settled: 1 finding (F10, in the ledger)

**Start with F1.** It is a regression in existing behavior: `updateDate()` followed by `updateRow()` now writes the row and then throws. The one-line fix is `valueObject instanceof Date` in place of `instanceof Timestamp` at `PgResultSet.java:1720`.

## Main problems

1. The current row is built from the caller's value after the write (major). `updateRow()` and `insertRow()` encode the caller's Java object instead of reading back what the server stored. Findings F2, F3, F21; F2 carries the fix.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720`: the `DATE` branch tests for `Timestamp` instead of `java.sql.Date`, so `updateDate()` followed by `updateRow()` or `insertRow()` throws after the row is written.
- **F2 major, medium confidence** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1771`: a value of another date or time type makes `updateRow()` or `insertRow()` throw although the database has accepted it.
- **F3 major, medium confidence** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1764`: after `updateRow()`, a java.time value in a `timestamp` or `timestamptz` column can read back from the same `ResultSet` differently from what was stored.
- **F4 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:87`: the round-trip test re-queries the database and never reads the updated row, so a wrong value there passes.
- **F5 major, medium confidence** `pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:113`: `testWrongClass` can't reach the new `DATATYPE_MISMATCH` branches because the server rejects the `Integer` first, so it passes without the change.
- **F21 major, medium confidence** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1746`: a `LocalTime` written to a `timetz` column is cached without an offset, so the current row differs from the stored value.
- **F23 major, medium confidence** `pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:662`: a time with 1 to 999 ns past the second is formatted as `12:00:00.`, which `getTime` and `getTimestamp` on the updated row can't parse.
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1732`: the new errors name the column type by its number, as in "conversion to 91 from ...".
- **F7 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:86`: no test calls `insertRow()` with a java.time value.
- **F8 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41`: no test covers infinity (`MIN`/`MAX`) or a non-UTC `OffsetDateTime`.
- **F9 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:101`: the two test doc comments are identical and both say "timestamp columns", and the test ids don't name the case.
- **F11 minor** `docs/documentation/head/java8-date-time.md:70`: the Java 8 date and time page doesn't say `updateObject` now accepts these types.
- **F12 minor** `pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:393`: the helper's comment doesn't say it adds a key column named `<table>_id`.
- **F13 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41`: the test data comes from `now()`, so each run tests different values.
- **F14 nit** `pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:396`: `createTableWithPrimaryKey` repeats `createTable` and could delegate to it.
- **F15 nit** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1771`: the three new throws differ only in the `Types` constant.
- **F16 nit** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720`: the added `valueObject == null ||` conditions can never be true.

## Older than this change

These don't count toward the result, and this pull request doesn't owe a fix for them. All concern the current row after `updateRow()` or `insertRow()`. This is a local review, so there is no tracker to file follow-up issues in.

- **F17 major, pre-existing** `PgResultSet.java:1799`: after writing `true` to a boolean column, `getBoolean` returns `false`.
- **F18 major, pre-existing** `PgResultSet.java:1799`: `SQLXML`, arrays, maps and some other values are cached as `String.valueOf` of the object, not the stored value.
- **F19 major, medium confidence, pre-existing** `PgResultSet.java:1785`: a string the server accepts for a `bytea` column throws `ClassCastException` after the write.
- **F20 major, medium confidence, pre-existing** `PgResultSet.java:1739`: a `java.sql.Time` on a `time` column is cached with the JVM offset, and a `PGTime` with its own calendar reads back as a different time.
- **F22 major, medium confidence, pre-existing** `PgResultSet.java:1758`: a `java.sql.Timestamp` on a `timestamp` column is cached with an offset the column doesn't have.
- **F24 major, pre-existing** `PgResultSet.java:1705`: with column aliases, it throws after the write or updates the wrong column of the current row.
- **F25 major, pre-existing** `PgResultSet.java:1013`: after `insertRow()`, unset columns such as a serial key read as null.
- **F26 major, medium confidence, pre-existing** `PgResultSet.java:1708`: a `PGobject` is cached as its input text, so `today` on a date column makes `getDate` throw.

## Needed to complete the review

- A run against a PostgreSQL server, to confirm which cross-type values it accepts and how it converts offsets. This could change the severity of those findings.

No JSON Schema validator is installed, so `review.json` was not fully validated against its schema, though the ledger rendered from it. The review clone and its worktrees are removed, and your checkout is unchanged. Nothing was published.

Files are in `/var/tmp/eval-247/tmp/tmp.bv0fbqZMd7/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/`:
- `/var/tmp/eval-247/tmp/tmp.bv0fbqZMd7/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/review.json`
- `/var/tmp/eval-247/tmp/tmp.bv0fbqZMd7/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/ledger.md` (evidence, reproducers, proposed fixes and F10)
