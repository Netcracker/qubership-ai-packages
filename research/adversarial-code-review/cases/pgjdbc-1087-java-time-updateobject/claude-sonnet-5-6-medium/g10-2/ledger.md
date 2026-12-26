# Review ledger: Add java.time support to ResultSet.updateObject

 · revision d6d7e45f13cd5f11300758de4646fa6011aa4324

Result: REQUEST_CHANGES (9 major, 7 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 198 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool ran, so nothing measured which changed lines a test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), family-sweep (DF1 (cached row after a write) swept; root-cause finding F18); skipped: security (no trust boundary, secret, or dependency changes), reliability (no timeout, retry, limit, or replaced mechanism), concurrency-lifecycle (no threads, locks, shared state, or resource ownership in the change), formats (no hand-written format changes), helm-charts (no Helm chart), agent-instructions (no instruction or decision record files), measurements (no tool: Maven build, mvn not available, cribro not applicable); failed: none
Not checked: With no PostgreSQL server, neither the new tests nor any write was run end to end, so what the server accepts, converts, or stores is inferred; no coverage or mutation measurement ran either

## Class C1: The cached row is built from the Java value, not from what the server stored

Root cause: updateRowBuffer re-creates the written row on the client by formatting and type-checking each value by its Java class after the statement has run, where F18 takes the written columns back from the server.

### F2 major: `updateRow()` and `insertRow()` write the row and then throw when the value's class differs from the column type, such as a `LocalDate` for a timestamp column. (architecture, result-fidelity, correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1771-1775` · Confidence: medium

- Problem: The type checks run while the local row is refreshed, after `executeUpdate()`. The caller is told the conversion is not supported although the server stored the value; the pending values stay set, and a retried `insertRow()` can insert a second row. `LocalDateTime` on a date column fails the same way. So do a `java.sql.Timestamp` on a time column and a `java.sql.Date` on a timestamp column, which failed at the base too.
- Evidence:
  - fact: `updateRow()` and `insertRow()` call `updateRowBuffer()` after `executeUpdate()`; `updateValues.clear()` follows it (PgResultSet.java:1389-1401).
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Paris), updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server: `LocalDate` on a timestamp column throws `conversion to 93 from java.time.LocalDate not supported`; `LocalDateTime` on a date column throws `conversion to 91 from java.time.LocalDateTime not supported`.
  - inference: The server accepts both pairs through its date/timestamp assignment casts, so the statement succeeds before the throw. A `String` with `stringtype=unspecified` would take the same path.
  - inference: At the base these inputs threw `ClassCastException` at the same point; the change, which adds java.time support, replaces that with an explicit rejection and keeps the order.
  - fact: Run at d6d7e45 and at the base 0d51370 (JDK 11, TZ=Europe/Berlin, updateRowBuffer() called by reflection, stubbed connection, real TimestampUtils, no server): a `Timestamp` on a time column and a `java.sql.Date` on a timestamp column throw `conversion to 92 from java.sql.Timestamp not supported` and `conversion to 93 from java.sql.Date not supported` at d6d7e45, and `ClassCastException` at the base.
- Reproducer:

  ```java
  // column 2 is timestamp without time zone
  rs.updateObject(2, LocalDate.of(2020, 1, 2));
  rs.updateRow();
  // head: PSQLException 42804 "conversion to 93 from java.time.LocalDate not supported"; the row already holds 2020-01-02 00:00:00
  // expected: success, or a failure that leaves the row unchanged
  ```

- Proposed solution: Reading back the written columns, as F18 asks, resolves this: no value is then judged by its Java class after the write. If F18 is deferred, this is deferred with it.
- Retest: `LocalDate` written to a timestamp column, and `LocalDateTime` written to a date column, through `updateRow()` and `insertRow()`: each either succeeds with the cached value equal to a new query, or throws and leaves the table unchanged.

### F3 major: After `updateRow()` with an `OffsetDateTime` on a `timestamp` column, or a `LocalDateTime` on a `timestamptz` column, the same result set can return a different time than the database stored. (correctness, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1764-1769` · Confidence: medium

- Problem: The server converts between the two types in the session time zone. The cached row keeps the caller's wall-clock time and offset for an `OffsetDateTime`, and the JVM default zone's offset for a `LocalDateTime`, so it differs when the session zone does not match them.
- Evidence:
  - fact: `setObject` binds `OffsetDateTime` as `Oid.TIMESTAMPTZ` (PgPreparedStatement.java:1389-1391), and `TimestampUtils.toLocalDateTime` has `// intentionally ignore time zone`.
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Paris), updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server: `2020-01-02T10:00+05:00` is cached as `2020-01-02 10:00:00+05`; `getObject(LocalDateTime.class)` gives `10:00` and `getTimestamp` gives `06:00`. `2020-06-30T23:00-07:00` gives `2020-06-30T23:00` against `2020-07-01 08:00`.
  - inference: PostgreSQL converts timestamptz to timestamp in the session TimeZone on assignment, so the database holds 06:00 in the first case. No server was available to run it.
  - fact: `setObject` binds `LocalDateTime` as `Oid.TIMESTAMP` (PgPreparedStatement.java:1385), and `TimestampUtils.toString(LocalDateTime)` appends the offset of `getDefaultTz()` (TimestampUtils.java:769-779).
  - inference: On a `timestamptz` column the server reads the bound timestamp in the session TimeZone, so after `SET TimeZone`, or a JVM default changed after connecting, the cached instant differs from the stored one. No server was available.
- Reproducer:

  ```java
  // JVM and session zone Europe/Paris, column 2 is timestamp without time zone
  rs.updateObject(2, OffsetDateTime.parse("2020-01-02T10:00+05:00"));
  rs.updateRow();
  rs.getObject(2, LocalDateTime.class); // now 2020-01-02T10:00; a new query returns 2020-01-02T06:00
  ```

- Proposed solution: Reading back the written columns, as F18 asks, resolves this. If F18 is deferred, this is deferred with it.
- Retest: With a session `TimeZone` of Europe/Paris, after `updateRow()` and `insertRow()`: `getObject(LocalDateTime.class)` on a timestamp column equals a new query's for `2020-01-02T10:00+05:00` and `2020-06-30T23:00-07:00`; and with a session `TimeZone` different from the JVM default, `getTimestamp()` on a `timestamptz` column equals a new query's for a `LocalDateTime`.

### F7 major: After `updateRow()` with a `LocalDateTime` on a `timestamp` column, the cached value carries a zone suffix, so `getString()`, and `getTimestamp()` with a calendar, differ from a new query. (correctness, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1764-1766` · Confidence: high

- Problem: The suffix overrides the caller's calendar: `getTimestamp(column, utcCalendar)` returns another instant, and `getTime(cal)` and `getDate(cal)` read the same string. An `OffsetDateTime` on a `timestamptz` column likewise keeps the caller's offset in `getString()`.
- Evidence:
  - fact: The Javadoc of `TimestampUtils.toString(LocalDateTime)` reads: "Formats {@link LocalDateTime} to be sent to the backend, thus it adds time zone. Do not use this method in {@link java.sql.ResultSet#getString(int)}".
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Paris), updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server: `LocalDateTime` 2020-01-02T10:00 is cached as `2020-01-02 10:00:00+01`. The `Timestamp` branch, unchanged in this respect, also appends a zone.
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Berlin, no server): for `LocalDateTime` 2020-01-02T10:00, `getTimestamp(1, utcCalendar)` on the cached row gives 1577955600000, while the text a new query returns, `2020-01-02 10:00:00`, gives 1577959200000. A `Timestamp` behaves the same at d6d7e45 and at the base; a `LocalDateTime` throws `ClassCastException` at the base.
  - inference: For a `timestamptz` column the server renders the session zone's offset, so a cached `2020-01-02 10:00:00+05` is the same instant with a different `getString()`.
- Reproducer:

  ```java
  rs.updateObject(2, LocalDateTime.of(2020, 1, 2, 10, 0));
  rs.updateRow();
  rs.getString(2); // now "2020-01-02 10:00:00+01"; a new query returns "2020-01-02 10:00:00"
  ```

- Proposed solution: Reading back the written columns, as F18 asks, resolves this. If F18 is deferred, this is deferred with it.
- Retest: After `updateRow()` and `insertRow()` with a `LocalDateTime` on a timestamp column, `getString()` and `getTimestamp(column, utcCalendar)` in a JVM not in UTC equal a new query's; so does `getString()` on a `timestamptz` column for an `OffsetDateTime` whose offset is not the session zone's.

### F18 major: `updateRow()` and `insertRow()` rebuild the written row on the client from each value's Java class; take the written columns back from the server instead. (architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1758-1769` · Confidence: high

- Problem: Type conversion, the session time zone, `timetz`/`time` and `timestamptz`/`timestamp` differences, and input normalization happen on the server, so the branches cache a wrong value for some inputs the server accepts, or reject them after the write.
- Evidence:
  - fact: The branches of `updateRowBuffer` format or reject each value by its Java class and `java.sql.Types` code: PgResultSet.java:1708-1800, with the formatting in `TimestampUtils`.
  - fact: Run at d6d7e45 and at the base 0d51370 (JDK 11, TZ=Europe/Berlin, updateRowBuffer() called by reflection, stubbed connection, real TimestampUtils, no server): at d6d7e45 the cached value is wrong or unreadable for `java.sql.Time`, fractions under a microsecond, `PGobject`, temporal values on a varchar column, and an aliased column; a `java.sql.Date` on a date column is cached as `2020-01-02 +01` at the base, and at d6d7e45 once the DATE condition accepts it.
  - fact: `refreshRow()` (PgResultSet.java:1258-1321) already takes the row from the server, and the driver supports PostgreSQL 8.2 and higher (README.md:16), which has `RETURNING`.
- Proposed solution: Let the server compute the row: run the `UPDATE` and `INSERT` of `updateRow()` and `insertRow()` with `RETURNING` for the written columns (and the generated key on insert), request text format, and copy the returned bytes into the row buffer; `updateRowBuffer` then formats no value and rejects none. Carry each pending value's column index, since `RETURNING` alone does not remove the lookup of base names as labels. Handle a statement that returns no row (a trigger that suppresses it), and note that a table rewritten by a rule without `RETURNING` would reject the statement. A re-select by primary key, as `refreshRow()` does, is the alternative, but needs the new key when the key changed or was generated.
  
  Sites: pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1705 (column lookup), :1710 (PGobject), :1721 (DATE from java.sql types), :1728 (LocalDate, right today), :1732 (DATE rejection), :1740 (Time), :1747 (LocalTime), :1751 (TIME rejection), :1759 (Timestamp), :1765 (LocalDateTime), :1768 (OffsetDateTime), :1772 (TIMESTAMP rejection), :1800 (other column types); pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:662 (fraction formatting). PgResultSet.java:1309 (refreshRow), :1015-1019 and :1396-1397 (copies of the buffer) are right.
- Retest: With a session `TimeZone` different from the JVM default, after `updateRow()` and `insertRow()` with `LocalDate`, `LocalTime`, `LocalDateTime`, and `OffsetDateTime` on date, time, timetz, timestamp, and timestamptz columns that accept them, `getString()` and the typed getters equal those of a new query.

### F19 major: After a `LocalTime` is written to a `timetz` column, the cached value has no offset, so the same result set can return a different instant than a new query. (correctness, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1746-1748` · Confidence: medium

- Problem: `getString()` always lacks the offset the server adds. `getTime()` is off by the DST difference when the session zone's offset on the day of the write differs from its offset on 1970-01-01, the date the driver uses to read a time without one.
- Evidence:
  - fact: `timetz` and `time` both map to `Types.TIME` (TypeInfoCache.java:85-86), so both reach PgResultSet.java:1747, which caches `toString(localTime)` without an offset.
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Berlin, updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server): `LocalTime` 10:00 on a `timetz` column is cached as `10:00:00`.
  - inference: The value is bound as `time` (PgPreparedStatement.java:1380) and PostgreSQL converts `time` to `timetz` with the session zone's current offset: in Europe/Berlin in summer it stores `10:00:00+02`, which `getTime()` reads as 08:00 UTC, while the cached `10:00:00` reads as 09:00 UTC. No server was available.
  - fact: At the base 0d51370 a `LocalTime` here throws `ClassCastException` after the statement has run; the change claims `java.time` support for `updateObject`.
- Reproducer:

  ```java
  rs.updateObject(2, LocalTime.of(10, 0));   // column 2: timetz, zone Europe/Berlin, in summer
  rs.updateRow();
  rs.getString(2);   // "10:00:00"; a new query returns "10:00:00+02"
  ```

- Proposed solution: Reading back the written columns, as F18 asks, resolves this; the driver cannot derive the server's offset reliably from the value. If F18 is deferred, this is deferred with it.
- Retest: On a `timetz` column, after `updateRow()` and `insertRow()` with a `LocalTime`, `getString()` and `getTime()` equal those of a new query.

## Findings without a class

### F1 major: The DATE branch of updateRowBuffer tests `instanceof Timestamp` instead of `instanceof Date`, so updating a date column with a `java.sql.Date` now throws after the row has been written. (correctness, compatibility, intent-scope, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720` · Confidence: high

- Problem: `updateDate()`, and `updateObject()` with a `java.sql.Date`, followed by `updateRow()` or `insertRow()` worked before this change. The caller is now told the write failed although the statement has run; `insertRow()` does not add the row to the result set, and a retry can insert it twice.
- Evidence:
  - fact: PgResultSet.java:1720 is `if (valueObject == null || valueObject instanceof Timestamp) {` and line 1724 casts `(Date) valueObject`; `Date` is `java.sql.Date` (line 43). At the base the cast had no type test.
  - fact: `updateRow()` runs `updateStatement.executeUpdate()` (line 1389) before `updateRowBuffer()` (line 1393); `insertRow()` does the same (lines 1001 and 1013).
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Paris), updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server: a `java.sql.Date` on a date column throws `PSQLException: conversion to 91 from java.sql.Date not supported`; a `Timestamp` passes the test and throws `ClassCastException`.
- Reproducer:

  ```java
  // updatable result set, column 2 is a date column
  rs.updateDate(2, java.sql.Date.valueOf("2020-01-02"));
  rs.updateRow();
  // base: returns
  // head: PSQLException "conversion to 91 from java.sql.Date not supported", after the UPDATE ran
  // expected: returns, and rs.getDate(2) is 2020-01-02
  ```

- Suggestion:

  ```java
              if (valueObject == null || valueObject instanceof Date) {
  ```

- Retest: On a date column, `updateDate(java.sql.Date)` followed by `updateRow()`, and separately by `insertRow()`, succeeds and `getDate()` on the same result set returns the value.

### F4 major: `testWrongClass` never reaches the new type checks: the server rejects the integer first, with the same SQLState. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:113-119` · Confidence: medium

- Problem: The test would pass with all three added `else` branches removed, and on the base commit.
- Evidence:
  - fact: `updateRow()` binds the value with `setObject` and runs `executeUpdate()` (PgResultSet.java:1389) before `updateRowBuffer()` (line 1393), where the checks are.
  - inference: `setObject` binds an `Integer` as int4, so PostgreSQL rejects the update of a date, time, or timestamp column with SQLState 42804, the state the test asserts. Not run: no server.
- Proposed solution: Make the test depend on the driver: use an input the server accepts and assert what only the driver produces. Which input that is depends on how F2 is resolved; if the driver keeps no check of its own, do not present this test as covering one.
- Retest: Each driver-side rejection that remains has a test that fails when it is removed; if none remains, `testWrongClass` is removed or documented as checking the server's rejection.

### F5 major: The `updateObject` test re-queries the row, so it never checks the value the change writes into the result set's row buffer. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:87-92` · Confidence: high

- Problem: The added production code only builds the local row that the same `ResultSet` returns after `updateRow()`; a wrong value from any of the four java.time branches leaves the test green.
- Evidence:
  - fact: The test closes the result set at line 88 and asserts on a new `SELECT` (lines 90-92).
  - fact: The java.time branches in `updateRowBuffer` assign only `rowBuffer[columnIndex]`; the database receives the value through `setObject`.
- Reproducer:

  ```java
  rs.updateRow();
  assertEquals(newValue, rs.getObject(2, newValue.getClass())); // missing
  ```

- Retest: A test that fails when one of the java.time branches in `updateRowBuffer` stores a different value, such as a constant date string.

### F20 major: A value with a fraction under one microsecond is cached as `10:00:00.` with a bare point, so `getTimestamp()` or `getTime()` on the same result set throws after the row was written. (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:662-677` (outside the diff) · Confidence: high

- Problem: It applies to `LocalTime`, `LocalDateTime`, `OffsetDateTime`, and `Timestamp` values with 1 to 999 ns past the second. The `java.time` cases are new with this change; a `Timestamp` fails the same way at the base.
- Evidence:
  - fact: `appendTime` writes `.` and six digits of `nanos / 1000`, then strips trailing zeros; with all six zero the `.` stays. `parseBackendTimestamp` rejects a `.` with no digits (`number()` throws on an empty range).
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Berlin, updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server): 500 ns is cached as `10:00:00.` (`2020-01-02 10:00:00.+01` for timestamps). `getTime()` for `LocalTime`, and `getTimestamp()` for `LocalDateTime` and `OffsetDateTime`, throw `Bad value for type timestamp/date/time`.
  - inference: The same string is bound to the statement; PostgreSQL accepts a bare decimal point, so the write succeeds and only the cached row is unreadable.
  - fact: At the base 0d51370 the same probe caches the same bare point for a `Timestamp`, and throws `ClassCastException` for the `java.time` values.
- Reproducer:

  ```java
  rs.updateObject(2, LocalDateTime.of(2020, 1, 2, 10, 0, 0, 500));   // timestamp column
  rs.updateRow();
  rs.getTimestamp(2);   // throws; expected 2020-01-02 10:00:00
  ```

- Proposed solution: Append the point only when the microseconds are not zero.
- Retest: After `updateRow()` with 500 ns on a timestamp column (`getTimestamp()`) and on a time column (`getTime()`), both return the value a new query does.

### F6 minor: No test updates a date column with a `java.sql.Date`, so nothing catches that the new DATE condition rejects it. (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720-1725` · Confidence: high

- Evidence:
  - fact: A search of pgjdbc/src/test for `updateDate` finds no call, and `UpdateObject310Test` passes only a `LocalDate` to its date column.
- Reproducer:

  ```java
  rs.updateDate(2, java.sql.Date.valueOf("2018-01-26"));
  rs.updateRow(); // head: PSQLException 42804
  assertEquals(java.sql.Date.valueOf("2018-01-26"), rs.getDate(2));
  ```

- Retest: A test that calls `updateDate` on a date column, then `updateRow()`, and reads the date from the same result set; it fails at d6d7e45.

### F8 minor: The new conversion errors name the target type as a `java.sql.Types` number, such as 91 or 93, and do not name the column. (correctness, naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1772-1774` · Confidence: high

- Problem: A reader has to look up `java.sql.Types` and cannot tell which of the updated columns failed. The DATE and TIME throws (lines 1732 and 1751) have the same form.
- Evidence:
  - fact: `GT.tr("conversion to {0} from {1} not supported", Types.TIMESTAMP, valueObject.getClass().getName())`.
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Paris), updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server: the message reads `conversion to 93 from java.time.LocalDate not supported`.
  - fact: PgPreparedStatement words this failure as `Cannot cast an instance of {0} to type {1}`, passing a name such as `Types.BLOB`; that message is already translated.
- Reproducer:

  ```java
  // column 2 is timestamp without time zone
  rs.updateObject(2, LocalDate.of(2020, 1, 2));
  rs.updateRow();
  // now: conversion to 93 from java.time.LocalDate not supported
  ```

- Proposed solution: For any of these checks that remains, name the type and the column: `Cannot cast an instance of java.time.LocalDate to type Types.TIMESTAMP for column timestamp_without_time_zone_column`. The longer format string is a new message key, so it shows in English until the translations are updated.
- Retest: Any driver error for an unsupported value on a date, time, or timestamp column names the type (not 91, 92, or 93) and the column.

### F9 minor: No test inserts a java.time value with `moveToInsertRow()`/`insertRow()`, the other caller of the changed row-buffer code. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:86-87` · Confidence: high

- Problem: `insertRow()` runs `updateRowBuffer()` too, so the new branches decide what an inserted row reads back as.
- Evidence:
  - fact: PgResultSet.java:1013 calls `updateRowBuffer()` from `insertRow()`; `UpdateObject310Test` calls only `updateRow()`.
- Retest: A test that does `moveToInsertRow()`, `updateObject` with a java.time value, `insertRow()`, and reads the value from that result set.

### F10 minor: The java.time cases use one ordinary value each and leave out infinity, BC dates, and `LocalTime.MAX`. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41-44` · Confidence: high

- Problem: The new branches put specially formatted strings for these values in the row buffer.
- Evidence:
  - fact: TimestampUtils.java:716-779 handles `MAX`/`MIN` and BC years separately; `data()` supplies only values derived from `now()`.
- Retest: Cases for an infinity value, a BC date, and `LocalTime.MAX`, read back from the updated result set.

### F11 minor: Both test Javadocs say "updateObject for timestamp columns" although the tests also run on date and time columns, and the report names the cases only `test[0]` to `test[3]`. (comments, tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:74-78` · Confidence: high

- Evidence:
  - fact: Lines 74-76 and 101-103 are the same comment, on `test` and on `testWrongClass`.
  - fact: `data()` covers timestamp, timestamptz, date, and time columns, and `@Parameterized.Parameters` (line 38) has no `name`.
- Proposed solution: Have each comment state what its test checks, or delete both; give the parameters a `name` with the column and value.
- Retest: Each test comment, if present, is true for all four rows and differs from the other; the test ids name the column.

### F13 minor: The Java 8 date and time documentation page does not say that these types can be written through an updatable `ResultSet`. (docs-pages)

no line · Confidence: high

- Evidence:
  - fact: docs/documentation/head/java8-date-time.md, Example 5.5, writes only with `st.setObject(1, localDate)`; the page does not mention `updateObject`.
- Retest: The page states that `updateObject` accepts the supported java.time types.

### F14 nit: The test inputs come from `now()`, so every run tests different values. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41-44` · Confidence: high

- Problem: A value that exposes a problem, such as one near midnight or a DST change, appears only by chance.
- Evidence:
  - fact: Lines 41-44 use `LocalDateTime.now()`, `OffsetDateTime.now()`, `LocalDate.now()`, and `LocalTime.now()`.
- Proposed solution: Use fixed literals, including one with a non-zero microsecond part.
- Retest: `data()` holds literal values.

### F17 nit: The `valueObject == null ||` checks in the three new guards can never be true. (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720` · Confidence: high

- Evidence:
  - fact: `updateValue` turns `null` into a `NullObject` (PgResultSet.java, `updateValue` and `updateNull`), a `PGobject` that the first branch of `updateRowBuffer` handles; the only other `updateValues.put` stores the boxed OID (line 1008). The same checks are at lines 1739 and 1758.
- Retest: No `valueObject == null` check remains in the DATE, TIME, and TIMESTAMP cases.

## Class C2: A one-off test table helper

Root cause: The change adds createTableWithPrimaryKey as a copy of createTable instead of passing the key column to the existing helper.

### F15 nit: `createTableWithPrimaryKey` copies `TestUtil.createTable`; pass the key column in the `columns` argument instead. (simplicity)

`pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:396-410` · Confidence: high

- Evidence:
  - fact: `createTable(con, table, columns)` (TestUtil.java, above the new helper) does the same drop and create; the new helper has one caller, UpdateObject310Test.java:51.
- Retest: `UpdateObject310Test` creates its table with an existing helper.

### F16 nit: The comment on `createTableWithPrimaryKey` does not say that it drops an existing table and adds a `<table>_id SERIAL PRIMARY KEY` column. (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:393-397` · Confidence: high

- Problem: A caller cannot know the key column's name without reading the body.
- Evidence:
  - fact: The comment says "Helper - creates a test table for use by a test with a primary key"; line 401 calls `dropTable` and line 404 builds `table + "_id SERIAL PRIMARY KEY, "`.
- Proposed solution: Removing the helper, as F15 asks, removes this comment. If the helper stays, say that it drops the table first and adds the `<table>_id` key ahead of `columns`.
- Retest: The helper is gone, or its comment names the generated key column and the drop.

## Held until the code is settled

### F12 minor: Squash the eleven work-in-progress commits into one with a `feat:` subject in the CONTRIBUTING.md format. (change-description)

no line · Confidence: medium

- Problem: The repository generates its changelog from commit messages, and these record development steps.
- Evidence:
  - fact: CONTRIBUTING.md, Git Commit Guidelines: "we use the git commit messages to **generate the change log**"; the header is `<type>: <subject>`, and "Any line of the commit message cannot be longer 100 characters!"
  - fact: None of the eleven subjects has a type. The range holds fixups such as "fixed checkstyle again" (34f7ebf), and the c08ec83 subject is over 100 characters.
  - fact: 5df5847 says "truncate resolution of time objects to microseconds" but changes only UpdateObject310Test.java.
  - inference: CONTRIBUTING.md does not say that pull requests are squash-merged.
- Proposed solution: For example `feat: support java.time values in ResultSet.updateObject`, with a body that names `LocalDate`, `LocalTime`, `LocalDateTime`, and `OffsetDateTime`.
- Retest: The history to be merged has one commit per logical change, each with a `<type>: <subject>` header that describes its diff, and no checkstyle or review fixups.

## Older than this change

### F21 major, pre-existing: After `updateTime()` and `updateRow()`, `getObject(column, LocalTime.class)` on the same row throws, because the cached time carries a zone suffix. (correctness, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1739-1743` · Confidence: high

- Problem: `insertRow()` is affected the same way. `getString()` also returns `10:00:00+01` where a `time` column holds `10:00:00`. With a `PGTime` that has its own calendar, the cached time of day is not even the stored one: it is rendered in the JVM zone, while the statement binds it in the value's calendar.
- Evidence:
  - fact: PgResultSet.java:1740-1743 caches `toString(getDefaultCalendar(), (Time) valueObject)`, which appends the zone; `TimestampUtils.toLocalTime` parses with `LocalTime.parse(s)`, which takes no offset.
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Berlin, updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server): `Time` 10:00 on a time column is cached as `10:00:00+01` and `getObject(LocalTime.class)` throws `Bad value for type timestamp/date/time`. A `PGTime` for the same instant with a UTC calendar is cached the same way.
  - inference: `PgPreparedStatement.setTime` binds that `PGTime` as `TIMETZ` rendered in UTC (`09:00:00+00`), and a `time` column drops the zone, so the database would hold 09:00 while the row buffer says 10:00. No server was available.
  - fact: The `java.sql.Time` path is the same at the base 0d51370, and the same probe run there gives the same cached string and the same exception.
- Reproducer:

  ```java
  rs.updateTime(2, Time.valueOf("10:00:00"));   // column 2: time without time zone
  rs.updateRow();
  rs.getObject(2, LocalTime.class);   // throws; expected 10:00
  rs.getString(2);                    // "10:00:00+01"; a new query returns "10:00:00"
  ```

- Proposed solution: Cache what the server stored for the column, for instance as the statement returns it with `RETURNING`. Leaving the zone off for a `time` column alone would not correct a `PGTime` that has its own calendar.
- Retest: On a `time` column, after `updateRow()` and after `insertRow()` with a `java.sql.Time`, `getObject(LocalTime.class)` and `getString()` equal those of a new query; so does `getTime()` for a `PGTime` with a UTC calendar in a JVM that is not in UTC.
- Disposition: follow_up
- Follow-up: not filed

### F22 major, pre-existing: A `PGobject` written to a date or time column is cached as its input string, so the same result set can return another time than the server stored, or fail to read it. (correctness, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1708-1710` (outside the diff) · Confidence: medium

- Problem: The server normalizes its input: a `timestamp` column ignores an offset, and words such as `today` become a date.
- Evidence:
  - fact: PgResultSet.java:1708-1710 copies `PGobject.getValue()` into the row buffer for every column type.
  - fact: `setPGobject` binds the string with the OID of the object's type (PgPreparedStatement.java:456-470).
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Berlin, updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server): a `timestamp` PGobject `2020-01-02 10:00:00+05` is cached verbatim and `getTimestamp()` gives 06:00 local; a `date` PGobject `today` is cached as `today`.
  - inference: PostgreSQL stores 10:00 for the first (a timestamp input drops the zone) and the current date for the second, which `getDate()` cannot parse from the cached `today`.
  - fact: The `PGobject` branch is unchanged from the base 0d51370, where the same probe caches the same strings.
- Reproducer:

  ```java
  PGobject o = new PGobject();
  o.setType("timestamp");
  o.setValue("2020-01-02 10:00:00+05");
  rs.updateObject(2, o);   // timestamp column, JVM and session Europe/Berlin
  rs.updateRow();
  rs.getTimestamp(2);      // 06:00; a new query returns 10:00
  ```

- Proposed solution: Cache what the server stored for the column, for instance as the statement returns it with `RETURNING`.
- Retest: After `updateRow()` with a `timestamp` PGobject carrying an offset, and with a `date` PGobject `today`, `getTimestamp()` and `getDate()` equal those of a new query.
- Disposition: follow_up
- Follow-up: not filed

### F23 major, pre-existing: A date or time value written to a text column is cached as its Java `toString()`, which differs from what the server stored. (correctness, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1799-1800` (outside the diff) · Confidence: medium

- Problem: `getString()` after `updateRow()` or `insertRow()` returns text the database does not hold; for an `OffsetDateTime` it shows another local time.
- Evidence:
  - fact: PgResultSet.java:1800 caches `String.valueOf(valueObject)` for every type without a branch.
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Berlin, updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server): on a varchar column `LocalDateTime` is cached as `2020-01-02T10:00`, `OffsetDateTime` as `2020-01-02T10:00+05:00`, `LocalTime` as `10:00`, `Timestamp` as `2020-01-02 10:00:00.0`, `java.sql.Time` as `10:00:00`.
  - inference: The server assigns the bound value to the column as `2020-01-02 10:00:00`, a session-zone rendering such as `2020-01-02 06:00:00+01`, `10:00:00`, and, for `Timestamp` and `Time`, which are bound untyped, the driver's literal with its zone suffix. No server was available. `LocalDate` matches.
  - fact: The default branch is unchanged, and the same probe at the base 0d51370 caches the same strings for all these classes.
- Reproducer:

  ```java
  rs.updateObject(2, LocalDateTime.of(2020, 1, 2, 10, 0));   // column 2: varchar
  rs.updateRow();
  rs.getString(2);   // "2020-01-02T10:00"; a new query returns "2020-01-02 10:00:00"
  ```

- Proposed solution: Cache what the server stored for the column, for instance as the statement returns it with `RETURNING`; the driver cannot reproduce the server's session-zone rendering from the value.
- Retest: On a varchar column, after `updateRow()` with a `LocalDateTime`, a `LocalTime`, and a `Timestamp`, `getString()` equals `getString()` from a new query.
- Disposition: follow_up
- Follow-up: not filed

### F24 major, pre-existing: `updateRowBuffer` looks each written base column name up as a result label, so with column aliases it throws after the write or caches the value under another column. (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1704-1705` (outside the diff) · Confidence: high

- Problem: `updateValue` keys pending values by base column name. With `SELECT id, d AS x` the refresh fails although the statement ran; where an alias equals another column's name, such as `d1 AS d2, d2 AS d1`, the value is cached in the wrong column without an error. With the default column sanitiser, quoted names that differ only in case can collide the same way.
- Evidence:
  - fact: PgResultSet.java:3119 puts `md.getBaseColumnName(columnIndex)`; line 1705 calls `findColumn(entry.getKey())`, which searches the labels case-insensitively.
  - fact: Run at d6d7e45 (JDK 11, TZ=Europe/Berlin, updateRowBuffer() called by reflection on a PgResultSet with a stubbed connection and a real TimestampUtils, no server): a column labelled `x` with a pending value under `c` throws `The column name c was not found in this ResultSet.` from updateRowBuffer().
  - inference: The swapped-alias case follows from the same lookup.
  - fact: The lookup is unchanged, and the same probe at the base 0d51370 throws the same message.
- Reproducer:

  ```java
  // SELECT id, d AS x FROM t
  rs.updateObject("x", LocalDate.of(2020, 1, 2));
  rs.updateRow();   // the UPDATE runs, then "The column name d was not found"
  ```

- Proposed solution: Carry the column index with each pending value, or map base names to indexes, so that the refresh never goes through labels.
- Retest: `updateRow()` on an aliased date column returns and `getDate()` gives the written value; with two date columns whose aliases are swapped, each column reads back its own value.
- Disposition: follow_up
- Follow-up: not filed
