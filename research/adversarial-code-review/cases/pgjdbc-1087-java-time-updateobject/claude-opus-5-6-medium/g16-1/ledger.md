# Review ledger: java.time support in ResultSet.updateObject

/var/tmp/eval-247/tmp/tmp.5WwEIiyDI8/repo · revision d6d7e45f13cd5f11300758de4646fa6011aa4324

Result: REQUEST_CHANGES (8 major, 7 minor, 1 nit)
Axes run: correctness (single, profile medium, not read: 0 of 50 lines, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium, no coverage or mutation report to name unchecked lines, not read: 0 of 198 lines, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium, not read: 0 of 50 lines, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium, not read: 0 of 50 lines, shards/unread.md), simplicity (group-2, profile medium, not read: 0 of 50 lines, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), family-sweep (swept D1 (current row after a date or time update), root-cause finding F16); skipped: security (the change touches no trust boundary, secret, or dependency), reliability (no timeout, retry, limit, or replaced mechanism changed), concurrency-lifecycle (no thread, lock, shared state, or resource ownership changed), formats (no format a person writes by hand changed), helm-charts (no Helm chart changed), agent-instructions (no agent instruction or decision record changed), measurements (no diff coverage or mutation tool is available to the Maven build); failed: none
Not checked: The builds for JDBC 4.1 and older, which strip the java.time branches, were read but not compiled or run, because only a JDK 11 build was used; The date and time updates ran only against PostgreSQL 9.1, not against newer servers; No diff coverage or mutation report exists for the changed lines, because this build has no such tool

## Class C1: The current row is filled from the Java value, not from what the server stored

Root cause: F16: `updateRowBuffer()` runs after the UPDATE or INSERT and derives the current row from the Java value and its class, so it can neither refuse a value in time nor match what the server stored.

### F2 major: The new "conversion not supported" exception is thrown after the UPDATE or INSERT has run, so the row changes although the call fails (correctness, least-surprise, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1771-1775` · Confidence: high

- Problem: This happens for every value that the server converts and the class checks omit, such as a `LocalDate` for a `timestamp` column. A caller that sees `DATATYPE_MISMATCH` takes the update as refused, but in autocommit mode it is committed. All three new checks are affected.
- Evidence:
  - fact: `updateRow()` runs `updateStatement.executeUpdate();` at pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1389 and `updateRowBuffer();` at line 1393. `insertRow()` has the same order at lines 1001 and 1013.
  - fact: Run at the head (PostgreSQL 9.1, JDK 11, JVM and session time zone Europe/Berlin, autocommit on), through `updateRow()` and `insertRow()`: `LocalDate` and `java.sql.Date` to `timestamp`, `LocalDate` to `timestamptz`, `LocalDateTime` and `OffsetDateTime` to `date`, and `LocalDateTime` to `time` each throw SQLState 42804, and a new query returns the converted value. So do `java.sql.Timestamp` and `OffsetDateTime` to `time` and `timetz`, and, with the connection property `stringtype=unspecified`, a `String` to all five date and time types.
  - fact: At the base revision the same inputs also stored the value, and then failed with `ClassCastException`. The change replaces that with an error that says the conversion is not supported.
  - fact: A column that the query renames fails after the write too, without a class check: with `select id, c as x from t`, `updateObject(2, ...)` and `updateRow()` throw `The column name c was not found in this ResultSet.` from `findColumn(entry.getKey())` at pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1705, and the table holds the new value. The base revision does the same, for any column type.
  - fact: Trial change: a check of the pairs below, called before both statements, with F1's suggestion and the text for `timestamp` from F7. Every refused call left the table unchanged, and `UpdateableResultTest` and `UpdateObject310Test` passed (23 tests).
- Reproducer:

  ```java
  // create table t (id int primary key, ts timestamp); insert into t values (1, null); autocommit on
  rs.updateObject("ts", LocalDate.of(2018, 1, 26));
  rs.updateRow();
  // current:  PSQLException: conversion to 93 from java.time.LocalDate not supported,
  //           but the table holds 2018-01-26 00:00:00
  // expected: an exception and an unchanged row, or a successful update
  ```

- Proposed solution: Check each pending value before `executeUpdate()`, in both `updateRow()` and `insertRow()`, by the column's PostgreSQL type and the value's class, and refuse every pair the row buffer cannot represent, so that nothing is written. `getSQLType()` is not enough, because it returns `Types.TIMESTAMP` for both `timestamp` and `timestamptz`, and `Types.TIME` for both `time` and `timetz`; the field's OID tells them apart. The pairs to accept:
  
  - `date`: `java.sql.Date`, `LocalDate`
  - `time`: `java.sql.Time`, `LocalTime`
  - `timetz`: `java.sql.Time`
  - `timestamp`: `java.sql.Timestamp`, `LocalDateTime`
  - `timestamptz`: `java.sql.Timestamp`, `OffsetDateTime`
  
  A `PGobject`, which also carries null, passes as before. Calling `updateRowBuffer()` earlier is not enough: `insertRow()` knows a generated `oid` only after the INSERT, and a failed statement must leave `rowBuffer` as it was.
- Retest: With autocommit on, through `updateRow()` and through `insertRow()`: a `LocalDate` for a `timestamp` column and a `LocalDateTime` for a `date` column each either succeed, with the result set returning what a new query returns, or throw and leave the table unchanged.

### F3 major: After an `OffsetDateTime` updates a `timestamp` column without time zone, the `ResultSet` returns a local time the database does not hold (correctness, result-fidelity, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1767-1769` · Confidence: high

- Problem: This happens without an error when the value's offset differs from the session time zone's. The server converts the value to the session time zone, while the row buffer keeps the original local time.
- Evidence:
  - fact: Run at the head (PostgreSQL 9.1, JDK 11, JVM and session time zone Europe/Berlin, autocommit on) on a `timestamp` column: after `updateRow()` with 2018-01-26T12:00+09:00, `getObject(2, LocalDateTime.class)` returns 2018-01-26T12:00 and a new query returns 2018-01-26 04:00:00. After `insertRow()` with 2018-01-26T12:00-05:30 they return 12:00 and 18:30.
  - fact: At the base revision the same calls stored the same value and then threw `ClassCastException`, so the change replaces an error with a wrong value.
  - fact: docs/documentation/head/java8-date-time.md lists `OffsetDateTime` only for `TIMESTAMP WITH TIMEZONE`. `case Types.TIMESTAMP:` at pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1757 serves both column types; on a `timestamptz` column the result set returns the right instant.
  - fact: With session time zone UTC, `getTimestamp(2)` is wrong as well: after 2018-01-26T12:00:00.5+09:00 it returns 04:00:00.5, and a new query returns 03:00:00.5.
  - fact: The wrong value can reach the next statement. With session time zone UTC and the `timestamp` column as the primary key, `updateRow()` with 2018-01-26T12:00+09:00, then `updateInt(2, 7)` and `updateRow()`: the second call returns normally and the result set shows 7, while the table still holds 0, because the WHERE clause uses the wrong key.
  - fact: On a `timestamptz` column only the text differs: `getString(2)` returns `2018-01-26 12:00:00.5+09`, and a new query returns `2018-01-26 04:00:00.5+01`, the same instant.
- Reproducer:

  ```java
  // session time zone Europe/Berlin; column ts is timestamp without time zone
  rs.updateObject("ts", OffsetDateTime.parse("2018-01-26T12:00:00+09:00"));
  rs.updateRow();
  rs.getObject("ts", LocalDateTime.class);
  // current:  2018-01-26T12:00, while the table holds 2018-01-26 04:00:00
  // expected: 2018-01-26T04:00, or an exception
  ```

- Proposed solution: In this change: refuse an `OffsetDateTime` for a `timestamp` column before the statement runs (F2), and keep the branch for `timestamptz`, where the instant is right.
  
  Separate change: fill the current row in `updateRow()` and `insertRow()` from the row the server returns, for example through a `RETURNING` clause, instead of formatting the Java value (F16).
- Retest: With session time zone Europe/Berlin and a `timestamp` column, `updateRow()` with 2018-01-26T12:00+09:00 and `insertRow()` with 2018-01-26T12:00-05:30 each either throw, or leave the result set returning the `LocalDateTime` that a new query returns.
- Introduced by: d6d7e45f13cd5f11300758de4646fa6011aa4324
- Disposition: split_out
- Follow-up: not filed

### F7 major: After a `LocalDateTime` update, the `ResultSet` can return another instant than the database on a `timestamptz` column, and an offset from `getString()` on a `timestamp` column (comments, result-fidelity, correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1764-1766` · Confidence: high

- Problem: On `timestamptz` this happens without an error when the session time zone differs from the JVM's. On `timestamp` the extra offset is always there, and it changes with the JVM time zone.
- Evidence:
  - fact: Run at the head (PostgreSQL 9.1, JDK 11, JVM time zone Europe/Berlin, session time zone UTC), `LocalDateTime` 2018-01-26T10:00:00.123456 on `timestamptz`, `updateRow()` and `insertRow()`: `getTimestamp(2)` returns 10:00:00.123456, and a new query returns 11:00:00.123456. `PgPreparedStatement.setTimestamp(int, LocalDateTime)` binds `Oid.TIMESTAMP`, so the server ignores the offset in the text and uses the session time zone, while the row buffer keeps the offset.
  - fact: With that `timestamptz` column as the primary key, a second `updateRow()` on the same row changes nothing in the table and reports no error.
  - fact: Run at the head (PostgreSQL 9.1, JDK 11, JVM and session time zone Europe/Berlin, autocommit on): after `updateObject(2, LocalDateTime.of(2018, 1, 26, 10, 0))`, `getString(2)` returns `2018-01-26 10:00:00+01` and a new query returns `2018-01-26 10:00:00`, for `updateRow()` and `insertRow()`. With JVM time zone UTC the offset is `+00`.
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:766-767, on the method called here: `Formats {@link LocalDateTime} to be sent to the backend, thus it adds time zone.` / `Do not use this method in {@link java.sql.ResultSet#getString(int)}`.
  - fact: At the base revision these calls stored the value and then threw `ClassCastException`. The `java.sql.Timestamp` branch already returned such an offset from `getString()` there (F19).
- Reproducer:

  ```java
  // JVM time zone Europe/Berlin; column tz is timestamptz, column ts is timestamp
  stmt.execute("set time zone 'UTC'");
  rs.updateObject("tz", LocalDateTime.of(2018, 1, 26, 10, 0));
  rs.updateObject("ts", LocalDateTime.of(2018, 1, 26, 10, 0));
  rs.updateRow();
  rs.getTimestamp("tz");
  // current:  2018-01-26 10:00:00.0, while a new query returns 2018-01-26 11:00:00.0
  // expected: the same value as a new query, or updateRow() refuses the value
  rs.getString("ts");
  // current:  2018-01-26 10:00:00+01
  // expected: 2018-01-26 10:00:00
  ```

- Proposed solution: For `timestamptz`, refuse a `LocalDateTime` before the statement runs (F2); the documentation lists the class only for `TIMESTAMP [ WITHOUT TIMEZONE ]`. For `timestamp`, put the local time that `setObject` sends into the row buffer without its offset. Taking the offset out of `TimestampUtils.toString(LocalDateTime)` itself would also change the parameter that `setObject` binds, which is F4.
- Retest: After a `LocalDateTime` is written to a `timestamp` column with `updateRow()` and with `insertRow()`, `getString()` on the same result set equals `getString()` from a new query, with fractional seconds and without. With JVM time zone Europe/Berlin and session time zone UTC, a `LocalDateTime` for a `timestamptz` column either makes the call throw, or leaves `getTimestamp()` and `getObject(i, OffsetDateTime.class)` equal to those of a new query.

### F16 major: The driver derives the current row's date and time values from the Java value in 11 branches, and 10 of them can disagree with what the server stored or fail after the write (architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1389-1397` (outside the diff) · Confidence: high

- Problem: The stored value also depends on the column type, its precision, the session time zone, and the type each value was bound as. The branches cannot see all of these, so each class added to them can bring another wrong value.
- Evidence:
  - fact: The branches are in `updateRowBuffer()`, pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1708-1775. The class checks among them run after `executeUpdate()`: lines 1389 and 1393 for `updateRow()`, lines 1001 and 1013 for `insertRow()`.
  - fact: Run at the head (PostgreSQL 9.1, JDK 11, JVM time zone Europe/Berlin): inputs that go wrong include `LocalDate` on `timestamp` (throws after the write), `OffsetDateTime` on `timestamp`, `LocalTime` on `timetz`, and `LocalDateTime` on `timestamptz` with session time zone UTC (each returns something other than a new query does).
  - fact: The base revision already formats the `java.sql` classes and `PGobject` this way and gives the wrong values of F18 to F21. For the `java.time` classes it stored the value and then threw `ClassCastException`; the head returns a wrong value instead for the last three inputs above.
  - fact: Trial of the separate change: with `RETURNING` and the base column names of the result set on both statements, and the returned row as `rowBuffer`, 32 pairs of value and column type, each through `updateRow()` and `insertRow()`, gave the same `getString()` and typed getters as a new query, and none threw after the write. `UpdateableResultTest` and `UpdateObject310Test` passed (23 tests).
  - fact: The same trial broke two updates that succeed at the head. `select id, n, n*2 as d from t` has a column without a base name, and `updateRow()` failed with `zero-length delimited identifier`. On a table with an `ON UPDATE DO INSTEAD` rule it failed with `cannot perform UPDATE RETURNING on relation "t"`.
  - fact: A trial of the narrowing below, with the check of F2, took 27 added lines in PgResultSet.java, and the same 23 tests passed.
- Proposed solution: In this change: accept a `java.time` class only for the column type that docs/documentation/head/java8-date-time.md lists for it, by the check of F2, so that `OffsetDateTime` on `timestamp`, `LocalTime` on `timetz`, and `LocalDateTime` on `timestamptz` no longer reach these branches. The `java.sql` classes keep their column types.
  
  Separate change: fill the current row in `updateRow()` and `insertRow()` from the row the server returns, for example through a `RETURNING` clause, instead of formatting the Java value. It changes how every updated column gets its value, not only dates and times, so it has to decide what happens to a column without a base column, a table whose rule allows no `RETURNING`, and a statement that returns no row. A value is then accepted when `setObject` and the server accept it, and the class checks go away.
  
  Sites, all in pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java unless named:
  - wrong: 1708 (`PGobject`), 1720 (`DATE`, `java.sql` classes), 1731 (`DATE`, other classes), 1739 (`java.sql.Time`), 1746 (`LocalTime`), 1750 (`TIME`, other classes), 1758 (`java.sql.Timestamp`), 1764 (`LocalDateTime`), 1767 (`OffsetDateTime`), 1771 (`TIMESTAMP`, other classes)
  - wrong, order of write and check: 1389 (`updateRow`), 1001 (`insertRow`)
  - right: 1727 (`LocalDate` on `date`), 1243 (`updateNull`), 1308 (`refreshRow`), pgjdbc/src/main/java/org/postgresql/jdbc/PgPreparedStatement.java:905 (`setObject`, refuses a class before the write)
- Retest: With JVM time zone Europe/Berlin and session time zone UTC, through `updateRow()` and `insertRow()`: `OffsetDateTime` on `timestamp`, `LocalTime` on `timetz`, and `LocalDateTime` on `timestamptz` each make the call throw, or leave `getString()` and the typed getters equal to those of a new query. `LocalDate` on `date`, `LocalTime` on `time`, `LocalDateTime` on `timestamp`, and `OffsetDateTime` on `timestamptz` succeed, and the getter for the same class returns what a new query returns.
- Disposition: split_out
- Follow-up: not filed

### F17 major: After a `LocalTime` updates a `timetz` column, the `ResultSet` holds a time without an offset and can return another time than the database (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1746-1748` · Confidence: high

- Problem: `getString()` always lacks the offset. When the session time zone differs from the JVM's, `getTime()` also returns a different instant, without an error.
- Evidence:
  - fact: Run at the head (PostgreSQL 9.1, JDK 11, JVM time zone Europe/Berlin), `updateObject(2, LocalTime.of(10, 0, 0, 123456000))` and `updateRow()` on a `timetz` column. Session time zone Europe/Berlin: `getString(2)` returns `10:00:00.123456`, a new query returns `10:00:00.123456+01`; `insertRow()` gives the same. Session time zone UTC: `getTime(2)` returns 10:00:00, a new query returns 11:00:00.
  - fact: `{"timetz", Oid.TIMETZ, Types.TIME, "java.sql.Time", Oid.TIMETZ_ARRAY},` at pgjdbc/src/main/java/org/postgresql/jdbc/TypeInfoCache.java:86: `case Types.TIME:` serves both `time` and `timetz`. On a `time` column without a precision the same branch returned the stored value.
  - fact: At the base revision the same calls stored the value and then threw `ClassCastException`, so the change replaces an error with a wrong value. docs/documentation/head/java8-date-time.md lists `LocalTime` only for `TIME [ WITHOUT TIMEZONE ]`.
- Reproducer:

  ```java
  // JVM time zone Europe/Berlin; column c is time with time zone
  stmt.execute("set time zone 'UTC'");
  rs.updateObject("c", LocalTime.of(10, 0));
  rs.updateRow();
  rs.getTime("c");
  // current:  10:00:00, while a new query returns 11:00:00
  // expected: the same value as a new query
  ```

- Proposed solution: In this change: refuse a `LocalTime` for a `timetz` column before the statement runs (F2), and keep the branch for `time`.
  
  Separate change: fill the current row in `updateRow()` and `insertRow()` from the row the server returns, for example through a `RETURNING` clause, instead of formatting the Java value (F16).
- Retest: With JVM time zone Europe/Berlin and session time zone UTC, a `LocalTime` of 10:00 written to a `timetz` column with `updateRow()` and with `insertRow()` either makes the call throw, or leaves `getTime()` and `getString()` equal to those of a new query. The same holds for `LocalTime.MAX`.
- Disposition: split_out
- Follow-up: not filed

## Findings without a class

### F1 major: Updating a `date` column with `java.sql.Date` now always throws, because the `DATE` branch tests for `Timestamp` instead of `Date` (compatibility, correctness, intent-scope, tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720` · Confidence: high

- Problem: `updateDate()` and `updateObject()` with a `java.sql.Date` worked before this change, through both `updateRow()` and `insertRow()`. The exception comes after the statement has run, so with autocommit on the row is already written when the caller sees the failure.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720 reads `if (valueObject == null || valueObject instanceof Timestamp) {` and guards the cast `(Date) valueObject` at line 1724, where `Date` is `java.sql.Date`. The base revision cast to `Date` without a check.
  - fact: Run (PostgreSQL 9.1, JDK 11, JVM and session time zone Europe/Berlin, autocommit on): `updateDate(2, Date.valueOf("2018-01-26"))` with `updateRow()` and with `insertRow()`. Base revision: both succeed. Head: both throw `conversion to 91 from java.sql.Date not supported`, and a new query returns 2018-01-26.
  - fact: A `java.sql.Timestamp`, the class the condition admits, fails the cast with `ClassCastException`, at the base revision and at the head. With `instanceof Date` on line 1720 the `java.sql.Date` cases succeed, and a `Timestamp` gets the intended `PSQLException`.
  - fact: No test under pgjdbc/src/test/java calls `updateDate` or `updateTime`, so the suite stays green.
  - fact: With the suggestion applied, `getString(2)` after `updateDate` returns `2018-01-26 +01`, as at the base revision, and a new query returns `2018-01-26`. The suggestion restores the earlier behavior, and F19 covers the extra offset.
- Reproducer:

  ```java
  // create table t (id int primary key, d date); insert into t values (1, null);
  Statement s = con.createStatement(ResultSet.TYPE_SCROLL_SENSITIVE, ResultSet.CONCUR_UPDATABLE);
  ResultSet rs = s.executeQuery("select id, d from t");
  rs.next();
  rs.updateDate(2, java.sql.Date.valueOf("2018-01-26"));
  rs.updateRow();
  // current:  PSQLException: conversion to 91 from java.sql.Date not supported
  // expected: no exception, and rs.getDate(2) returns 2018-01-26
  ```

- Suggestion:

  ```java
              if (valueObject == null || valueObject instanceof Date) {
  ```

- Retest: A test sets a `date` column with `updateDate` and with `updateObject(int, java.sql.Date)`, each through `updateRow()` and through `insertRow()`: no call throws, and `getDate` returns the date from the same result set and from a new query. It fails at the reviewed head. `updateObject` with a `java.sql.Timestamp` on a `date` column raises no `ClassCastException`.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

### F5 major: `test()` never reads the updated row from the same `ResultSet`, so a wrong value from any of the new `java.time` conversions passes (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:87` · Confidence: high

- Problem: `updateRow()` sends the value to the server through `setObject` before `updateRowBuffer()` runs. The test closes the result set and queries the table again, so it checks the value `setObject` sent and not the one the change computes.
- Evidence:
  - fact: With all four new `getTimestampUtils().toString((...) valueObject)` calls in `updateRowBuffer()` replaced by the literal `"garbage"`, `mvn -q test -pl pgjdbc -DfailIfNoTests=false -Dtest=UpdateObject310Test` still passes, 8 of 8.
  - fact: With the suggested assertion added, all four cases pass at the head and fail with the `"garbage"` replacement.
  - fact: With `PgResultSet.java` from the base revision, `test` fails for all four cases with an error, so it does detect the old exception.
- Suggestion:

  ```java
        rs.updateRow();
        assertEquals("current row after updateRow()", newValue, rs.getObject(2, newValue.getClass()));
  ```

- Retest: With any one of the four new conversions returning a wrong string, a test that reads the column from the same `ResultSet` after `updateRow()` fails for that type.

### F6 major: `testWrongClass` passes on the server's own error and never reaches the new `DATATYPE_MISMATCH` branches (tests, least-surprise)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:113-119` · Confidence: high

- Problem: The server rejects the integer `23` with the same SQLState, 42804, before `updateRowBuffer()` runs. The three new `else` branches have no test.
- Evidence:
  - fact: `updateObject(2, 23)` followed by `updateRow()` on a `date`, `time`, or `timestamp` column fails with a server error, such as `ERROR: column "v" is of type date but expression is of type integer`, SQLState 42804, at the base revision and at the head.
  - fact: With `PgResultSet.java` from the base revision, `testWrongClass` passes for all four cases. At the head it also passes with `PSQLState.DATATYPE_MISMATCH` in the three new branches changed to `UNEXPECTED_ERROR`.
  - fact: With the values and assertions of the example, the test passes at the head, and fails for all four cases both with the base revision's `PgResultSet.java` and with the changed SQLState.
- Reproducer:

  ```java
  // wrongValue: LocalDateTime for date_column and time_without_time_zone_column,
  //             LocalDate for the two timestamp columns
  rs.updateObject(2, wrongValue);
  try {
    rs.updateRow();
    fail("updateRow() accepted " + wrongValue.getClass().getName());
  } catch (PSQLException e) {
    assertNull(e.getMessage(), e.getServerErrorMessage()); // with 23: the server's error, not null
    assertEquals(e.getMessage(), PSQLState.DATATYPE_MISMATCH.getState(), e.getSQLState());
  }
  ```

- Proposed solution: Use a value that the server accepts for the column and the driver refuses, and assert that the driver raised the error.
- Retest: A wrong-class test for each of the `DATE`, `TIME`, and `TIMESTAMP` branches fails with the base revision's `PgResultSet.java`, and fails when the SQLState in that branch is changed.

### F8 minor: The new exception shows the target type as a bare number and does not name the column: `conversion to 91 from java.time.LocalDateTime not supported` (naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1732-1734` · Confidence: high

- Problem: `updateRow()` writes every changed column at once, so a user can tell neither which column failed nor that 91, 92, and 93 are the `java.sql.Types` codes for DATE, TIME, and TIMESTAMP. All three new `throw` statements have this problem.
- Evidence:
  - fact: Rendered at the head: `conversion to 91 from java.time.LocalDateTime not supported` for a `date` column, `conversion to 92 from java.time.LocalDateTime not supported` for a `time` column, and `conversion to 93 from java.time.LocalDate not supported` for a `timestamp` column.
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1733, 1752, and 1773 pass `Types.DATE`, `Types.TIME`, and `Types.TIMESTAMP`, which are `int` constants, as `{0}`.
  - fact: For the same mistake in `setObject`, the driver names the type in words: `Cannot cast an instance of {0} to type {1}` (pgjdbc/src/main/java/org/postgresql/jdbc/PgPreparedStatement.java:619).
- Proposed solution: Name the column, its PostgreSQL type, and the accepted classes in all three messages. For a `LocalDateTime` on a `date` column `d` the user would see:
  
  `Cannot update column "d" of type date with an instance of java.time.LocalDateTime; expected java.sql.Date or java.time.LocalDate.`
  
  A build for JDBC 4.0 or 4.1 has to leave out the `java.time` class. The text is true only once the check runs before the statement (F2); until then the column has already been updated.
- Retest: The exception for an unsupported class on a `date`, a `time`, and a `timestamp` column names the column and its type in words, contains no `java.sql.Types` number, and does not say that the column was left unchanged when it was written.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

### F9 minor: `OffsetDateTime` is tested only at UTC, so a conversion that drops the offset passes (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:42` · Confidence: high

- Problem: The offset is what distinguishes this conversion from the one for `LocalDateTime`.
- Evidence:
  - fact: The only case normalizes the value: `OffsetDateTime.now().withOffsetSameInstant(ZoneOffset.UTC)`.
  - fact: With the new branch changed to format `((OffsetDateTime) valueObject).withOffsetSameLocal(ZoneOffset.UTC)`, `UpdateObject310Test` passes 8 of 8, even with an added assertion on the current row after `updateRow()`.
  - fact: The code is right for this column type: at the head, 2018-01-26T12:00+09:00 in a `timestamptz` column reads back from the current row and from the table as the same instant, 03:00Z.
- Proposed solution: Add a `timestamptz` case with an offset other than UTC. Compare instants, since `getObject` returns the value at UTC, and check the current row after `updateRow()` as well as the stored value.
- Retest: A test writes an `OffsetDateTime` with a non-UTC offset to a `timestamptz` column and finds the same instant in the current row and in the table. It fails when the conversion in `updateRowBuffer()` drops the offset.
- Introduced by: d6d7e45f13cd5f11300758de4646fa6011aa4324

### F10 minor: The test inputs come from `now()`, so a failure that depends on the value cannot be repeated (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41-44` · Confidence: high

- Problem: Whether the microsecond digits are exercised depends on the resolution of the machine's clock.
- Evidence:
  - fact: All four cases call `now()`; three of them truncate to `ChronoUnit.MICROS`.
  - inference: On Java 8 the system clock behind `now()` has millisecond resolution, so the last three microsecond digits would always be zero there.
  - fact: `SetObject310Test` in the same package uses literals, such as `LocalTime.parse("16:21:51.123456")`.
- Proposed solution: Use literals, with six fractional digits where the type has them, such as `LocalDateTime.parse("2017-05-06T07:08:09.123456")`.
- Retest: No case reads the clock, and the `LocalDateTime`, `OffsetDateTime`, and `LocalTime` inputs have six fractional digits, the last of them not zero.

### F11 minor: Neither the names nor the comments of the two tests say what they check: a failure shows as `test[0]` or `testWrongClass[2]`, and both comments say "for timestamp columns" (tests, comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:101-105` · Confidence: high

- Problem: The reader of a failed build has to open the file and count the cases to find the type. The comments mislead there, since the cases also cover `date` and `time` columns and `testWrongClass` checks a refusal.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:75 and 102 hold the same text: `Test the behavior of updateObject for timestamp columns.`
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:38 is `@Parameterized.Parameters` without a `name`, and the cases at lines 41-44 include `date_column` and `time_without_time_zone_column`.
  - fact: Surefire output of a failing run: `test[0](org.postgresql.test.jdbc42.UpdateObject310Test)`.
  - fact: Other parameterized tests of the project name their cases, such as `@Parameterized.Parameters(name = "stringType = {0}")` in `StringTypeParameterTest`.
- Proposed solution: Name the cases by column with `@Parameterized.Parameters(name = "{1}")`, give the methods names that state the outcome, such as `updateRowStoresJavaTimeValue` and `updateRowRefusesOtherClass`, and delete both comments.
- Retest: The report of a failing case shows the column or the type, the name or comment of each test states its outcome, and no comment limits the tests to timestamp columns.

### F12 minor: `createTableWithPrimaryKey` repeats `TestUtil.createTable`, which already accepts a primary key in its column list (architecture, simplicity, tests, naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:393-410` · Confidence: high

- Problem: The shared test utility gains a second copy of the drop-and-create code for one caller, and its comment does not say that the table gets a `<table>_id` column, which that caller has to select.
- Evidence:
  - fact: The body differs from `createTable(Connection, String, String, boolean)` only in the `<table>_id SERIAL PRIMARY KEY` prefix and the missing `WITH OIDS` option. `UpdateObject310Test.setUp` is the only caller.
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:40 creates its updatable table with the existing helper: `TestUtil.createTable(con, "stream", "id int primary key, asi text, chr text, bin bytea");`.
  - fact: With `setUp` calling `createTable` and `table1_id serial primary key, ` at the start of the column list, `UpdateObject310Test` passes 8 of 8.
- Proposed solution: Remove the helper and call `TestUtil.createTable(con, "table1", "table1_id serial primary key, ...")` in `UpdateObject310Test.setUp`.
- Retest: The drop-and-create code for a permanent table exists once in `TestUtil`, and `UpdateObject310Test` still passes with a primary key on its table.
- Introduced by: 51e4b6b5f409f9899dee4aba80f5d96e9bea44de

### F13 minor: The Java 8 date and time page does not mention that `ResultSet.updateObject` accepts java.time values (docs-pages, change-reach)

`docs/documentation/head/java8-date-time.md:70-79` (outside the diff) · Confidence: high

- Problem: The page shows only `PreparedStatement.setObject` for writing, so a reader with an updatable result set cannot tell that these classes work there.
- Evidence:
  - fact: The writing example uses only `st.setObject(1, localDate);` (docs/documentation/head/java8-date-time.md:76), and `updateObject` does not occur anywhere under docs/.
- Proposed solution: Say after the writing example that `ResultSet.updateObject` on an updatable result set accepts the same classes, for the column types in the table on that page.
- Retest: docs/documentation/head/java8-date-time.md names `ResultSet.updateObject` as a way to write java.time values, and what it says about column types matches the code.

### F15 nit: The null checks in the three date and time branches cannot be reached, and would lead to a `NullPointerException` if they were (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1739-1743` · Confidence: high

- Problem: They tell a reader that a null value is handled here, which it is not.
- Evidence:
  - fact: `updateValue()` sends a null to `updateNull()`, which stores a `NullObject` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1243), and `updateRowBuffer()` handles that earlier as a `PGobject`. At the head `updateObject(2, null)` stores NULL in `date`, `time`, and `timestamp` columns.
  - fact: The branch passes the value to `TimestampUtils.toString(Calendar, Time)`, which calls `cal.setTime(x)` without a null check; the `Date` overload calls `x.getTime()` first.
- Proposed solution: Drop `valueObject == null ||` from the conditions at lines 1720, 1739, and 1758.
- Retest: None of the three conditions sends a null to `TimestampUtils.toString`, and `updateObject(column, null)` followed by `updateRow()` still stores NULL in `date`, `time`, and `timestamp` columns.

## Held until the code is settled

### F14 minor: The 11 commits are work-in-progress steps; squash them into one commit with a `feat:` subject that names the user-visible change (change-description)

no line · Confidence: high

- Problem: The subjects describe the route and none has a body, so the history, from which the release notes list commits, does not say which classes `updateObject` accepts, or that an unsupported class raises `PSQLException` with SQLState 42804 instead of `ClassCastException`.
- Evidence:
  - fact: Commit 66a1c3d: `started to add support for java.time objects to updateObject function`; ee6eabe: `fiddled with the order of the importstatements until checkstyle became happy`; 34f7ebf: `fixed checkstyle again`.
  - fact: CONTRIBUTING.md, "Commit Message Format": `Each commit message consists of a **header**, a **body** and a **footer**.`, with the header `<type>: <subject>`, and `use the imperative, present tense`.
  - fact: release_notes.sh builds "Commits by author" from `git shortlog` over the commit subjects.
- Proposed solution: Use a subject such as `feat: support java.time types in ResultSet.updateObject`. In the body, list the accepted pairs of class and column type and the exception for the others, as they stand once the code is settled.
- Retest: The change lands as one commit, or as commits that each stand alone, with a `<type>: <subject>` header that names `updateObject` and java.time, and a body that states the accepted classes and the error for the others.

## Older than this change

### F4 major, pre-existing: A `LocalDateTime` that falls in a daylight-saving gap of the JVM time zone is stored one hour later in a `timestamp` column (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1764-1766` · Confidence: high

- Problem: A `timestamp` without time zone can hold any local time, but the driver resolves the value in the JVM's default time zone first. The value is changed without an error.
- Evidence:
  - fact: Run at the head (PostgreSQL 9.1, JDK 11, JVM and session time zone Europe/Berlin, autocommit on): `updateObject` with 2018-03-25T02:30 stores 03:30, and `insertRow()` with 02:00 stores 03:00. The same result set and a new query agree on the shifted value.
  - fact: The stored value comes from older code. At the base revision `PreparedStatement.setObject(1, LocalDateTime.of(2018, 3, 25, 2, 30))` stores 2018-03-25 03:30:00 too, and `updateObject` stored the same value before its `ClassCastException`.
  - fact: `TimestampUtils.toString(LocalDateTime)` does `localDateTime.atZone(getDefaultTz().toZoneId())`, and `PgPreparedStatement.setTimestamp(int, LocalDateTime)` binds the result with `Oid.TIMESTAMP`.
  - fact: `SetObject310Test.testSetLocalDateTime` expects the shift: it computes the expected text with `localDateTime.atZone(zone)` and includes 2000-03-26T02:00:00 in Europe/Moscow.
  - fact: With `toString(LocalDateTime)` changed to format the local fields without a zone, both inputs are stored and read back unchanged from a `timestamp` column, and `SetObject310Test.testSetLocalDateTime` fails on its 2000-03-26T02:00 case.
- Reproducer:

  ```java
  TimeZone.setDefault(TimeZone.getTimeZone("Europe/Berlin")); // before connecting
  // column ts is timestamp without time zone
  rs.updateObject("ts", LocalDateTime.of(2018, 3, 25, 2, 30));
  rs.updateRow();
  rs.getObject("ts", LocalDateTime.class);
  // current:  2018-03-25T03:30
  // expected: 2018-03-25T02:30
  ```

- Proposed solution: In a change of its own, format a `LocalDateTime` for a `timestamp` column from its own fields, both in the parameter that `setObject` binds and in the row buffer. Changing only the row buffer would make the result set disagree with the table. The text for a `timestamptz` column in the row buffer still needs the zone. The maintainers have to agree to drop the shift that `SetObject310Test` expects, and update that test.
- Retest: With the JVM time zone Europe/Berlin, `updateRow()` with 2018-03-25T02:30, `insertRow()` with 2018-03-25T02:00, and `PreparedStatement.setObject` with 2018-03-25T02:30 on a `timestamp` column all read back unchanged from a new query, and the result set agrees.
- Disposition: follow_up
- Follow-up: not filed

### F18 major, pre-existing: After an update of a column with a declared precision, such as `timestamp(0)`, the `ResultSet` returns the unrounded value (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1758-1761` · Confidence: high

- Problem: The server rounds the value to the column's precision, and the row buffer keeps the fraction. `java.sql.Timestamp` has always been affected; the new `LocalTime`, `LocalDateTime`, and `OffsetDateTime` branches follow it.
- Evidence:
  - fact: Run (PostgreSQL 9.1, JDK 11, JVM time zone Europe/Berlin, same session time zone), `java.sql.Timestamp` 2018-01-26 10:00:00.6 to `timestamp(0)`, `updateRow()` and `insertRow()`: at the base revision and at the head, `getTimestamp(2)` returns 10:00:00.6, and a new query returns 10:00:01.
  - fact: At the head, `LocalDateTime` to `timestamp(0)`, `OffsetDateTime` to `timestamptz(0)`, and `LocalTime` to `time(0)` differ in the same way. At the base revision these calls stored the rounded value and then threw `ClassCastException`.
  - fact: `updateRowBuffer()` chooses the text from the SQL type and the value's class, at both revisions. It does not read the column's type modifier.
- Reproducer:

  ```java
  // column c is timestamp(0)
  rs.updateTimestamp("c", Timestamp.valueOf("2018-01-26 10:00:00.6"));
  rs.updateRow();
  rs.getTimestamp("c");
  // current:  2018-01-26 10:00:00.6, while the table holds 2018-01-26 10:00:01
  // expected: 2018-01-26 10:00:01.0
  ```

- Proposed solution: Fill the current row in `updateRow()` and `insertRow()` from the row the server returns, for example through a `RETURNING` clause, instead of formatting the Java value (F16).
- Retest: After 10:00:00.6 is written to `timestamp(0)` as `java.sql.Timestamp` and as `LocalDateTime`, and to `time(0)` as `LocalTime`, through `updateRow()` and `insertRow()`, the typed getter on the same result set returns what a new query returns.
- Disposition: follow_up
- Follow-up: not filed

### F19 major, pre-existing: After `updateTime()` on a `time` column, `getObject(i, LocalTime.class)` throws, because the row buffer holds an offset that the column cannot have (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1739-1743` · Confidence: high

- Problem: `getString()` returns the same extra offset, also for a `java.sql.Timestamp` on `timestamp` and a `java.sql.Date` on `date`. A `PGTime` with its own calendar also makes `getTime()` return a different time than the database holds.
- Evidence:
  - fact: Run at the head (PostgreSQL 9.1, JDK 11, JVM time zone Europe/Berlin, same session time zone) with `java.sql.Time` 10:00:00 on a `time` column, `updateRow()` and `insertRow()`: `getString(2)` returns `10:00:00+01`, a new query returns `10:00:00`; `getObject(2, LocalTime.class)` throws `Bad value for type timestamp/date/time`, a new query returns 10:00.
  - fact: With a `PGTime` for 10:00 Berlin and an Asia/Tokyo calendar, `getTime(2)` returns 10:00:00 and a new query returns 18:00:00. `PgPreparedStatement.setTime` binds the text in the calendar of the `PGTime`; the branch formats it with `getDefaultCalendar()`.
  - fact: The base revision gives the same results. There, `getString(2)` also returns `2018-01-26 +01` after `updateDate` on a `date` column, and `2018-01-26 10:00:00+01` after `updateTimestamp` on a `timestamp` column. At the head the `java.sql.Date` update throws first (F1).
- Reproducer:

  ```java
  // column c is time without time zone
  rs.updateTime("c", Time.valueOf("10:00:00"));
  rs.updateRow();
  rs.getObject("c", LocalTime.class);
  // current:  PSQLException: Bad value for type timestamp/date/time
  // expected: 10:00
  ```

- Proposed solution: Fill the current row in `updateRow()` and `insertRow()` from the row the server returns, for example through a `RETURNING` clause, instead of formatting the Java value (F16).
- Retest: After `updateTime` with 10:00:00 on a `time` column, through `updateRow()` and `insertRow()`, `getObject(i, LocalTime.class)` returns 10:00 and `getString` returns `10:00:00`. After `updateDate` on `date` and `updateTimestamp` on `timestamp`, `getString` returns no offset. After a `PGTime` with an Asia/Tokyo calendar on `time`, `getTime` returns what a new query returns.
- Disposition: follow_up
- Follow-up: not filed

### F20 major, pre-existing: After a `PGTimestamp` update, the `ResultSet` can return another time than the database holds when the session time zone differs from the JVM's (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1758-1761` · Confidence: high

- Problem: `PGTimestamp` carries the type to bind, and this branch formats it as a plain `Timestamp` in the JVM time zone. No error is raised.
- Evidence:
  - fact: Run at the head (PostgreSQL 9.1, JDK 11, JVM time zone Europe/Berlin, session time zone UTC), 2018-01-26 10:00:00.123 Berlin through `updateRow()`. `PGTimestamp` without a calendar on `timestamptz`: `getTimestamp(2)` returns 10:00:00.123, a new query returns 11:00:00.123. `PGTimestamp` with an Asia/Tokyo calendar on `timestamp`: 10:00:00.123 against 09:00:00.123.
  - fact: `PgPreparedStatement.setTimestamp` binds a `PGTimestamp` as `Oid.TIMESTAMP` without a calendar and as `Oid.TIMESTAMPTZ` with one, so the server drops or converts the offset; `updateRowBuffer()` does neither.
  - fact: The base revision gives the same results.
- Reproducer:

  ```java
  // JVM time zone Europe/Berlin; column c is timestamp with time zone
  stmt.execute("set time zone 'UTC'");
  rs.updateObject("c", new PGTimestamp(Timestamp.valueOf("2018-01-26 10:00:00").getTime()));
  rs.updateRow();
  rs.getTimestamp("c");
  // current:  2018-01-26 10:00:00.0, while a new query returns 2018-01-26 11:00:00.0
  // expected: the same value as a new query
  ```

- Proposed solution: Fill the current row in `updateRow()` and `insertRow()` from the row the server returns, for example through a `RETURNING` clause, instead of formatting the Java value (F16).
- Retest: With JVM time zone Europe/Berlin and session time zone UTC, after a `PGTimestamp` without a calendar is written to `timestamptz` and one with an Asia/Tokyo calendar to `timestamp`, `getTimestamp` on the same result set equals that of a new query.
- Disposition: follow_up
- Follow-up: not filed

### F21 major, pre-existing: After a `PGobject` updates a date or time column, the `ResultSet` holds the input text, so a getter can throw although the update succeeded (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1708-1710` (outside the diff) · Confidence: high

- Problem: This happens for any input the server accepts and the driver's own parser does not, such as `today` for a `date` or `10:00` for a `time`.
- Evidence:
  - fact: Run at the head (PostgreSQL 9.1, JDK 11, JVM time zone Europe/Berlin), `updateRow()`: `PGobject` of type `date` with value `today`: `getDate(2)` throws `Bad value for type timestamp/date/time`, a new query returns the date. Type `time` with value `10:00`: `getTime(2)` throws, a new query returns 10:00:00. Type `timestamp` with value `2018-01-26`: `getString(2)` returns `2018-01-26`, a new query returns `2018-01-26 00:00:00`.
  - fact: `rowBuffer[columnIndex] = (value == null) ? null : connection.encodeString(value);` at pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1710. The base revision has the same line and gives the same results. A null value is handled right.
- Reproducer:

  ```java
  // column c is time without time zone
  PGobject v = new PGobject();
  v.setType("time");
  v.setValue("10:00");
  rs.updateObject("c", v);
  rs.updateRow();
  rs.getTime("c");
  // current:  PSQLException: Bad value for type timestamp/date/time
  // expected: 10:00:00
  ```

- Proposed solution: Fill the current row in `updateRow()` and `insertRow()` from the row the server returns, for example through a `RETURNING` clause, instead of formatting the Java value (F16).
- Retest: After a `PGobject` with `10:00` is written to a `time` column and one with `today` to a `date` column, `getTime`, `getDate`, and `getString` on the same result set equal those of a new query.
- Disposition: follow_up
- Follow-up: not filed
