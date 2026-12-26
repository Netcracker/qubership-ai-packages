# Review ledger: Support java.time objects in ResultSet.updateObject

/var/tmp/eval-247/tmp/tmp.eK8YufADyP/repo · revision d6d7e45f13cd5f11300758de4646fa6011aa4324

Result: REQUEST_CHANGES (7 major, 12 minor, 2 nit)
Axes run: correctness (single, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 198 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool ran, so no report names changed lines without a test), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), family-sweep (FAM1 (row buffer value after an update), root-cause finding F18); skipped: problem-fit (the commit messages claim no measured benefit and link no feature request), concurrency-lifecycle (no thread, lock, shared state, or resource ownership changed in the driver), security (no trust boundary, input parsing, secret, or dependency changed), reliability (no timeout, retry, limit, or recovery promise changed), formats (no hand-written format changed), helm-charts (no Helm chart; its rulebook is not installed), agent-instructions (no instruction or decision record changed), measurements (no coverage or mutation tool can run: Maven-only build, mvn is not installed); failed: none
Not checked: No database test ran on any revision, because no PostgreSQL server was available: whether the new tests pass, and what the server stores or rejects for each value, was not observed; The Java 6 and Java 7 builds of the changed branches were read but not compiled; The checkstyle rules and the Maven build were not run, because Maven is not installed

## Class C1: Row buffer value of an updated date or time column

Root cause: The driver computes the stored value itself, by the value's Java class and after the write, instead of taking it from the server; F18 names the mechanism that would supply it.

### F1 major: Updating a `date` column with a `java.sql.Date` now always throws, because the `Types.DATE` branch tests for `Timestamp` instead of `Date` (correctness, compatibility, intent-scope, tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720` · Confidence: high

- Problem: `updateDate`, and `updateObject` with a `java.sql.Date`, worked before this change. `updateRow()` and `insertRow()` now throw after the statement has run on the server, so with autocommit the row is changed although the caller sees a failure.
- Evidence:
  - fact: `PgResultSet.java:1720` tests `valueObject instanceof Timestamp`, and line 1724 casts `(Date) valueObject`. `java.sql.Timestamp` does not extend `java.sql.Date`, so a `Timestamp` enters the branch and ends in a `ClassCastException`, as it did at the base. The `TIME` and `TIMESTAMP` branches test the class they cast to.
  - fact: Run without a server, with a `PgResultSet` over a proxied connection that records statements: `updateObject(2, java.sql.Date.valueOf("2017-06-03"))` on a `date` column, then `updateRow()`, gives `PSQLException: conversion to 91 from java.sql.Date not supported`, SQLState 42804, after the `UPDATE` was executed. `insertRow()` gives the same after the `INSERT`. At the base 0d51370b both succeed.
  - fact: `updateDate` (`PgResultSet.java:1215-1217`) passes its argument to `updateValue`, as `updateObject` does. No commit message announces a change for `java.sql.Date`.
- Reproducer:

  ```java
  // d is a date column of an updatable result set
  rs.updateDate("d", java.sql.Date.valueOf("2017-06-03"));
  rs.updateRow();
  // current:  PSQLException: conversion to 91 from java.sql.Date not supported
  // expected: no exception, rs.getDate("d") returns 2017-06-03
  ```

- Suggestion:

  ```java
              if (valueObject == null || valueObject instanceof Date) {
  ```

- Retest: On a `date` column, `updateDate` and `updateObject` with a `java.sql.Date` succeed through both `updateRow()` and `insertRow()`, and `getDate` on the same result set then returns the new date. `updateObject` with a `java.sql.Timestamp` does not end in a `ClassCastException`.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

### F2 major, pre-existing: The type check runs only after the `UPDATE` or `INSERT` has been executed, so a value it rejects can already be stored when the exception is thrown (correctness, least-surprise, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1771-1775` · Confidence: medium

- Problem: This affects every value that `setObject` and the server accept but `updateRowBuffer` rejects, such as a `LocalDate` for a `timestamp` column, a `LocalDateTime` for a `date` or `time` column, or a `String` for a `date` column with `stringtype=unspecified`. With autocommit the write is permanent, while the caller gets "not supported" and the result set still shows the old value.
- Evidence:
  - fact: `updateRow()` calls `updateStatement.executeUpdate()` at `PgResultSet.java:1389` and `updateRowBuffer()` at line 1393; `insertRow()` calls `insertStatement.executeUpdate()` at line 1001 and `updateRowBuffer()` at line 1013.
  - fact: Run without a server, over a proxied connection that records statements: `LocalDate` or `java.sql.Date` on a `timestamp` column, and `LocalDateTime` on a `date` column, each give a `PSQLException` with SQLState 42804 from `updateRow()` after the `UPDATE` was executed. At the base 0d51370b the same calls fail at the same point with a `ClassCastException`, so the late failure is older than this change, which replaces the exception but not the order.
  - fact: In the same kind of run, `LocalDateTime` on a `time` column, `OffsetDateTime` on a `date` or `timetz` column, and the `String` `2017-06-03` on a `date` column also throw after the `UPDATE` was executed, with SQLState 42804 at the head and as a `ClassCastException` at the base.
  - fact: `PgPreparedStatement.setObject(int, Object)` accepts all four `java.time` types whatever the column type (`PgPreparedStatement.java:950-957`).
  - inference: PostgreSQL casts `date` to `timestamp`, `timestamp` to `date` and `time`, and `timestamptz` to `date` and `timetz` on assignment, and with `stringtype=unspecified` it reads a string as the column's type, so the server would accept these statements. No server was available to run them.
  - fact: In the same probe, with `updateRowBuffer()` called before `executeUpdate()` in both methods, the rejected values throw before any statement runs, and the accepted values give the same results as now.
- Reproducer:

  ```java
  // ts is a timestamp column of an updatable result set, autocommit is on
  rs.updateObject("ts", LocalDate.of(2017, 6, 3));
  rs.updateRow();
  // current:  PSQLException (42804), but the UPDATE has already been executed
  // expected: either no exception, or an exception and no UPDATE
  ```

- Proposed solution: Decide whether the row buffer can hold the value before the statement is sent: in `updateRow()` and `insertRow()`, fill the row buffer before `executeUpdate()`. In `insertRow()`, the generated OID is known only after the `INSERT`, so that column still has to be written afterwards. This order stops the late exception only: it does not correct a value that the driver computes wrongly.
- Retest: `updateObject` with a `LocalDate` on a `timestamp` column, then `updateRow()`: either it succeeds and the result set shows the stored value, or it throws and no `UPDATE` was sent. The same holds for a `LocalDateTime` on a `date` or `time` column, for an `OffsetDateTime` on a `date` column, and for `insertRow()`, which must not leave a new row behind when it throws.
- Disposition: extend_scope
- Follow-up: not filed

### F3 major: After an `OffsetDateTime` is written to a `timestamp` column, the result set can return a different `LocalDateTime` than the one stored (correctness, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1767-1769` · Confidence: medium

- Problem: This happens whenever the value's offset is not the session time zone's: the server converts the instant to the session time zone, but the row buffer keeps the local time in the value's own offset until the row is read again.
- Evidence:
  - fact: `TypeInfoCache.java:87-88` maps `timestamp` and `timestamptz` both to `Types.TIMESTAMP`, so this branch also handles `timestamp` columns. `setTimestamp(int, OffsetDateTime)` binds the value as `Oid.TIMESTAMPTZ` (`PgPreparedStatement.java:1389-1392`).
  - fact: `TimestampUtils.toString(OffsetDateTime)` writes the value's own local time and offset, and `TimestampUtils.toLocalDateTime` drops the offset: `// intentionally ignore time zone` (`TimestampUtils.java:454`).
  - fact: Run without a server, JVM time zone Europe/Berlin, `timestamp` column, value `2017-06-03T10:00Z`: after `updateRow()`, `getObject(2, LocalDateTime.class)` returns `2017-06-03T10:00`, while `getTimestamp` returns `2017-06-03 12:00:00.0`. With `2017-06-03T10:00-05:00`, `getObject` again returns `2017-06-03T10:00`.
  - fact: At the base 0d51370b the same call throws a `ClassCastException` after the `UPDATE`.
  - fact: The `Timestamp` branch formats in the JVM default time zone, which the driver sends as the session `TimeZone` when it connects (`ConnectionFactoryImpl.java:284`).
  - inference: With the session time zone Europe/Berlin the server would store `2017-06-03 12:00:00` and `2017-06-03 17:00:00`, since the cast from `timestamptz` to `timestamp` uses the session time zone. No server was available to run it.
  - inference: Converting the value to the JVM default time zone would not be enough: after `SET TIME ZONE`, the server converts to a zone the driver does not know.
- Reproducer:

  ```java
  // JVM and session time zone Europe/Berlin; ts is a timestamp without time zone column
  rs.updateObject("ts", OffsetDateTime.parse("2017-06-03T10:00Z"));
  rs.updateRow();
  rs.getObject("ts", LocalDateTime.class);
  // current:  2017-06-03T10:00
  // expected: 2017-06-03T12:00, the value the server stores
  ```

- Proposed solution: In this change: reject an `OffsetDateTime` for a `timestamp` column before the statement is sent: `Cannot cast an instance of java.time.OffsetDateTime to type timestamp for column "ts".`
  Separate change: take the stored value from the server. Add `RETURNING` with the updated columns to the statements that `updateRow()` and `insertRow()` build, and copy the returned text into the row buffer.
- Retest: With the JVM in Europe/Berlin and a `timestamp` column, write `2017-06-03T10:00Z` and `2017-06-03T10:00-05:00` with the session time zone Europe/Berlin, and `2017-06-03T10:00-05:00` after `SET TIME ZONE 'UTC'`. Each time, either the value is rejected and no `UPDATE` is sent, or `getObject(..., LocalDateTime.class)` after `updateRow()` returns what a new query returns (12:00, 17:00, and 15:00).
- Introduced by: d6d7e45f13cd5f11300758de4646fa6011aa4324
- Disposition: split_out
- Follow-up: not filed

### F18 major: The value of an updated date or time column is decided in the driver at 17 places, and 14 of them can give a wrong value or fail after the write (architecture, correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1757-1769` · Confidence: medium

- Problem: The stored value depends on the column type, its precision, the parameter type that was sent, and the session time zone. The branches choose by the value's Java class and see none of these, so each class this change adds brings inputs for which the result set disagrees with the table.
- Evidence:
  - fact: `getSQLType` returns `Types.TIME` for `time` and `timetz`, and `Types.TIMESTAMP` for `timestamp` and `timestamptz` (`TypeInfoCache.java:85-88`), so the branches cannot tell the column types apart.
  - fact: Run without a server, with a `PgResultSet` over a proxied connection and JVM time zone Europe/Berlin: `LocalTime` `10:00` on `timetz` leaves `10:00:00`, `LocalDateTime` `2017-06-03T10:00` on `timestamptz` leaves `2017-06-03 10:00:00+02`, `OffsetDateTime` `2017-06-03T10:00Z` on `timestamp` leaves `2017-06-03 10:00:00+00`, and the fraction `.6` is kept whatever the column's precision.
  - fact: At the base 0d51370b the same four calls end in a `ClassCastException` after the `UPDATE`, so the result set never showed these values. `java.sql.Time` on `time` and a `PGobject` gave the same wrong values at the base as now.
  - inference: What the server stores in each case was not run, since no server was available.
  - fact: `refreshRow()` (`PgResultSet.java:1258-1321`) already fills the row from the server's own text, and requests an updatable result set so that the text format is used.
  - inference: `RETURNING` exists on every server the driver supports: `README.md` names PostgreSQL 8.2 and higher, the first version that has it. The proposal was not run.
  - inference: The server rejects `RETURNING` on a table whose unconditional `INSTEAD` rule has no `RETURNING` list, so the separate change needs a fallback for such tables.
- Proposed solution: In this change: before the statement is sent, reject the `java.time` values whose stored text the driver cannot compute: `LocalTime` on `timetz`, `LocalDateTime` on `timestamptz`, `OffsetDateTime` on `timestamp`, and any value whose microseconds do not fit the column's declared precision. The four pairs in the table of `java8-date-time.md` stay supported.
  Separate change: take the stored value from the server. Add `RETURNING` with the updated columns to the statements that `updateRow()` and `insertRow()` build, and copy the returned text into the row buffer. Read the row in text format, as `refreshRow()` does, and fill every position that shows the column. `updateRowBuffer` then needs no branch per Java class. Wrong sites: `PgResultSet.java:1705` (column position), `PgResultSet.java:1708` (`PGobject`), `PgResultSet.java:1720` (`java.sql.Date`), `PgResultSet.java:1732`, `PgResultSet.java:1751`, and `PgResultSet.java:1772` (rejections after the statement), `PgResultSet.java:1739` (`Time`), `PgResultSet.java:1746` (`LocalTime`), `PgResultSet.java:1758` (`Timestamp`), `PgResultSet.java:1764` (`LocalDateTime`), `PgResultSet.java:1767` (`OffsetDateTime`), `PgResultSet.java:1001` (`insertRow`), `PgResultSet.java:1389` (`updateRow`), and `TimestampUtils.java:662` (fraction), which also formats the text that is sent and so needs its own fix. Right sites: `PgResultSet.java:1240` (`updateNull`), `PgResultSet.java:1308` (`refreshRow`), `PgResultSet.java:1727` (`LocalDate`).
- Retest: With the JVM in Europe/Berlin, for each of these pairs either the value is rejected and no statement is sent, or the getters on the updated row return what a new query returns: `LocalTime` on `timetz` in summer, `LocalDateTime` on `timestamptz` after `SET TIME ZONE 'UTC'`, `OffsetDateTime` `2017-06-03T10:00Z` on `timestamp`, and `LocalDateTime` with the fraction `.6` on `timestamp(0)`. The same holds for `insertRow()`.
- Disposition: split_out
- Follow-up: not filed

### F19 major: After a `LocalTime` is written to a `time with time zone` column, `getTime` on the result set can return a time an hour away from the stored one (correctness, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1746-1748` · Confidence: medium

- Problem: The server adds the session's current offset, but the row buffer holds the time without one. `getTime` then assumes the default zone's offset of January 1970, which differs whenever daylight saving time is in effect, or when the session time zone is not the JVM's.
- Evidence:
  - fact: `TypeInfoCache.java:85-86` maps `time` and `timetz` both to `Types.TIME`, so this branch also handles `timetz` columns. `setTime(int, LocalTime)` binds the value as `Oid.TIME` (`PgPreparedStatement.java:1379-1382`).
  - fact: Run without a server, with a `PgResultSet` over a proxied connection and JVM time zone Europe/Berlin: `LocalTime.of(10, 0)` on a `timetz` column leaves `10:00:00`, and `getTime` returns the instant 1970-01-01T09:00:00Z. A row that holds `10:00:00+02` gives 1970-01-01T08:00:00Z.
  - fact: At the base 0d51370b the same call throws a `ClassCastException` after the `UPDATE`, and the row keeps its old value.
  - inference: In summer the server stores `10:00:00+02`, since the cast from `time` to `timetz` uses the session's current offset. No server was available to run it.
- Reproducer:

  ```java
  // JVM and session time zone Europe/Berlin, run in summer; tz is a time with time zone column
  rs.updateObject("tz", LocalTime.of(10, 0));
  rs.updateRow();
  rs.getTime("tz").getTime();
  // current:  32400000 (09:00Z)
  // expected: 28800000 (08:00Z), as for the stored 10:00:00+02
  ```

- Proposed solution: In this change: reject a `LocalTime` for a `timetz` column before the statement is sent: `Cannot cast an instance of java.time.LocalTime to type timetz for column "tz".`
  Separate change: take the stored value from the server. Add `RETURNING` with the updated columns to the statements that `updateRow()` and `insertRow()` build, and copy the returned text into the row buffer.
- Retest: On a `timetz` column, write `LocalTime.of(10, 0)` with JVM and session time zone Europe/Berlin while daylight saving time is in effect, and once after `SET TIME ZONE 'UTC'`. Each time, either the value is rejected and no `UPDATE` is sent, or `getTime` after `updateRow()` returns what a new query returns.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f
- Disposition: split_out
- Follow-up: not filed

### F20 major: After a `LocalDateTime` is written to a `timestamptz` column, the result set can return a different instant than the one stored (correctness, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1764-1766` · Confidence: medium

- Problem: The server interprets the local time in the session time zone, but the row buffer adds the JVM default zone's offset. They differ after `SET TIME ZONE`, and for a local time that occurs twice when daylight saving time ends.
- Evidence:
  - fact: `setTimestamp(int, LocalDateTime)` binds the value as `Oid.TIMESTAMP` (`PgPreparedStatement.java:1384-1387`). `TimestampUtils.toString(LocalDateTime)` appends the offset of the JVM default zone.
  - fact: Run without a server, with a `PgResultSet` over a proxied connection and JVM time zone Europe/Berlin: `2017-06-03T10:00` on a `timestamptz` column leaves `2017-06-03 10:00:00+02`, and `getObject(2, OffsetDateTime.class)` returns `2017-06-03T08:00Z`.
  - fact: In the same probe, `2017-10-29T02:30`, which occurs twice in Berlin, leaves `2017-10-29 02:30:00+02`.
  - fact: At the base 0d51370b the same calls throw a `ClassCastException` after the `UPDATE`. A `PGTimestamp` without a calendar, which is also bound as `Oid.TIMESTAMP` (`PgPreparedStatement.java:1357-1361`), leaves `2017-06-03 10:00:00+02` at the base and at the head, so that case is older than this change.
  - inference: With the session time zone UTC the server stores `2017-06-03 10:00:00+00`, two hours later than the row buffer. With Europe/Berlin it reads the repeated `02:30` as standard time, `+01`, one hour later. No server was available to run it.
- Reproducer:

  ```java
  // JVM time zone Europe/Berlin; tstz is a timestamp with time zone column
  stmt.execute("SET TIME ZONE 'UTC'");
  rs.updateObject("tstz", LocalDateTime.of(2017, 6, 3, 10, 0));
  rs.updateRow();
  rs.getObject("tstz", OffsetDateTime.class);
  // current:  2017-06-03T08:00Z
  // expected: 2017-06-03T10:00Z, the value the server stores
  ```

- Proposed solution: In this change: reject a `LocalDateTime` for a `timestamptz` column before the statement is sent: `Cannot cast an instance of java.time.LocalDateTime to type timestamptz for column "tstz".`
  Separate change: take the stored value from the server. Add `RETURNING` with the updated columns to the statements that `updateRow()` and `insertRow()` build, and copy the returned text into the row buffer. The driver does not know the session time zone, so no conversion in the driver is right for every session.
- Retest: With the JVM in Europe/Berlin and a `timestamptz` column, write `LocalDateTime` `2017-06-03T10:00` after `SET TIME ZONE 'UTC'`, and `2017-10-29T02:30` with the session in Europe/Berlin. Each time, either the value is rejected and no `UPDATE` is sent, or `getObject(..., OffsetDateTime.class)` after `updateRow()` returns what a new query returns.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f
- Disposition: split_out
- Follow-up: not filed

### F21 major: After an update of a `timestamp(n)` or `time(n)` column, the result set returns the fraction as written, not as the server rounded it (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1757-1769` · Confidence: medium

- Problem: This happens when the column's declared precision is lower than the value's. The `TIME` branch does the same.
- Evidence:
  - fact: No branch of `updateRowBuffer` reads the column's type modifier. `appendTime` always writes up to six fractional digits (`TimestampUtils.java:648-678`).
  - fact: Run without a server, with a `PgResultSet` over a proxied connection and JVM time zone Europe/Berlin: `LocalDateTime` `2017-06-03T10:00:00.6` leaves `2017-06-03 10:00:00.6+02` and reads back with the fraction. `LocalTime` `10:00:00.6` reads back as `10:00:00.600`.
  - fact: At the base 0d51370b the `LocalDateTime` and `LocalTime` calls throw a `ClassCastException` after the `UPDATE`. A `Timestamp` with the same fraction leaves `2017-06-03 10:00:00.6+02` at the base and at the head, so for `java.sql` values the defect is older than this change.
  - inference: In a `timestamp(0)` or `time(0)` column the server stores the value rounded to `10:00:01`. No server was available to run it.
- Reproducer:

  ```java
  // ts0 is a timestamp(0) column
  rs.updateObject("ts0", LocalDateTime.parse("2017-06-03T10:00:00.6"));
  rs.updateRow();
  rs.getObject("ts0", LocalDateTime.class);
  // current:  2017-06-03T10:00:00.600
  // expected: 2017-06-03T10:00:01, the value the server stores
  ```

- Proposed solution: In this change: before the statement is sent, reject a `java.time` value whose microseconds do not fit the column's declared precision, which `PgResultSetMetaData.getScale` returns: `Cannot store 2017-06-03T10:00:00.600 in column "ts0" without rounding: its type is timestamp(0). Truncate the value first.`
  Separate change: take the stored value from the server. Add `RETURNING` with the updated columns to the statements that `updateRow()` and `insertRow()` build, and copy the returned text into the row buffer. This covers the `java.sql` values as well.
- Retest: Write `LocalDateTime` `2017-06-03T10:00:00.6` to a `timestamp(0)` column and `LocalTime` `10:00:00.66` to a `time(1)` column. Each time, either the value is rejected and no `UPDATE` is sent, or the getters after `updateRow()` return what a new query returns.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f
- Disposition: split_out
- Follow-up: not filed

### F25 minor: A fraction below one microsecond is formatted as `10:00:00.`, which the driver cannot read back from a `timestamp` column's row buffer (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:662-678` (outside the diff) · Confidence: medium

- Problem: This affects a value whose nanoseconds are between 1 and 999. The same text is sent to the server, so where the server rejects it, the update itself fails.
- Evidence:
  - fact: `appendTime` returns early only for `nanos == 0`. For 500 it appends the point and `000000`, then removes all the zeros and leaves the point.
  - fact: Run without a server, with a `PgResultSet` over a proxied connection and JVM time zone Europe/Berlin: `2017-06-03T10:00:00.000000500` on a `timestamp` column leaves `2017-06-03 10:00:00.+02`, and both `getTimestamp` and `getObject(2, LocalDateTime.class)` throw a `PSQLException` (`Bad value for type timestamp/date/time`).
  - fact: At the base 0d51370b the `LocalDateTime` call throws a `ClassCastException` after the `UPDATE`. A `Timestamp` with 500 ns gives the same unreadable text at the base and at the head, so the formatter's defect is older; this change makes `java.time` values reach it. A `LocalTime` with 500 ns gives `10:00:00.` too, but reads back as `10:00`.
  - fact: With the proposed condition, the same probe leaves `2017-06-03 10:00:00+02`, and both getters return 10:00.
  - inference: Whether a server accepts a time that ends in a point was not run. Where it accepts it, it stores `10:00:00`.
- Reproducer:

  ```java
  rs.updateObject("ts", LocalDateTime.of(2017, 6, 3, 10, 0, 0, 500));
  rs.updateRow();
  rs.getObject("ts", LocalDateTime.class);
  // current:  PSQLException: Bad value for type timestamp/date/time
  // expected: 2017-06-03T10:00
  ```

- Proposed solution: Decide on the microseconds, not on the nanoseconds, whether there is a fraction to write: `if (nanos < 1000)` in place of `if (nanos == 0)`.
- Retest: `TimestampUtils.toString` for `LocalTime.of(10, 0, 0, 500)` returns `10:00:00`, and for `LocalTime.of(10, 0, 0, 999)` as well. The same values as `LocalDateTime` can be written to a `timestamp` column and read back from the same row.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

## Findings without a class

### F4 major: `testWrongClass` gets its SQLState from the server, so it passes without this change (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:113-119` · Confidence: medium

- Problem: The server rejects an integer for these columns with the same SQLState, 42804, before the driver reaches the new `else` branches. No test executes those branches, and they could be removed without a failure.
- Evidence:
  - fact: `updateRow()` runs `updateStatement.executeUpdate()` (`PgResultSet.java:1389`) before `updateRowBuffer()` (line 1393), which holds the new `throw` statements.
  - fact: `setInt` binds the parameter as `Oid.INT4` (`PgPreparedStatement.java:278-287`).
  - fact: `PSQLState.java:84`: `DATATYPE_MISMATCH("42804")`, which is PostgreSQL's own `datatype_mismatch` code.
  - inference: PostgreSQL has no assignment cast from `int4` to `date`, `time`, or `timestamp`, so the `UPDATE` fails with 42804 at the base as well. No server was available to run it.
- Reproducer:

  ```java
  // timestamp column: the server casts date to timestamp, so only the driver can reject it
  rs.updateObject("timestamp_without_time_zone_column", LocalDate.of(2003, 1, 2));
  rs.updateRow(); // reaches the new else branch, unlike updateObject(2, 23)
  ```

- Proposed solution: Assert something that only the driver's own exception satisfies, such as `assertNull(e.getServerErrorMessage())`. While the driver checks the class after the statement, the test also needs a value that the server accepts and the driver rejects, such as a `LocalDate` for a `timestamp` column or a `LocalDateTime` for a `date` or `time` column.
- Retest: For each of the `DATE`, `TIME`, and `TIMESTAMP` branches, a test with an unsupported class fails when the driver's own rejection is removed.
- Introduced by: 6a22775b765f80da6d022dcfc118b8de2489c368

### F5 minor: `test()` never reads the row that `updateRow()` refreshes, so the values this change formats are not checked (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:87` · Confidence: high

- Problem: The change only formats the new value into the result set's own row. The test reads the value back with a second query, which returns what `PreparedStatement.setObject` stored. A branch that formatted a wrong value would leave the test green; it notices only that `updateRow()` does not throw.
- Evidence:
  - fact: `UpdateObject310Test.java:86-92` calls `updateObject`, `updateRow()`, and `rs.close()`, then runs a new query and asserts on its result.
  - fact: `updateRow()` executes the `UPDATE`, then calls `updateRowBuffer()`, the only production method the change edits, and copies `rowBuffer` into `this_row` (`PgResultSet.java:1389-1397`).
  - fact: `UpdateableResultTest.java:295` reads an updated value from the same result set: `assertEquals("dave", rs.getString("name"))`.
- Suggestion:

  ```java
        rs.updateRow();
        assertEquals("current row after updateRow()", newValue, rs.getObject(2, newValue.getClass()));
  ```

- Retest: For each of `LocalDate`, `LocalTime`, `LocalDateTime`, and `OffsetDateTime`, a test reads the value from the same `ResultSet` after `updateRow()`, and fails when the matching branch of `updateRowBuffer()` stores a different value.

### F6 minor: No test updates a `date` or `time` column with a `java.sql` value, although the change adds a class check in front of those casts (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:40-45` · Confidence: high

- Problem: Such a test would have caught that `java.sql.Date` is now rejected on `date` columns.
- Evidence:
  - fact: The parameters at `UpdateObject310Test.java:41-44` are all `java.time` values.
  - fact: A search of `pgjdbc/src/test` for `updateDate` and `updateTime` finds only `rs.updateTimestamp(2, ts)` at `UpdateableResultTest.java:197`, on the insert row.
- Proposed solution: Add cases for `updateDate`, `updateTime`, and `updateTimestamp`, each followed by `updateRow()` and a read from the same result set.
- Retest: Tests update a `date`, a `time`, and a `timestamp` column with the matching `java.sql` class, call `updateRow()`, and assert the value read from the same `ResultSet`. The `java.sql.Date` test fails at d6d7e45f.

### F7 minor: No test covers an `OffsetDateTime` with a non-UTC offset, or `java.time` values on the insert row (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:42` · Confidence: high

- Problem: The only `OffsetDateTime` is converted to UTC first, so where the session time zone is UTC, code that dropped the offset would pass. `insertRow()` also stores its values through the changed code.
- Evidence:
  - fact: `UpdateObject310Test.java:42`: `OffsetDateTime.now().withOffsetSameInstant(ZoneOffset.UTC)`.
  - fact: `insertRow()` calls `updateRowBuffer()` (`PgResultSet.java:1013`), and `UpdateObject310Test` calls only `updateRow()`.
- Reproducer:

  ```java
  OffsetDateTime value = OffsetDateTime.parse("2015-07-31T16:21:51.123456+05:30");
  rs.updateObject("timestamp_with_time_zone_column", value);
  rs.updateRow();
  // expected: the same instant, in UTC
  assertEquals(OffsetDateTime.parse("2015-07-31T10:51:51.123456Z"),
      rs.getObject("timestamp_with_time_zone_column", OffsetDateTime.class));
  ```

- Retest: A test updates a `timestamptz` column with an offset such as +05:30 and asserts the UTC instant as a literal. A test calls `insertRow()` with a `java.time` value and reads it from the inserted row.

### F8 minor: The new error names the column type as a bare number and does not name the column, as in `conversion to 91 from java.time.LocalDateTime not supported` (naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1732-1734` · Confidence: high

- Problem: `updateRow()` and `insertRow()` throw this for all pending columns at once, so neither the message nor the stack trace shows which `updateObject` call to fix. The user has to look up 91, 92, or 93 in `java.sql.Types`, and 93 stands for both `timestamp` and `timestamptz`.
- Evidence:
  - fact: `PgResultSet.java:1733`, `1752`, and `1773` pass the `int` constants `Types.DATE`, `Types.TIME`, and `Types.TIMESTAMP`. Rendered in a run: `conversion to 91 from java.time.LocalDateTime not supported` and `conversion to 93 from java.time.LocalDate not supported`.
  - fact: `PgPreparedStatement.java:619` reports the same condition with the type in words: `Cannot cast an instance of {0} to type {1}`. Here the column name is available as `entry.getKey()` and the type name as `getPGType(columnIndex + 1)`.
- Proposed solution: Name the column and its PostgreSQL type in all three branches. For a `LocalDateTime` on a `date` column the message then reads: `Cannot cast an instance of java.time.LocalDateTime to type date for column "date_column".`
- Retest: Where the driver refuses a value for a `date`, `time`, `timestamp`, or `timestamptz` column, the message names the column and its type in words, and `timestamp` and `timestamptz` columns give different type names.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

### F9 minor: `createTableWithPrimaryKey` repeats the drop, create, and close steps of `TestUtil.createTable` instead of calling it (architecture, tests)

`pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:398-409` · Confidence: high

- Evidence:
  - fact: `TestUtil.createTable(con, table, columns)` drops the table, runs `"CREATE TABLE " + table + " (" + columns + ")"`, and closes the statement. The new method differs only in the key column it puts before `columns`.
  - fact: `UpdateableResultTest.java:39` passes the key column to the existing helper: `TestUtil.createTable(con, "second", "id1 int primary key, name1 text")`. `UpdateObject310Test` is the only caller of the new helper.
- Proposed solution: Calling `createTable` from the test with `table1_id serial primary key` as its first column, and dropping the new helper, works as well.
- Suggestion:

  ```java
      createTable(con, table, table + "_id SERIAL PRIMARY KEY, " + columns);
  ```

- Retest: `TestUtil` has no second copy of the drop and `CREATE TABLE` code, and `UpdateObject310Test` still gets a table with the `table1_id` key.
- Introduced by: 51e4b6b5f409f9899dee4aba80f5d96e9bea44de

### F10 minor: The comment on `createTableWithPrimaryKey` does not say that the key column is named `<table>_id`, or that an existing table is dropped (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:393-396` · Confidence: high

- Problem: A test author has to select the key column to get an updatable result set, and cannot learn its name from the comment or the signature.
- Evidence:
  - fact: `TestUtil.java:394`: `Helper - creates a test table for use by a test with a primary key`. Lines 401-404 drop the table, then create it with `table + "_id SERIAL PRIMARY KEY, "` before the caller's columns.
  - fact: `UpdateObject310Test.java:84` depends on the name: `TestUtil.selectSQL("table1", "table1_id, " + columnName)`.
- Proposed solution: Add both facts to the comment. If the helper is removed, nothing is left to document.
- Retest: The comment, read without the body, gives the name of the primary key column and says that an existing table is dropped, or the helper no longer exists.
- Introduced by: 51e4b6b5f409f9899dee4aba80f5d96e9bea44de

### F11 minor: `test()` takes its inputs from the current clock, so each run tests different values (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41-44` · Confidence: high

- Problem: A failure at a particular time cannot be rerun, and a value with zero microseconds, or a local time repeated by a time zone change, is covered only by chance.
- Evidence:
  - fact: `UpdateObject310Test.java:41-44` uses `LocalDateTime.now()`, `OffsetDateTime.now()`, `LocalDate.now()`, and `LocalTime.now()`.
  - fact: `SetObject310Test` uses fixed values for the same types, such as `LocalTime.parse("16:21:51.123456")` and `LocalDate.parse("1971-12-15")`.
- Proposed solution: Use literals, such as `LocalDateTime.parse("2015-07-31T16:21:51.123456")` and `OffsetDateTime.parse("2015-07-31T16:21:51.123456Z")`. The imports of `ZoneOffset` and `ChronoUnit` then have to go too, since checkstyle rejects unused imports.
- Retest: Every input of the test is a literal, and a rerun uses the same values.

### F12 minor: The test report shows `test[0]`, which names neither the behavior nor the column type (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:38-39` · Confidence: high

- Problem: A reader of a failure has to open the file and count rows to learn which type failed.
- Evidence:
  - fact: `UpdateObject310Test.java:38`: `@Parameterized.Parameters` has no `name`, so JUnit 4 prints the row index. The methods are `test` (line 78) and `testWrongClass` (line 105).
  - fact: `CONTRIBUTING.md:372`: `failing test should look like a good bug report`.
- Proposed solution: Name the rows by column, for example with `@Parameterized.Parameters(name = "{1}")`, and give each method a name that states its outcome, such as `updatedValueIsReadBack` and `unsupportedClassIsRejected`.
- Retest: The name reported for each case states the expected outcome and the column type.
- Introduced by: 51e4b6b5f409f9899dee4aba80f5d96e9bea44de

### F13 minor: Both test comments say `updateObject for timestamp columns`, but the tests also cover `date` and `time` columns, and `testWrongClass` checks a rejected value (comments, tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:101-105` · Confidence: high

- Evidence:
  - fact: `UpdateObject310Test.java:75` and `102` are both `Test the behavior of updateObject for timestamp columns.`
  - fact: The parameters at lines 41-44 are a `timestamp`, a `timestamptz`, a `date`, and a `time` column. Line 113 passes the `Integer` 23, and line 119 asserts `PSQLState.DATATYPE_MISMATCH`.
- Proposed solution: Delete both comments, or have each state its rule: `test()` writes a `java.time` value and reads the same value back, and `testWrongClass()` expects SQLState 42804 for an unsupported class.
- Retest: No comment in `UpdateObject310Test` limits the tests to timestamp columns, and any comment on `testWrongClass` describes the rejection.

### F14 minor: The Java 8 date and time page does not say that `ResultSet.updateObject` accepts `java.time` values (docs-pages)

`docs/documentation/head/java8-date-time.md:70-79` (outside the diff) · Confidence: high

- Problem: A reader with an updatable result set cannot tell that the new calls are supported.
- Evidence:
  - fact: `docs/documentation/head/java8-date-time.md:70-79` is the page's only section on writing these values, and shows only `PreparedStatement.setObject`. A search of `docs/documentation/head` finds no mention of `updateObject`.
- Proposed solution: Add an example beside the `PreparedStatement` one that calls `updateObject` and `updateRow` on a `CONCUR_UPDATABLE` result set, and state that the types in the page's table apply to it.
- Retest: The page shows or names `ResultSet.updateObject` as a way to write the listed `java.time` types.

### F16 nit: The `valueObject == null` tests can go: no null value reaches `updateRowBuffer` (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1739-1743` · Confidence: high

- Problem: The tests suggest that these branches handle null, but `TimestampUtils.toString` would throw a `NullPointerException` for it.
- Evidence:
  - fact: `updateValue` (`PgResultSet.java:3115-3116`) turns null into `updateNull`, which stores a `NullObject`, a `PGobject` that the first branch of `updateRowBuffer` handles. The only other `put` into `updateValues` stores the inserted OID, a `long` (line 1008).
  - fact: `TimestampUtils.toString(Calendar, Date)` starts with `x.getTime()`, without a null check.
- Proposed solution: Remove the null test from the conditions at lines 1720, 1739, and 1758. At line 1720 this comes on top of the corrected class check of F1, whose replacement line keeps the null test.
- Retest: The three conditions have no null test, and `updateObject(i, null)` followed by `updateRow()` still sets each column to NULL.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

### F17 nit: The same `throw new PSQLException(...)` block is added three times and differs only in the `Types` constant (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1750-1754` · Confidence: high

- Evidence:
  - fact: `PgResultSet.java:1732-1734`, `1751-1753`, and `1772-1774` are identical apart from `Types.DATE`, `Types.TIME`, and `Types.TIMESTAMP`.
  - fact: `PgPreparedStatement.java:887-896` already moves an equivalent exception into a private helper, `cannotCastException(fromType, toType)`.
- Proposed solution: Move the exception into one private method that takes the value and the column, and throw its result in the three branches.
- Retest: The message and the SQLState of this exception are written in one place.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

## Held until the code is settled

### F15 minor: No commit message follows the `<type>: <subject>` format that CONTRIBUTING.md requires, and none works as the one line for this change (change-description)

no line · Confidence: high

- Problem: The project generates its change log from commit messages. These subjects record review rounds, and no body gives the motivation or the changed behavior.
- Evidence:
  - fact: CONTRIBUTING.md, "Git Commit Guidelines": `we use the git commit messages to **generate the change log**`; the header is `<type>: <subject>`, and `The body should include the motivation for the change and contrast this with previous behavior.`
  - fact: All 11 commits have a subject only, and none has a type. Examples: `started to add support for java.time objects to updateObject function` (66a1c3d), `fixed checkstyle again` (34f7ebf), `also added support for OffsetDateTime` (d6d7e45).
  - fact: 5df5847, `truncate resolution of time objects to microseconds, since postgresql have microsecond resolution`, reads as a driver change, but changes only `UpdateObject310Test.java`.
  - inference: Recent commits on the base branch are single commits with a request number, such as `test: check if url is not for PostgreSQL (#1077)`, which suggests a squash merge, where one message has to carry the change.
- Proposed solution: Squash the branch into one commit, for example `feat: support java.time types in ResultSet.updateObject`. Its body lists the accepted classes per column type and says that an unsupported class now fails with a `PSQLException` (SQLState 42804) instead of a `ClassCastException`.
- Retest: The commit or squash message has a type prefix, names `java.time` support in `ResultSet.updateObject`, and states the accepted types and the changed exception.

## Older than this change

### F22 major, pre-existing: After a `java.sql.Time` is written to a `time` column, the result set can return a time that is an hour off, and `getObject(..., LocalTime.class)` throws (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1739-1743` · Confidence: medium

- Problem: The row buffer text carries a UTC offset that a `time` column does not store. The hour is wrong when the `Time` was built from an instant in daylight saving time, such as `new Time(System.currentTimeMillis())` in summer, or is a `PGTime` with a calendar in another zone. `LocalTime` fails for every `Time`.
- Evidence:
  - fact: Run without a server, with a `PgResultSet` over a proxied connection and JVM time zone Europe/Berlin: `Time.valueOf("10:00:00")` leaves `10:00:00+01` in the row buffer, and `getObject(2, LocalTime.class)` throws a `PSQLException` (`Bad value for type timestamp/date/time`), because `toLocalTime` calls `LocalTime.parse`.
  - fact: In the same probe, a `Time` built from the instant 2017-06-03 10:00 in Berlin leaves `10:00:00+02`, and `getTime` returns `09:00:00`. A row that holds the text `10:00:00` gives `10:00:00`.
  - fact: In the same probe, a `PGTime` for 10:00 with a UTC calendar leaves `11:00:00+01`, and `getTime` returns `11:00:00`. `setTime` binds the same value as `timetz` in the calendar's zone (`PgPreparedStatement.java:1290-1314`).
  - fact: The same probe gives the same row buffer text and the same results at the base 0d51370b.
  - inference: The server stores `10:00:00` in all three cases, since a `time` column drops the offset. No server was available to run it.
- Reproducer:

  ```java
  // JVM and session time zone Europe/Berlin; t is a time without time zone column
  long summer = Timestamp.valueOf("2017-06-03 10:00:00").getTime();
  rs.updateTime("t", new Time(summer));
  rs.updateRow();
  rs.getTime("t");                      // current: 09:00:00, expected: 10:00:00
  rs.getObject("t", LocalTime.class);   // current: PSQLException, expected: 10:00
  ```

- Proposed solution: Take the stored value from the server. Add `RETURNING` with the updated columns to the statements that `updateRow()` and `insertRow()` build, and copy the returned text into the row buffer. A `time` column then holds the time without an offset, and a `timetz` column holds it with one.
- Retest: With JVM and session time zone Europe/Berlin and a `time` column, write a `Time` built from 2017-06-03 10:00 local time, then `Time.valueOf("10:00:00")`, then a `PGTime` for 10:00 with a UTC calendar. After each `updateRow()`, `getTime` and `getObject(..., LocalTime.class)` return what a new query returns.
- Disposition: follow_up
- Follow-up: not filed

### F23 major, pre-existing: After a `PGobject` is written to a date or time column, the row buffer keeps the text that was sent, even where the server stores another value (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1708-1710` (outside the diff) · Confidence: medium

- Problem: This affects input the server evaluates, such as `tomorrow` or `now`, and a `timestamptz` value written to a `timestamp` column. The getters then throw or return a different time than the one stored.
- Evidence:
  - fact: Lines 1708-1710 copy `PGobject.getValue()` into the row buffer whatever the column type is.
  - fact: Run without a server, with a `PgResultSet` over a proxied connection and JVM time zone Europe/Berlin: a `PGobject` of type `date` with the value `tomorrow` leaves the text `tomorrow`, and `getDate` throws a `PSQLException` (`Bad value for type timestamp/date/time`) after the `UPDATE` was executed.
  - fact: In the same probe, a `PGobject` of type `timestamptz` with the value `2017-06-03 10:00:00+00` on a `timestamp` column gives `getObject(2, LocalDateTime.class)` = `2017-06-03T10:00`.
  - fact: The same probe gives the same results at the base 0d51370b.
  - inference: The server stores the next day's date in the first case and, with the session time zone Europe/Berlin, `2017-06-03 12:00:00` in the second. No server was available to run it.
- Reproducer:

  ```java
  // d is a date column
  PGobject day = new PGobject();
  day.setType("date");
  day.setValue("tomorrow");
  rs.updateObject("d", day);
  rs.updateRow();
  rs.getDate("d");
  // current:  PSQLException: Bad value for type timestamp/date/time
  // expected: the stored date
  ```

- Proposed solution: Take the stored value from the server. Add `RETURNING` with the updated columns to the statements that `updateRow()` and `insertRow()` build, and copy the returned text into the row buffer. The driver cannot evaluate the input forms the server accepts.
- Retest: Write a `PGobject` of type `date` with the value `tomorrow` to a `date` column, and one of type `timestamptz` with `2017-06-03 10:00:00+00` to a `timestamp` column with JVM and session time zone Europe/Berlin. After each `updateRow()`, the getters return what a new query returns.
- Disposition: follow_up
- Follow-up: not filed

### F24 major, pre-existing: When the query gives an updated column an alias, `updateRow()` throws after the `UPDATE`, or writes the new value into another column of the row buffer (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1704-1705` (outside the diff) · Confidence: high

- Problem: The update is stored under the table's column name, but its place in the row buffer is looked up by the query's column label. The defect affects every column type.
- Evidence:
  - fact: `updateValue` uses `md.getBaseColumnName(columnIndex)` as the key (`PgResultSet.java:3119`). `updateRowBuffer` passes that key to `findColumn`, whose index map holds `getColumnLabel()` (`createColumnNameIndexMap`).
  - fact: Run without a server, with a `PgResultSet` over a proxied connection: for `select id, d as x`, `updateObject(2, LocalDate.of(2017, 6, 3))` and `updateRow()` throw `The column name d was not found in this ResultSet.` after `UPDATE t SET "d" = ?` was executed.
  - fact: In the same probe, for `select id, a as b, b as a`, updating column 2 executes `UPDATE t SET "a" = ?`, but the result set then shows the new date in column 3 and the old one in column 2.
  - fact: In the same probe, for `select id, d, d as d2`, updating column 2 leaves the old date in `d2`.
  - fact: With a text value in the same three queries, the base 0d51370b gives the same exception and the same wrong columns. The lookup at line 1705 is unchanged.
- Reproducer:

  ```java
  ResultSet rs = stmt.executeQuery("SELECT id, d AS x FROM t");
  rs.next();
  rs.updateObject("x", LocalDate.of(2017, 6, 3));
  rs.updateRow();
  // current:  PSQLException: The column name d was not found in this ResultSet. (the UPDATE was executed)
  // expected: no exception, and x shows 2017-06-03
  ```

- Proposed solution: Find the row buffer positions by the base column name, the same name that `updateValue` uses as the key, and fill every position that shows that column. This is needed whether the driver computes the value or takes it from the server.
- Retest: For `SELECT id, d AS x`, updating `x` succeeds and `x` shows the new value. For `SELECT id, a AS b, b AS a`, updating column 2 changes column 2 of the result set and leaves column 3 as it was.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- No PostgreSQL server was available: whether the server accepts a date or timestamp value by assignment cast where the driver then rejects the Java class, how it converts a timestamptz parameter for a timestamp column, and which SQLState it returns for an integer in testWrongClass are inferred. A run against a server can confirm or change the severity of the findings that depend on them.
- No PostgreSQL server was available for the family sweep either: the offset the server adds to a time or timestamp without one, how it rounds to a column's precision, and whether it accepts a time that ends in a point (`10:00:00.`) are inferred. A run against a server can confirm or change the severity of F18 to F25.
