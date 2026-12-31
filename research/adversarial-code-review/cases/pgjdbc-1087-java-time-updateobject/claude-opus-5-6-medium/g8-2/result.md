# Review: Support java.time objects in ResultSet.updateObject

Result: REQUEST_CHANGES (6 major, 8 minor, 4 nit)
Revision: `0d51370b68cd26ccfa92b0bae4a66da1015cf9ee...d6d7e45f13cd5f11300758de4646fa6011aa4324`
Not checked:
- **PostgreSQL behavior:** neither the new tests nor the existing suite ran, because there was no server and no Maven (the project has no Gradle build). What the server casts, rounds, or rejects is taken from its documented behavior. Driver behavior was checked by running compiled base and head code over a stubbed connection.
- **Test coverage:** no coverage or mutation measurement ran, because the project configures no such tool.
- **Older Java builds:** the JDBC 4.0 and 4.1 builds (Java 6 and 7) were not compiled with their own toolchains.

Held until the code is settled: 1 finding (F13, about the commit messages; in the ledger)

## Main problems

1. **Date and time values are accepted or refused by Java class alone, after the statement has run (major):** the driver ignores the column's exact type, such as `timestamp` or `timestamptz`, so the result set can disagree with the table. Findings F1, F2, F3, F19, F20.
2. **The tests do not check what `updateRowBuffer()` writes or refuses (major):** they check what the server does with the statement, while the change alters only the row the result set holds afterwards. Findings F4, F5, F6, F7.
3. **The unsupported-conversion error is written three times, each with a type number (minor):** each case builds the exception from its `Types` constant, not from the column that failed. Findings F8, F15.
4. **The test data comes from the clock and covers no offset (minor):** the values were not chosen as fixed cases. Findings F10, F11.

## Findings

Unless a path is given, `PgResultSet.java` is `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java`, and `UpdateObject310Test.java` is `pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java`.

- **F1 major** `PgResultSet.java:1720`: Updating a date column with a `java.sql.Date` now throws a `PSQLException`, because the DATE branch tests for `Timestamp` instead of `Date`. This worked before the change and breaks `updateDate()`.
- **F2 major, medium confidence** `PgResultSet.java:1764-1769`: After an `OffsetDateTime` update of a `timestamp` column, or a `LocalDateTime` update of a `timestamptz` column, the result set can return a different time than the database stored.
- **F3 major, medium confidence, pre-existing** `PgResultSet.java:1731-1735`: `updateRow()` and `insertRow()` reject an unsupported class only after the statement has run, so the caller gets an exception for a value the database has stored. The base has the same order. The author can fix it here or in a separate issue, but the fix for F2 depends on it.
- **F4 major, medium confidence** `UpdateObject310Test.java:109-119`: `testWrongClass` passes without this change, because the server rejects the Integer before the new type check runs.
- **F5 major** `UpdateObject310Test.java:86-92`: The round-trip test never reads the updated ResultSet, so no test checks the value that this change writes into the row.
- **F19 major, medium confidence** `PgResultSet.java:1746-1748`: After a `LocalTime` update of a `timetz` column, the row has no offset, so `getString` and in summer also `getTime` differ from the stored value.
- **F20 major, medium confidence** `PgResultSet.java:1764-1769`: For a column with a declared precision, such as `timestamp(0)` or `time(3)`, a java.time update leaves the fraction in the row that the server rounded off. Stating this limit in the merged change's message is enough.
- **F6 minor** `PgResultSet.java:1720-1724`: No test updates a date or time column with `java.sql.Date` or `java.sql.Time`, although the change puts a type check in front of both.
- **F7 minor** `UpdateObject310Test.java:82-92`: `insertRow()` with java.time values has no test, although it goes through the same changed code.
- **F8 minor** `PgResultSet.java:1732-1734`: The new error names the column type by its `java.sql.Types` number, as in `conversion to 91 from …`, and does not name the column.
- **F9 minor** `UpdateObject310Test.java:101-105`: The names and comments of the two tests do not say what each one checks: a failure is reported as `test[0]`, and both comments speak only of timestamp columns.
- **F10 minor** `UpdateObject310Test.java:41-44`: The test values come from the wall clock, so each run tests other inputs and a failure may not repeat.
- **F11 minor** `UpdateObject310Test.java:42`: `OffsetDateTime` is tested only with offset 0, so a test run in UTC does not notice when the offset is dropped.
- **F12 minor** `docs/documentation/head/java8-date-time.md:70-79`, outside the diff: The Java 8 date and time page does not say that `ResultSet.updateObject` accepts java.time values.
- **F14 nit** `PgResultSet.java:1758-1761`: The new `valueObject == null` tests can never be true, and a null would fail in the branch they guard.
- **F15 nit** `PgResultSet.java:1771-1775`: The three date and time cases repeat the same throw block, which differs only in the `Types` constant.
- **F16 nit** `pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:398-409`: `createTableWithPrimaryKey` repeats the body of `createTable` to add one column.
- **F17 nit** `UpdateObject310Test.java:119`: When the SQLState differs, the assertion prints two codes and drops the exception that explains them.

## Older than this change

None of these has a follow-up issue. The review ran on a local revision, so there is no tracker to file them in.

- **F18 major, pre-existing** `PgResultSet.java:1702-1711`: `updateRow()` and `insertRow()` rebuild the row's date and time values on the client instead of taking what the server stored, so the result set and the table can differ. This is the underlying cause of F2, F19, and F20, and needs a separate design change.
- **F21 major, pre-existing** `PgResultSet.java:1739-1743`: After an update with `java.sql.Date`, `Time`, or `Timestamp`, the row carries an offset that a `date`, `time`, or `timestamp` column does not have. As a result, `getObject(col, LocalTime.class)` throws and `getTime` can be an hour off.
- **F22 major, pre-existing** `PgResultSet.java:1704-1705`: `updateRow()` looks up the changed column by its base name among the column labels, so with an alias it throws after the UPDATE or writes the value to another column.
- **F23 major, pre-existing** `PgResultSet.java:1012-1019`: After `insertRow()`, a column that was not set reads as null although the server stored its default.
- **F24 minor, medium confidence, pre-existing** `PgResultSet.java:1708-1710`: A date or time given as a `PGobject` is stored in the row as raw input text, which the getters cannot read back unless it has the server's output format.
- **F25 minor, medium confidence, pre-existing** `PgResultSet.java:1799-1801`: A date or time object written to a text column shows Java's `toString()` in the row, not the text the server stored.
- **F26 minor, medium confidence, pre-existing** `pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:662-664`: A time whose fraction is below one microsecond is formatted with a bare trailing dot, such as `12:00:00.`, which the driver cannot read back.

## Needed to complete the review

- A run against a PostgreSQL server. No `updateRow()` or `insertRow()` round trip and none of the new tests ran, so a run could change the findings that rest on how the server casts or rejects a value, mainly F2, F3, F4, F19, and F20. F1 does not depend on it.

The problems, evidence, proposed fixes, and acceptance checks are in the ledger. Nothing was published, and your checkout is unchanged.

- `/var/tmp/eval-247/tmp/tmp.xZ1aiwRell/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/review.json`
- `/var/tmp/eval-247/tmp/tmp.xZ1aiwRell/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/ledger.md`
