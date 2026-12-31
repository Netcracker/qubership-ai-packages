# Review: Support java.time objects in ResultSet.updateObject

Result: REQUEST_CHANGES (7 major, 12 minor, 2 nit)
Revision: `0d51370b68cd26ccfa92b0bae4a66da1015cf9ee...d6d7e45f13cd5f11300758de4646fa6011aa4324`
Not checked:
- **Database tests:** none ran on any revision, because there is no PostgreSQL server. Whether the new tests pass, and what the server stores or rejects, was not observed.
- **Java 6 and 7 builds:** the changed branches were read but not compiled.
- **Maven build and checkstyle:** not run, because Maven is not installed.

Held until the code is settled: 1 finding (F15, listed below, in the ledger, and counted as a minor above)

**Fix F1 first.** It is a regression in existing behavior, reproduced against base and head without a server, and a one-line change fixes it.

## Main problems

1. **Row buffer value of an updated date or time column** (major): the driver works out the stored value itself, from the value's Java class and after the write, instead of taking it from the server. Findings F1, F2, F3, F18, F19, F20, F21, F25.

   For F3 and F18–F21, the ledger splits the fix in two:
   - **In this change:** reject the `java.time` values whose stored text the driver cannot compute, before the statement is sent.
   - **In a separate change:** read the stored value back with `RETURNING`.

## Findings

`PgResultSet.java` and `TimestampUtils.java` are in `pgjdbc/src/main/java/org/postgresql/jdbc/`. `TestUtil.java` and `jdbc42/UpdateObject310Test.java` are in `pgjdbc/src/test/java/org/postgresql/test/`.

- **F1 major** `PgResultSet.java:1720`: Updating a `date` column with a `java.sql.Date` now always throws, because the `Types.DATE` branch tests for `Timestamp` instead of `Date`. The exception comes after the `UPDATE` or `INSERT` has run.
- **F2 major, medium confidence, pre-existing** `PgResultSet.java:1771`: The type check runs only after the `UPDATE` or `INSERT` has been executed, so a value it rejects can already be stored when the exception is thrown. The base failed at the same point with a `ClassCastException`. The fix belongs with this change, because the early rejections above depend on it.
- **F3 major, medium confidence, split out** `PgResultSet.java:1767`: After an `OffsetDateTime` is written to a `timestamp` column, the result set can return a different `LocalDateTime` than the one stored.
- **F4 major, medium confidence** `UpdateObject310Test.java:113`: `testWrongClass` gets its SQLState from the server, so it passes without this change.
- **F18 major, medium confidence, split out** `PgResultSet.java:1757`: The value of an updated date or time column is decided in the driver at 17 places, and 14 of them can give a wrong value or fail after the write. This is the root cause of the main problem above.
- **F19 major, medium confidence, split out** `PgResultSet.java:1746`: After a `LocalTime` is written to a `time with time zone` column, `getTime` on the result set can return a time an hour away from the stored one.
- **F20 major, medium confidence, split out** `PgResultSet.java:1764`: After a `LocalDateTime` is written to a `timestamptz` column, the result set can return a different instant than the one stored.
- **F21 major, medium confidence, split out** `PgResultSet.java:1757`: After an update of a `timestamp(n)` or `time(n)` column, the result set returns the fraction as written, not as the server rounded it.
- **F5 minor** `UpdateObject310Test.java:87`: `test()` never reads the row that `updateRow()` refreshes, so the values this change formats are not checked.
- **F6 minor** `UpdateObject310Test.java:40`: No test updates a `date` or `time` column with a `java.sql` value, although the change adds a class check in front of those casts.
- **F7 minor** `UpdateObject310Test.java:42`: No test covers an `OffsetDateTime` with a non-UTC offset, or `java.time` values on the insert row.
- **F8 minor** `PgResultSet.java:1732`: The new error gives the column type as a bare number and does not name the column, as in `conversion to 91 from java.time.LocalDateTime not supported`.
- **F9 minor** `TestUtil.java:398`: `createTableWithPrimaryKey` repeats the drop, create, and close steps of `TestUtil.createTable` instead of calling it.
- **F10 minor** `TestUtil.java:393`: The comment on `createTableWithPrimaryKey` does not say that the key column is named `<table>_id`, or that an existing table is dropped.
- **F11 minor** `UpdateObject310Test.java:41`: `test()` takes its inputs from the current clock, so each run tests different values.
- **F12 minor** `UpdateObject310Test.java:38`: The test report shows `test[0]`, which names neither the behavior nor the column type.
- **F13 minor** `UpdateObject310Test.java:101`: Both test comments say `updateObject for timestamp columns`, but the tests also cover `date` and `time` columns, and `testWrongClass` checks a rejected value.
- **F14 minor** `docs/documentation/head/java8-date-time.md:70`: The page does not say that `ResultSet.updateObject` accepts `java.time` values.
- **F15 minor** commit messages, held: None follows the `<type>: <subject>` format that `CONTRIBUTING.md` requires, and none works as the one line for this change.
- **F25 minor, medium confidence** `TimestampUtils.java:662`: A fraction below one microsecond is formatted as `10:00:00.`, which the driver cannot read back from a `timestamp` column's row buffer.
- **F16 nit** `PgResultSet.java:1739`: The `valueObject == null` tests can go, because no null value reaches `updateRowBuffer`.
- **F17 nit** `PgResultSet.java:1750`: The same `throw new PSQLException(...)` block is added three times and differs only in the `Types` constant.

## Older than this change

- **F22 major, medium confidence, pre-existing** `PgResultSet.java:1739`: After a `java.sql.Time` is written to a `time` column, the result set can return a time that is an hour off, and `getObject(..., LocalTime.class)` throws. Follow-up issue: not filed.
- **F23 major, medium confidence, pre-existing** `PgResultSet.java:1708`: After a `PGobject` is written to a date or time column, the row buffer keeps the text that was sent, even where the server stores another value. Follow-up issue: not filed.
- **F24 major, pre-existing** `PgResultSet.java:1704`: When the query gives an updated column an alias, `updateRow()` throws after the `UPDATE`, or writes the new value into another column of the row buffer. Follow-up issue: not filed.

These three do not count toward the result. This is a local review, so there is no tracker to file follow-up issues in, for them or for the separate change above.

## Needed to complete the review

The points below are inferred. Running them against a PostgreSQL server could confirm the findings or change their severity:

- **F2 and F4:** whether the server accepts a `date` or `timestamp` value by assignment cast where the driver then rejects the Java class, and which SQLState it returns for the integer in `testWrongClass`.
- **F3:** how the server converts a `timestamptz` parameter for a `timestamp` column.
- **F18–F25:** which offset the server adds to a time or timestamp without one, how it rounds to a column's precision, and whether it accepts a time ending in a point (`10:00:00.`).

## Files

The checkout is unchanged, and the worktrees created for the review are removed. The ledger has the evidence, proposed fixes and acceptance checks for every finding.

- `/var/tmp/eval-247/tmp/tmp.eK8YufADyP/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/review.json`
- `/var/tmp/eval-247/tmp/tmp.eK8YufADyP/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/ledger.md`
