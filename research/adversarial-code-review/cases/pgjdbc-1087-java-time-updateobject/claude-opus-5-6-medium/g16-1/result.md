# Review: java.time support in `ResultSet.updateObject`

Result: REQUEST_CHANGES (8 major, 7 minor, 1 nit)
Revision: `0d51370b68cd26ccfa92b0bae4a66da1015cf9ee...d6d7e45f13cd5f11300758de4646fa6011aa4324`
Not checked:
- The builds for JDBC 4.1 and older, which strip the `java.time` branches, were read but not compiled or run.
- Updates ran only against PostgreSQL 9.1 on JDK 11, not against newer servers.
- No diff coverage or mutation report exists, because this build has no such tool.

Held until the code is settled: 1 finding (F14, in the ledger)

**Fix F1 first.** It is a regression with a one-line fix: `valueObject instanceof Date` instead of `instanceof Timestamp`. Existing `updateDate()` callers now get an exception, and with autocommit on the row has already been written.

## Main problems

1. **The current row is filled from the Java value, not from what the server stored (major).** `updateRowBuffer()` runs after the UPDATE or INSERT and derives the row from the Java value and its class. It can neither refuse a value in time nor match what the server stored. Findings F2, F3, F7, F16, F17.
   - **In this change:** accept each class only for its matching column type, and check that before the statement runs.
   - **In a separate change:** fill the row from what the server returns.

## Findings

`PgResultSet.java` is in `pgjdbc/src/main/java/org/postgresql/jdbc/`, and `UpdateObject310Test.java` is in `pgjdbc/src/test/java/org/postgresql/test/jdbc42/`.

- **F1 major** `PgResultSet.java:1720`: Updating a `date` column with `java.sql.Date` now always throws, because the `DATE` branch tests for `Timestamp` instead of `Date`.
- **F2 major** `PgResultSet.java:1771`: The new "conversion not supported" exception is thrown after the UPDATE or INSERT has run, so the row changes although the call fails.
- **F3 major, split out** `PgResultSet.java:1767`: After an `OffsetDateTime` updates a `timestamp` column without time zone, the `ResultSet` returns a local time the database does not hold.
- **F5 major** `UpdateObject310Test.java:87`: `test()` never reads the updated row from the same `ResultSet`, so a wrong value from any of the new `java.time` conversions passes.
- **F6 major** `UpdateObject310Test.java:113`: `testWrongClass` passes on the server's own error and never reaches the new `DATATYPE_MISMATCH` branches.
- **F7 major** `PgResultSet.java:1764`: After a `LocalDateTime` update, the `ResultSet` can return a different instant than the database on a `timestamptz` column. On a `timestamp` column, `getString()` returns an offset.
- **F16 major, split out** `PgResultSet.java:1389`: The driver derives the current row's date and time values from the Java value in 11 branches. Ten of them can disagree with what the server stored, or fail after the write.
- **F17 major, split out** `PgResultSet.java:1746`: After a `LocalTime` updates a `timetz` column, the `ResultSet` holds a time without an offset and can return another time than the database.
- **F8 minor** `PgResultSet.java:1732`: The new exception shows the target type as a bare number and does not name the column: `conversion to 91 from java.time.LocalDateTime not supported`.
- **F9 minor** `UpdateObject310Test.java:42`: `OffsetDateTime` is tested only at UTC, so a conversion that drops the offset passes.
- **F10 minor** `UpdateObject310Test.java:41`: The test inputs come from `now()`, so a failure that depends on the value cannot be repeated.
- **F11 minor** `UpdateObject310Test.java:101`: Neither the names nor the comments of the two tests say what they check. A failure shows as `test[0]`, and both comments say "for timestamp columns".
- **F12 minor** `pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:393`: `createTableWithPrimaryKey` repeats `TestUtil.createTable`, which already accepts a primary key in its column list.
- **F13 minor** `docs/documentation/head/java8-date-time.md:70`: The Java 8 date and time page does not mention that `ResultSet.updateObject` accepts `java.time` values.
- **F15 nit** `PgResultSet.java:1739`: The null checks in the three date and time branches cannot be reached, and would lead to a `NullPointerException` if they were.

## Older than this change

These do not affect the result.

- **F4 major, pre-existing** `PgResultSet.java:1764`: A `LocalDateTime` in a daylight-saving gap of the JVM time zone is stored one hour later in a `timestamp` column. Follow-up issue: not filed.
- **F18 major, pre-existing** `PgResultSet.java:1758`: After an update of a column with a declared precision, such as `timestamp(0)`, the `ResultSet` returns the unrounded value. The new `java.time` branches repeat this. Follow-up issue: not filed.
- **F19 major, pre-existing** `PgResultSet.java:1739`: After `updateTime()` on a `time` column, `getObject(i, LocalTime.class)` throws, because the row buffer holds an offset that the column cannot have. Follow-up issue: not filed.
- **F20 major, pre-existing** `PgResultSet.java:1758`: After a `PGTimestamp` update, the `ResultSet` can return another time than the database holds when the session time zone differs from the JVM's. Follow-up issue: not filed.
- **F21 major, pre-existing** `PgResultSet.java:1708`: After a `PGobject` updates a date or time column, the `ResultSet` holds the input text, so a getter can throw although the update succeeded. Follow-up issue: not filed.

This review ran on a local clone, so there is no tracker here to file follow-up issues in for these five or for the separate change that F3, F16 and F17 ask for.

Nothing was published and the checkout is unchanged. The evidence, reproducers, proposed fixes and acceptance checks are in the ledger. Files in `/var/tmp/eval-247/tmp/tmp.5WwEIiyDI8/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/`:
- review.json
- ledger.md
