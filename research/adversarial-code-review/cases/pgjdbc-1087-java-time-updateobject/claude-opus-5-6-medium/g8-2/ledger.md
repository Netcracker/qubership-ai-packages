# Review ledger: Support java.time objects in ResultSet.updateObject

0d51370b68cd26ccfa92b0bae4a66da1015cf9ee..d6d7e45f13cd5f11300758de4646fa6011aa4324 · revision d6d7e45f13cd5f11300758de4646fa6011aa4324

Result: REQUEST_CHANGES (6 major, 8 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 198 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation report names the changed lines that no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), family-sweep (updated-row-value: 20 sites, 13 wrong; root-cause finding F18); skipped: concurrency-lifecycle (no thread, lock, shared state, or resource ownership changed), security (no trust boundary, secret, or dependency changed; values still pass through the connection's encoder as before), reliability (no timeout, retry, limit, or replaced mechanism), formats (no hand-written format changed), helm-charts (no Helm chart in the change), agent-instructions (no instructions or decision record in the change), measurements (no coverage or mutation tool applies: the build is Maven only, mvn is not installed, and the project configures none); failed: none
Not checked: The change was not checked against a PostgreSQL server: neither the new tests nor the existing suite ran, because no server and no Maven were available, so what the server casts, rounds, or rejects is taken from its documented behavior; No coverage or mutation measurement ran, because the project configures no such tool and Maven was not installed, so which changed lines the tests execute was judged by reading; The JDBC 4.0 and 4.1 builds (Java 6 and 7), which leave out the java.time branches, were not compiled with their own toolchains

## Class C1: The tests do not check what `updateRowBuffer()` writes or refuses

Root cause: The tests check what the server does with the statement, while the change alters only the row that the ResultSet holds afterwards.

### F4 major: `testWrongClass` passes without this change, because the server rejects the Integer before the new type check runs (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:109-119` · Confidence: medium

- Problem: The new branches that throw `DATATYPE_MISMATCH` have no test: they can be removed, and this test stays green.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1389-1393: `updateRow()` runs `updateStatement.executeUpdate()` before `updateRowBuffer()`, which holds the new checks.
  - fact: `PgPreparedStatement` binds 23 as `Oid.INT4`, and `PSQLState.DATATYPE_MISMATCH` is `42804`, PostgreSQL's own code for a column of one type assigned an expression of another.
  - inference: PostgreSQL has no cast from integer to date, time, timestamp, or timestamptz, so the UPDATE itself fails with SQLState 42804, at the base as well. No server was available to run this.
- Reproducer:

  ```java
  // timestamp_without_time_zone_column; the server casts date to timestamp, so the UPDATE succeeds
  rs.updateObject(2, LocalDate.of(2018, 1, 26));
  rs.updateRow();
  // base: ClassCastException
  // head: PSQLException with SQLState 42804 from updateRowBuffer()
  ```

- Proposed solution: Use values that the server accepts and the driver's check refuses: a `LocalDateTime` for the date and time columns, a `LocalDate` for the timestamp columns. Also assert the value a new SELECT returns after the exception.
- Retest: A test of an unsupported class fails when the `else` branches of `updateRowBuffer()` are removed, for a date, a time, and a timestamp column, and asserts the stored value after the exception.
- Introduced by: 9c089c156801fc2465240b0762cc29fda0820b76

### F5 major: The round-trip test never reads the updated ResultSet, so no test checks the value that this change writes into the row (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:86-92` · Confidence: high

- Problem: The test closes `rs` and queries again, so its assertion checks the UPDATE statement, which this change does not touch. Wrong text in the updated row passes as long as nothing throws.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1717-1776: every changed line of the driver is in `updateRowBuffer()`, which fills the row that `rs` shows after `updateRow()`.
  - fact: Run over a stubbed connection in Europe/Berlin, the reproducer's `getString` returns `2018-01-26 10:00:00+01`, which this test does not notice.
- Reproducer:

  ```java
  // column 2 is timestamp without time zone; JVM time zone Europe/Berlin
  rs.updateObject(2, LocalDateTime.of(2018, 1, 26, 10, 0));
  rs.updateRow();
  assertEquals(LocalDateTime.of(2018, 1, 26, 10, 0), rs.getObject(2, LocalDateTime.class));
  assertEquals("2018-01-26 10:00:00", rs.getString(2));
  // current: 2018-01-26 10:00:00+01
  ```

- Proposed solution: Before closing `rs`, assert `getObject` and `getString` on it, and compare `getString` with what the new query returns.
- Retest: The test fails when the text written into the row for any one of `LocalDate`, `LocalTime`, `LocalDateTime`, or `OffsetDateTime` is replaced by another valid value.
- Introduced by: 51e4b6b5f409f9899dee4aba80f5d96e9bea44de

### F6 minor: No test updates a date or time column with `java.sql.Date` or `java.sql.Time`, although the change puts a type check in front of both (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720-1724` · Confidence: high

- Problem: The suite stays green although the DATE check refuses `java.sql.Date`.
- Evidence:
  - fact: A search of pgjdbc/src/test finds no call to `updateDate` or `updateTime`; `updateTimestamp` is called once, in UpdateableResultTest.java:197.
- Reproducer:

  ```java
  rs.updateDate("date_column", java.sql.Date.valueOf("2018-01-26"));
  rs.updateTime("time_column", java.sql.Time.valueOf("10:11:12"));
  rs.updateRow();
  assertEquals(java.sql.Date.valueOf("2018-01-26"), rs.getDate("date_column"));
  assertEquals(java.sql.Time.valueOf("10:11:12"), rs.getTime("time_column"));
  ```

- Proposed solution: Add a case for each class to `UpdateableResultTest`, which also runs on Java versions without java.time.
- Retest: A test updates a date column with a `java.sql.Date` and a time column with a `java.sql.Time`, reads both back from the updated ResultSet, and fails with the DATE check of this revision.

### F7 minor: `insertRow()` with java.time values has no test, although it goes through the same changed code (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:82-92` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1001-1015: `insertRow()` runs the INSERT, calls `updateRowBuffer()`, and adds the row buffer to the ResultSet as a new row.
  - fact: The only test of a date or time value on the insert row is in UpdateableResultTest.java:194-199, with a `java.sql.Timestamp`.
- Proposed solution: Add a test over the same parameters that calls `moveToInsertRow()`, `updateObject`, and `insertRow()`, and reads the inserted row from the same ResultSet.
- Retest: A test inserts each of the four java.time types through `insertRow()` and reads the value back from that ResultSet; without the java.time branches of `updateRowBuffer()` it fails.

## Class C4: `updateRowBuffer()` accepts or refuses a date or time value by its Java class alone, and after the statement has run

Root cause: The driver computes the row from the Java class and the `java.sql.Types` code after the statement, instead of from what the server stored; F18 names the mechanism that removes this, and here the pairs have to be checked against the column's exact type before the statement runs.

### F1 major: Updating a date column with a `java.sql.Date` now throws a PSQLException, because the DATE branch tests for `Timestamp` instead of `Date` (correctness,compatibility,intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720` · Confidence: high

- Problem: `updateDate` and `updateObject` with a `java.sql.Date`, followed by `updateRow()` or `insertRow()`, worked before this change. The exception comes after the UPDATE or INSERT has run, so with autocommit on the row is changed although the call fails.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720 reads `if (valueObject == null || valueObject instanceof Timestamp) {`, and the branch casts with `(Date) valueObject` (line 1724). `Date` is `java.sql.Date`, which `java.sql.Timestamp` does not extend.
  - fact: `updateDate` and `updateRow()` on a date column, run over a stubbed connection: the base stores the value and reads it back as 2018-01-26; the head throws `conversion to 91 from java.sql.Date not supported` (SQLState 42804) after `executeUpdate()`.
  - fact: A `Timestamp` on a date column passes the check and fails the cast with a ClassCastException, as it did at the base.
  - fact: No test under pgjdbc/src/test calls `ResultSet.updateDate`, so the existing suite does not show the break.
  - fact: With the suggested line, `getDate` and `getObject(col, LocalDate.class)` return 2018-01-26 again. `getString` returns `2018-01-26 +01`, as it did at the base; F21 reports that. Run over a stubbed connection, JVM time zone Europe/Berlin.
- Reproducer:

  ```java
  // date_column is of type date
  rs.updateDate("date_column", java.sql.Date.valueOf("2018-01-26"));
  rs.updateRow();
  // current:  PSQLException: conversion to 91 from java.sql.Date not supported
  // expected: no exception, and rs.getDate("date_column") returns 2018-01-26
  ```

- Suggestion:

  ```java
              if (valueObject == null || valueObject instanceof Date) {
  ```

- Retest: On a date column, `updateDate` and `updateObject` with a `java.sql.Date`, each followed by `updateRow()` and by `insertRow()`, succeed, and `getDate` returns the value. A `java.sql.Timestamp` on the same column does not end in a ClassCastException.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

### F2 major: After an `OffsetDateTime` update of a `timestamp` column, or a `LocalDateTime` update of a `timestamptz` column, the result set can return a different time than the database stored (correctness,result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1764-1769` · Confidence: medium

- Problem: The first happens when the value's offset differs from the session time zone's offset at that instant. The second happens for a local time that occurs twice when daylight saving time ends, and for every value where the session's time zone is not the JVM's. Both last until the row is read again. For a `LocalDateTime` in a `timestamp` column the local time is right, but the row carries an offset that the column type does not have, which shows in `getString` and shifts `getTimestamp` with a calendar.
- Evidence:
  - fact: `TypeInfoCache` maps both `timestamp` and `timestamptz` to `Types.TIMESTAMP`, so these branches serve both. They store the text that is sent to the server: the value's own local time and offset, or for a `LocalDateTime` the JVM's offset.
  - fact: `TimestampUtils.toLocalDateTime(String)` drops the offset: `// intentionally ignore time zone`.
  - fact: On a timestamp column: for `2018-01-26T12:00+05:00`, `getString` returns `2018-01-26 12:00:00+05` and `getObject(col, LocalDateTime.class)` returns 2018-01-26T12:00. For `LocalDateTime` 2018-01-26T12:00, `getString` returns `2018-01-26 12:00:00+01`, and `getTimestamp` with a UTC calendar returns 11:00Z, against 12:00Z for the text `2018-01-26 12:00:00`. Run over a stubbed connection, JVM time zone Europe/Berlin. The base throws a ClassCastException for both classes.
  - fact: On a timestamptz column, for `LocalDateTime` 2018-10-28T02:30, `getObject(col, OffsetDateTime.class)` returns 2018-10-28T00:30Z, against 01:30Z for the text `2018-10-28 02:30:00+01`. For 2018-01-26T12:00 it returns 11:00Z, where a session in UTC stores 12:00Z. Run over a stubbed connection, JVM time zone Europe/Berlin.
  - fact: On a timestamptz column an `OffsetDateTime` keeps its instant in every typed getter; only `getString` shows the value's own offset, `2018-01-26 12:00:00+05`. Run over a stubbed connection, JVM time zone Europe/Berlin.
  - fact: The Javadoc of `TimestampUtils.toString(LocalDateTime)` says: `Do not use this method in {@link java.sql.ResultSet#getString(int)}`. `getString` returns the text that this branch stores.
  - fact: `PgPreparedStatement` binds an `OffsetDateTime` as `Oid.TIMESTAMPTZ` and a `LocalDateTime` as `Oid.TIMESTAMP`.
  - inference: PostgreSQL converts between the two types in the session time zone when it assigns the value, and takes standard time for an ambiguous local time, whereas `LocalDateTime.atZone` takes the earlier offset. So it stores 2018-01-26 08:00:00 in the first case and 2018-10-28 02:30:00+01 in the second. No server was available to run this.
- Reproducer:

  ```java
  // JVM and session time zone Europe/Berlin
  // ts is timestamp without time zone, tstz is timestamp with time zone
  rs.updateObject("ts", OffsetDateTime.parse("2018-01-26T12:00:00+05:00"));
  rs.updateObject("tstz", LocalDateTime.of(2018, 10, 28, 2, 30));
  rs.updateRow();
  rs.getObject("ts", LocalDateTime.class);
  // current:  2018-01-26T12:00
  // expected: 2018-01-26T08:00, the value a new SELECT returns, or the update is refused
  rs.getObject("tstz", OffsetDateTime.class);
  // current:  2018-10-28T00:30Z
  // expected: 2018-10-28T01:30Z, the value a new SELECT returns, or the update is refused
  ```

- Proposed solution: Decide by the column's exact type, not by its `java.sql.Types` code. docs/documentation/head/java8-date-time.md pairs `LocalDateTime` with `TIMESTAMP [ WITHOUT TIMEZONE ]` and `OffsetDateTime` with `TIMESTAMP WITH TIMEZONE`. Refuse the two other pairs before the statement is sent, which needs the order F3 asks for: with the current order the value would be stored first. Write a `LocalDateTime` into a `timestamp` column without an offset. Converting with the JVM's time zone is not enough to accept the other pairs, since the application can change the session's time zone. The offset that `getString` shows for an `OffsetDateTime` in a `timestamptz` column can wait for F18.
- Retest: With session and JVM time zone Europe/Berlin, a timestamp column is updated with `OffsetDateTime` 2018-01-26T12:00+05:00 and with 2018-01-26T10:00Z, and a timestamptz column with `LocalDateTime` 2018-10-28T02:30 and, after `SET TIME ZONE 'UTC'`, with 2018-01-26T12:00. After `updateRow()`, `getObject` with `LocalDateTime.class` on the timestamp column and with `OffsetDateTime.class` on the timestamptz column equals what a new SELECT returns, or the update is refused and the table is unchanged. For `LocalDateTime` 2018-01-26T12:00 on the timestamp column, `getString(col)` and `getTimestamp(col, utcCalendar)` equal what a new SELECT returns.

### F3 major, pre-existing: `updateRow()` and `insertRow()` reject an unsupported class only after the statement has run, so the caller gets an exception for a value the database has stored (correctness,least-surprise,architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1731-1735` · Confidence: medium

- Problem: This happens for a value that the server accepts and the type check does not, such as a `LocalDateTime` for a date column or a `LocalDate` for a timestamp column. With autocommit on, the row is changed or added while the result set does not show it. The refused value also stays pending: after `next()`, an `updateRow()` for another column writes it into the next row too.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1389-1393: `updateRow()` runs `updateStatement.executeUpdate();` and only then calls `updateRowBuffer();`, which holds the type checks. `insertRow()` has the same order, with `updateRowBuffer();` at line 1013.
  - fact: Run over a stubbed connection that records `executeUpdate()`: for `LocalDateTime` on date and time columns, and for `LocalDate` and `java.sql.Date` on a timestamp column, the statement runs first and the exception follows. The base has the same order and throws a ClassCastException there; the head throws a PSQLException with SQLState 42804.
  - fact: After `updateRow()` has thrown for a `LocalDateTime` on the date column of row 1, `next()`, `updateInt` on another column, and `updateRow()` bind the refused 2018-01-26T12:00 again, together with the new int, execute the UPDATE of row 2, and throw again. The base does the same with its ClassCastException. `next()` does not clear `updateValues`. Run over a stubbed connection, JVM time zone Europe/Berlin.
  - fact: `PgPreparedStatement.setObject(int, Object)` binds a `LocalDateTime` as `Oid.TIMESTAMP` and a `LocalDate` as `Oid.DATE`, without looking at the column type.
  - fact: Moving `updateRowBuffer()` ahead of `executeUpdate()` is not enough on its own. After one successful `updateRow()`, `rowBuffer` is the array that `rows` holds (`rows.set(current_row, rowBuffer);`, line 1397). When the server then refused a second update of the same row, the result set showed the refused value after `next()` and `previous()`; with a copy of `this_row` as the buffer it showed the stored one. Run over a stubbed connection, JVM time zone Europe/Berlin.
  - inference: PostgreSQL casts timestamp to date and to time, date to timestamp, and timestamptz to date, time, and timetz on assignment, so it stores these values, and an `OffsetDateTime` on a date, time, or timetz column as well. No server was available to run this.
- Reproducer:

  ```java
  // autocommit on; date_column holds 2003-01-01
  rs.updateObject("date_column", LocalDateTime.of(2018, 1, 26, 10, 0));
  rs.updateRow();
  // current:  PSQLException "conversion to 91 from java.time.LocalDateTime not supported",
  //           but the table now holds 2018-01-26
  // expected: an exception leaves the table unchanged
  ```

- Proposed solution: Convert the values, with their type checks, before `executeUpdate()`, into a fresh copy of the current row that becomes the row only after the statement succeeds. In `updateRow()`, set `rowBuffer` to a copy of `this_row`, call `updateRowBuffer()`, and then run the statement; without the copy, an update that the server refuses would show in the result set. In `insertRow()`, call `updateRowBuffer()` before the INSERT, and write the generated OID into the row buffer after it, since it is not known earlier.
- Retest: With autocommit on, `updateObject` with a `LocalDateTime` on a date column, and with a `LocalDate` on a timestamp column, followed by `updateRow()`, either succeeds and the result set shows the stored value, or throws and a separate SELECT returns the old value. After such an exception, `next()`, an update of another column, and `updateRow()` do not write the refused value into the next row. `insertRow()` adds no row when it throws. A second `updateRow()` on a row that the server refuses, such as for a CHECK constraint, leaves the result set with the value of the first, also after `next()` and `previous()`. On a table with OIDs, `insertRow()` still puts the generated OID into the result set.
- Disposition: extend_scope
- Follow-up: not filed

### F19 major: After a `LocalTime` update of a `timetz` column, the row has no offset, so `getString` and in summer also `getTime` differ from the stored value (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1746-1748` · Confidence: medium

- Problem: `getTime` reads the missing offset as the JVM's offset on 1970-01-01, while the server adds the session's current offset.
- Evidence:
  - fact: `TypeInfoCache` maps `timetz` to `Types.TIME`, so this branch serves `timetz` columns as well as `time` columns. `TimestampUtils.toString(LocalTime)` writes no offset.
  - fact: For `LocalTime` 12:00 the row holds `12:00:00`, and `getTime` returns 12:00:00. For the stored text `12:00:00+02` `getTime` returns 11:00:00. Run over a stubbed connection, JVM time zone Europe/Berlin. The same getters were run on the text a new SELECT returns. The base throws a ClassCastException for this class.
  - inference: `LocalTime` is bound as `Oid.TIME`, and PostgreSQL casts time to timetz with the session's current offset, +02 in Berlin in summer. No server was available to run this.
- Reproducer:

  ```java
  // run in July; JVM and session time zone Europe/Berlin; ttz is time with time zone
  rs.updateObject("ttz", LocalTime.of(12, 0));
  rs.updateRow();
  rs.getString("ttz");
  // current:  12:00:00
  // expected: 12:00:00+02, the value a new SELECT returns
  ```

- Proposed solution: F2 asks to decide by the column's exact type and to refuse the undocumented pairs before the statement is sent; that decision has to cover this branch too, since docs/documentation/head/java8-date-time.md pairs `LocalTime` only with `TIME [ WITHOUT TIMEZONE ]`. If F2 is resolved in another way, this branch has to stop accepting `timetz` columns until the row can hold the server's value.
- Retest: For a timetz column updated with `LocalTime` 12:00, `getString` and `getTime` equal those of a new SELECT, both with a session offset equal to the JVM's 1970 offset and with one that differs, or the update is refused with the table unchanged.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

### F20 major: For a column with a declared precision, such as `timestamp(0)` or `time(3)`, a java.time update leaves the fraction in the row that the server rounded off (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1764-1769` · Confidence: medium

- Problem: This affects `LocalTime`, `LocalDateTime`, and `OffsetDateTime`. The rounding can carry into the second, minute, or day.
- Evidence:
  - fact: The branches format the value with up to six fractional digits; nothing in `updateRowBuffer` reads the column's type modifier.
  - fact: `LocalDateTime` 2018-01-26T12:00:00.6 reads back as 12:00:00.600 from the row, and `LocalTime` 12:00:00.6 and `OffsetDateTime` keep their fraction the same way. Run over a stubbed connection, JVM time zone Europe/Berlin. The same getters were run on the text a new SELECT returns.
  - fact: The base throws a ClassCastException for these classes. For a `java.sql.Timestamp` with .6 s on such a column, the base and the head both keep `.6` in the row, so that part is older than this change. Run over a stubbed connection, JVM time zone Europe/Berlin.
  - inference: PostgreSQL rounds to the declared precision on assignment, so a `timestamp(0)` column stores 2018-01-26 12:00:01. No server was available to run this.
- Reproducer:

  ```java
  // ts0 is timestamp(0) without time zone
  rs.updateObject("ts0", LocalDateTime.of(2018, 1, 26, 12, 0, 0, 600000000));
  rs.updateRow();
  rs.getObject("ts0", LocalDateTime.class);
  // current:  2018-01-26T12:00:00.600
  // expected: 2018-01-26T12:00:01, the value a new SELECT returns
  ```

- Proposed solution: Name the limit in the message of the merged change, whose body F13 asks to list the supported pairs: on a column with a declared precision, the row keeps the unrounded value until it is read again. F18 gives the rounded value for these classes and for `java.sql.Timestamp`. Repeating the server's rounding in the driver is more than this change needs: it has to carry into the date and turn 23:59:59.6 on `time(0)` into `24:00:00`.
- Retest: Either the getters return what a new SELECT returns after `updateRow()` with a fraction of .6 s on `timestamp(0)`, and of .0006 s on `time(3)`, or the message of the merged change says that the row keeps the unrounded fraction on a column with a declared precision.

## Class C2: The unsupported-conversion error is written three times, each with a type number

Root cause: Each case builds the exception itself from its `Types` constant instead of from the column that failed.

### F8 minor: The new error names the column type by its `java.sql.Types` number and does not name the column (naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1732-1734` · Confidence: high

- Problem: The reader of `conversion to 93 from java.time.LocalDate not supported` has to look up 93, which stands for both timestamp and timestamptz, and cannot tell which column failed when a row update sets several. The TIME and TIMESTAMP branches have the same form.
- Evidence:
  - fact: Rendered by running the head: `conversion to 91 from java.sql.Date not supported` for a date column, and `conversion to 93 from java.time.LocalDate not supported` for a timestamp column.
  - fact: `PgPreparedStatement` names the type in the same situation: `Cannot cast an instance of {0} to type {1}` with `"Types.TIMESTAMP_WITH_TIMEZONE"` (line 619).
- Proposed solution: Print the column name, `entry.getKey()`, and the PostgreSQL type name, `getPGType(columnIndex + 1)`, in all three branches. For a `LocalDate` on the timestamp column `ts`, the message is then: `Cannot update column "ts" of type timestamp with an instance of java.time.LocalDate`.
- Retest: The driver's message for an unsupported class on a date, a time, and a timestamptz column contains the column's name and its type name, and no `java.sql.Types` number.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

### F15 nit: The three date and time cases repeat the same throw block, which differs only in the `Types` constant (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1771-1775` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1732-1734, 1751-1753, and 1772-1774 are the same apart from `Types.DATE`, `Types.TIME`, and `Types.TIMESTAMP`.
- Proposed solution: Build the exception in one private method that takes the column index and the value, and throw its result in the three branches.
- Retest: The message and SQLState of an unsupported conversion are defined in one place that the three cases share.

## Class C3: The rows of `data()` are taken from the clock and cover no offset

Root cause: The test data was not chosen as fixed cases, so neither the values nor the offsets they cover are controlled.

### F10 minor: The test values come from the wall clock, so each run tests other inputs and a failure may not repeat (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41-44` · Confidence: high

- Problem: Whether the fraction of a second ends in zeros, or whether the UTC date differs from the local one, depends on when the build runs.
- Evidence:
  - fact: All four rows of `data()` call `now()`.
- Proposed solution: Use literal values with six fraction digits, the last one not zero, such as `LocalDateTime.of(2018, 1, 26, 10, 11, 12, 123456000)`. Remove the import of `ChronoUnit` with its last use, since checkstyle rejects unused imports.
- Retest: No row of `data()` reads the clock.

### F11 minor: `OffsetDateTime` is tested only with offset 0, so a test run in UTC does not notice when the offset is dropped (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:42` · Confidence: high

- Evidence:
  - fact: The only `OffsetDateTime` in the test is `OffsetDateTime.now().withOffsetSameInstant(ZoneOffset.UTC)`.
  - fact: docs/documentation/head/java8-date-time.md:46-48 says that `OffsetDateTime` values are returned in UTC, so the expected value of a case with another offset differs from its input.
- Reproducer:

  ```java
  rs.updateObject(2, OffsetDateTime.parse("2018-01-26T10:00+05:00")); // timestamp with time zone
  rs.updateRow();
  assertEquals(OffsetDateTime.parse("2018-01-26T05:00Z"), rs.getObject(2, OffsetDateTime.class));
  ```

- Proposed solution: Add a row with a non-zero offset, and a parameter for the expected value.
- Retest: A case writes `2018-01-26T10:00+05:00` to the `timestamp with time zone` column and expects `2018-01-26T05:00Z`; with the JVM in UTC, it fails when the offset is dropped.
- Introduced by: d6d7e45f13cd5f11300758de4646fa6011aa4324

## Findings without a class

### F9 minor: The names and comments of the two tests do not say what each one checks: a failure is reported as `test[0]` or `testWrongClass[2]`, and both comments speak only of timestamp columns (comments,tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:101-105` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:75 and :102 are the same sentence, `Test the behavior of updateObject for timestamp columns.`, while `data()` also supplies `date_column` and `time_without_time_zone_column`, and `testWrongClass` checks a rejection.
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:38: `@Parameterized.Parameters` has no `name`, so JUnit prints the index. Other tests of the repository set it, such as `@Parameterized.Parameters(name = "binary = {0}")` in UpsertTest.java:33.
- Proposed solution: Give the parameters a name such as `@Parameterized.Parameters(name = "{1}")`, name each method for its outcome, such as `updatedValueIsReadBack` and `unsupportedClassIsRejected`, and drop the two comments.
- Retest: The report of a failed case shows the column and the expected outcome, and no comment limits either test to timestamp columns.

### F12 minor: The Java 8 date and time page does not say that `ResultSet.updateObject` accepts java.time values (docs-pages)

`docs/documentation/head/java8-date-time.md:70-79` (outside the diff) · Confidence: high

- Evidence:
  - fact: The page's only writing example uses `PreparedStatement.setObject`, and no page under docs mentions `updateObject`.
- Proposed solution: Add an updatable ResultSet to the writing section: `updateObject(column, value)` followed by `updateRow()`, with the pairs of types in the table on that page.
- Retest: docs/documentation/head/java8-date-time.md names `ResultSet.updateObject` as a way to write java.time values.

### F14 nit: The new `valueObject == null` tests can never be true, and a null would fail in the branch they guard (comments,simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1758-1761` · Confidence: high

- Problem: The DATE, TIME, and TIMESTAMP conditions suggest that a null value is handled there.
- Evidence:
  - fact: `updateValue()` passes a null to `updateNull()`, which stores a `NullObject`, a `PGobject` that `updateRowBuffer()` handles before the `switch`. The only other write to `updateValues` is the inserted OID.
  - fact: Calling `updateRowBuffer()` by reflection with a null value for a date and for a time column throws a NullPointerException from `TimestampUtils.toString`.
- Proposed solution: Drop `valueObject == null ||` from the three conditions.
- Retest: No date or time branch tests for null without storing a null for it, and `updateObject(col, null)` followed by `updateRow()` still stores NULL.
- Introduced by: 66a1c3d3b32c8d0caa18895f34359a386fe04f5f

### F16 nit: `createTableWithPrimaryKey` repeats the body of `createTable` to add one column (tests,simplicity,architecture)

`pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:398-409` · Confidence: high

- Evidence:
  - fact: `createTable(Connection, String, String)` in the same file drops the table and runs the same CREATE TABLE around the column list it is given.
  - fact: UpdateObject310Test is the only caller. CopyBothResponseTest.java:52 passes the key column itself: `TestUtil.createTable(con, "testreplication", "pk serial primary key, name varchar(100)")`.
- Suggestion:

  ```java
      createTable(con, table, table + "_id SERIAL PRIMARY KEY, " + columns);
  ```

- Retest: One body in TestUtil builds the CREATE TABLE statement, and UpdateObject310Test still creates a table with a primary key.
- Introduced by: 51e4b6b5f409f9899dee4aba80f5d96e9bea44de

### F17 nit: When the SQLState differs, the assertion prints two codes and drops the exception that explains them (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:119` · Confidence: high

- Evidence:
  - fact: Only the state of the caught exception is compared; its message does not reach the report. CONTRIBUTING.md asks that a `failing test should look like a good bug report`.
- Suggestion:

  ```java
        assertEquals(e.toString(), PSQLState.DATATYPE_MISMATCH.getState(), e.getSQLState());
  ```

- Retest: With another PSQLException thrown, the failure report contains the text of that exception.
- Introduced by: 6a22775b765f80da6d022dcfc118b8de2489c368

## Held until the code is settled

### F13 minor: No commit message can serve as the message of the merged change: the subjects lack the required type and imperative, and none has a body (change-description)

no line · Confidence: high

- Problem: CONTRIBUTING.md says that the change log is generated from commit messages, so users would read `started to add support for java.time objects to updateObject function` and not learn which types and columns are supported.
- Evidence:
  - fact: CONTRIBUTING.md, Git Commit Guidelines: `<type>: <subject>`, `use the imperative, present tense`, and a body that `should include the motivation for the change and contrast this with previous behavior`.
  - fact: None of the eleven subjects has a type, and no commit has a body. 5df5847, `truncate resolution of time objects to microseconds, since postgresql have microsecond resolution`, sounds like a driver change but edits only UpdateObject310Test.
  - inference: Commits on main such as `test: check if url is not for PostgreSQL (#1077)` suggest a squash merge, where one title and body are enough.
- Proposed solution: Use one message for the merged change, with the title `feat: support java.time types in ResultSet.updateObject`. The body names the supported pairs of Java class and column type, says that `updateRow()` and `insertRow()` used to fail with a ClassCastException for these values, and says what an unsupported class now raises.
- Retest: The title, or the subject of each commit that will be merged, has a type from CONTRIBUTING.md and an imperative subject, and the body states the supported types and the previous behavior.

## Older than this change

### F18 major, pre-existing: `updateRow()` and `insertRow()` rebuild the row's date and time values on the client instead of taking what the server stored, so the result set and the table can differ (architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1702-1711` (outside the diff) · Confidence: high

- Problem: What the server stores depends on the column's exact type and precision, on the type the parameter was bound with, on the session time zone, and on column defaults and triggers. `updateRowBuffer()` decides by the Java class and the `java.sql.Types` code, so each further class it accepts adds values that differ until the row is read again.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1393 and :1013 call `updateRowBuffer()` after `executeUpdate()`; it formats each value again and never reads the row back. The base does the same.
  - fact: `TypeInfoCache` maps `time` and `timetz` to `Types.TIME`, and `timestamp` and `timestamptz` to `Types.TIMESTAMP`, so the `switch` in `updateRowBuffer` cannot tell them apart. It does not look at the column's precision either.
  - fact: Values that differ although the statement succeeded are reported in F2 and in F19 to F26.
  - fact: `executeUpdate()` throws `A result was returned when none was expected.` for a statement that returns rows (`PgStatement.getNoResultUpdateCount`).
  - inference: PostgreSQL refuses `RETURNING` on a table with a `DO INSTEAD` rule that has no `RETURNING` clause of its own, returns no row where a `BEFORE` trigger skips the row, as in trigger-based partitioning, and applies the row-level security policies for SELECT to the new row. No server was available to run this.
- Proposed solution: In a change of its own, let the server supply the row. `updateRow()` and `insertRow()` add `RETURNING` with the base columns of the result set in result-set order, run the statement with `execute()` rather than `executeUpdate()`, request text format as `refreshRow()` does, and copy the returned bytes into the row by position. A value the server refuses then fails before anything is stored, and a value it accepts needs no conversion for the row. `RETURNING` exists since PostgreSQL 8.2, the oldest version the README names, and needs SELECT privilege only on columns the query already read.
  
  That change has to settle these cases: a table whose rules do not allow `RETURNING`, where `updateRow()` and `insertRow()` work today and would fail; a statement that returns no row; an UPDATE that returns several rows because child tables match; and a column that comes from no table column, which keeps its old value. Reading the row back by its key, as `refreshRow()` does, works with rules, but costs a second round trip and cannot find an inserted row whose key is a default.
  
  Places this replaces, in pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java: 1389-1393 (`updateRow`, order), 1001-1013 (`insertRow`, order), 1012-1019 (omitted columns of an insert), 1705 (column lookup), 1708-1710 (`PGobject`), 1720-1724 (`Date`), 1727-1729 (`LocalDate`, right today), 1739-1743 (`Time`), 1746-1748 (`LocalTime`), 1758-1761 (`Timestamp`), 1764-1766 (`LocalDateTime`), 1767-1769 (`OffsetDateTime`), and 1799-1801 (default branch). The fraction in pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:662-664 still needs its own fix (F26), because that text is also sent to the server.
- Retest: For each pair, `getString` and the typed getters after `updateRow()` and after `insertRow()` equal those of a new SELECT, or the call throws and the table is unchanged: `OffsetDateTime` +05:00 on timestamp, `LocalDateTime` 2018-10-28T02:30 on timestamptz with time zone Europe/Berlin, `LocalTime` on timetz, a fraction of .6 s on `timestamp(0)` and on `time(0)`, and `java.sql.Date` on date. The same holds with a session time zone other than the JVM's. On a table with a `DO INSTEAD` rule without `RETURNING`, `updateRow()` and `insertRow()` still work.
- Disposition: follow_up
- Follow-up: not filed

### F21 major, pre-existing: After an update with `java.sql.Date`, `Time`, or `Timestamp`, the row carries an offset that a `date`, `time`, or `timestamp` column does not have, so `getObject(col, LocalTime.class)` throws and `getTime` can be an hour off (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1739-1743` · Confidence: high

- Problem: `getTime` is off when the `Time` holds a date on which the JVM's offset differs from the one on 1970-01-01, such as `new Time(System.currentTimeMillis())` in a European summer. On `date` and `timestamp` columns, `getString` shows the offset, `getTimestamp` with a calendar is shifted, and `getDate` throws for a date BC.
- Evidence:
  - fact: After `updateTime` with 10:00:00, `getString` returns `10:00:00+01`, and `getObject(col, LocalTime.class)` throws `Bad value for type timestamp/date/time`. For a `Time` made from 2018-07-01 10:00, the row holds `10:00:00+02` and `getTime` returns 09:00:00. For the text `10:00:00` all three getters return 10:00. Run over a stubbed connection, JVM time zone Europe/Berlin. The base gives the same results.
  - fact: After `updateDate` with 2018-01-26 at the base, `getString` returns `2018-01-26 +01`; a date BC is stored as `0044-10-09 BC +01`, for which `getDate` throws `Bad value for type timestamp/date/time`. The head throws before that (F1), and gives the same results with F1's fix. Run over a stubbed connection, JVM time zone Europe/Berlin.
  - fact: After `updateTimestamp` with 2018-01-26 12:00 on a timestamp column, `getString` returns `2018-01-26 12:00:00+01`, and `getTimestamp` with a UTC calendar returns 11:00Z instead of 12:00Z, at the base and at the head. Run over a stubbed connection, JVM time zone Europe/Berlin.
  - fact: A `PGTime` with a calendar in GMT+05:00 for 13:00 is bound as `13:00:00+05`, but the row holds `09:00:00+01`, because the branch uses the default calendar.
  - inference: PostgreSQL drops the offset when it stores a value in a `date`, `time`, or `timestamp` column. No server was available to run this.
- Reproducer:

  ```java
  // t is time without time zone; JVM time zone Europe/Berlin
  rs.updateTime("t", Time.valueOf("10:00:00"));
  rs.updateRow();
  rs.getObject("t", LocalTime.class);
  // current:  PSQLException: Bad value for type timestamp/date/time
  // expected: 10:00
  ```

- Proposed solution: Pass `withTimeZone` to the three-argument `TimestampUtils.toString` overloads: false for `date`, `time`, and `timestamp` columns, true for `timetz` and `timestamptz`, by the column's exact type. With that, the values above read as from the stored text, except the `PGTime` one, which also needs the calendar of the value instead of the default one. F18 would remove the conversion altogether.
- Retest: With JVM time zone Europe/Berlin, `updateTime` on a `time` column with `Time.valueOf("10:00:00")` and with a `Time` made from 2018-07-01 10:00, each followed by `updateRow()`, gives 10:00 from `getTime` and from `getObject(col, LocalTime.class)`, and `10:00:00` from `getString`. After `updateDate` on a date column and `updateTimestamp` on a timestamp column, `getString` has no offset, and `getDate` returns a date BC. On timetz and timestamptz columns the offset stays.
- Disposition: follow_up
- Follow-up: not filed

### F22 major, pre-existing: `updateRow()` looks up the changed column by its base name among the column labels, so with an alias it throws after the UPDATE or writes the value to another column (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1704-1705` (outside the diff) · Confidence: high

- Problem: With `SELECT id, d AS created`, the date is stored and the call fails. With `SELECT id, a AS b, b AS a`, the new value of `a` appears as `b`. A column selected twice is updated in one place only.
- Evidence:
  - fact: `updateValue` keys the pending values with `md.getBaseColumnName(columnIndex)` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3119), and `updateRowBuffer` passes that name to `findColumn`, whose index is built from `getColumnLabel()` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2641).
  - fact: For `d AS created` updated with a `LocalDate`: the statement executes, then `The column name d was not found in this ResultSet.`, and the row still shows 2003-01-01, at the base as well. For the swapped aliases, the column that was updated keeps its old value and the other one shows the new one, also for a `Timestamp` at the base. Run over a stubbed connection, JVM time zone Europe/Berlin. The base-name metadata was stubbed.
  - fact: The lookup applies to every column type.
- Reproducer:

  ```java
  // t(id int primary key, d date)
  ResultSet rs = st.executeQuery("SELECT id, d AS created FROM t");
  rs.next();
  rs.updateObject("created", LocalDate.of(2018, 1, 26));
  rs.updateRow();
  // current:  PSQLException: The column name d was not found in this ResultSet.
  //           but the table holds 2018-01-26
  // expected: no exception, and rs.getObject("created", LocalDate.class) returns 2018-01-26
  ```

- Proposed solution: Write the value into every column of the result set that comes from the updated table column, found by its base column rather than by its label. That also covers the generated `oid`, which `insertRow()` adds by name. Moving the lookup ahead of the statement, as F3 asks, only keeps the value from being stored. Row data returned in result-set order (F18) needs no lookup by name.
- Retest: `updateObject` and `updateRow()` through `SELECT id, d AS created`, through `SELECT id, a AS b, b AS a`, and through `SELECT id, d, d AS d2` succeed, and every column then reads as in a new SELECT.
- Disposition: follow_up
- Follow-up: not filed

### F23 major, pre-existing: After `insertRow()`, a column that was not set reads as null although the server stored its default (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1012-1019` (outside the diff) · Confidence: high

- Problem: A column such as `created timestamptz DEFAULT now()` shows null in the result set until the row is read again. `refreshRow()` does not help where the primary key is itself such a column.
- Evidence:
  - fact: `moveToInsertRow()` starts with an empty row buffer (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1063), `updateRowBuffer()` fills only the columns in `updateValues`, and `insertRow()` makes that buffer the current row.
  - fact: With only `id` set, `getString` on the date column returns null after `insertRow()`, at the base and at the head. Run over a stubbed connection, JVM time zone Europe/Berlin.
- Reproducer:

  ```java
  // t(id int primary key, created date DEFAULT current_date)
  ResultSet rs = st.executeQuery("SELECT id, created FROM t");
  rs.moveToInsertRow();
  rs.updateInt("id", 2);
  rs.insertRow();
  rs.getDate("created");
  // current:  null
  // expected: the current date, as a new SELECT returns it
  ```

- Proposed solution: Only the server knows the defaults, so the row has to come from it: F18 does that with `INSERT ... RETURNING`.
- Retest: After `insertRow()` without a value for a `date DEFAULT current_date` column and for a `timestamptz DEFAULT now()` column, the getters return what a new SELECT returns.
- Disposition: follow_up
- Follow-up: not filed

### F24 minor, pre-existing: A date or time given as a `PGobject` is stored in the row as raw input text, which the getters cannot read back unless it has the server's output format (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1708-1710` (outside the diff) · Confidence: medium

- Problem: This holds for input the server accepts and does not print the same way, such as `now`, `today`, or `2018-01-26T12:00:00`.
- Evidence:
  - fact: For a `PGobject` of type `timestamp` with value `now` or `2018-01-26T12:00:00`, `getString` returns that text after `updateRow()`, and `getTimestamp` throws `Bad value for type timestamp/date/time`. Run over a stubbed connection, JVM time zone Europe/Berlin. The same getters were run on the text a new SELECT returns.
  - fact: A `PGInterval` of 14 months reads as `0 years 14 mons 0 days 0 hours 0 mins 0.00 secs`.
  - inference: PostgreSQL stores the value of `now` at that moment and prints the interval as `1 year 2 mons`. No server was available to run this.
  - fact: The branch and its results are the same at the base.
- Reproducer:

  ```java
  PGobject now = new PGobject();
  now.setType("timestamp");
  now.setValue("now");
  rs.updateObject("ts", now);
  rs.updateRow();
  rs.getTimestamp("ts");
  // current:  PSQLException: Bad value for type timestamp/date/time
  // expected: the time the server stored
  ```

- Proposed solution: The row has to hold the server's output for the value, which the driver cannot compute for `now`; F18 supplies it.
- Retest: After an update with a `PGobject` of type `timestamp` and value `now`, and of type `date` and value `01/26/2018`, `getTimestamp` and `getString` equal those of a new SELECT.
- Disposition: follow_up
- Follow-up: not filed

### F25 minor, pre-existing: A date or time object written to a text column shows Java's `toString()` in the row, not the text the server stored (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1799-1801` (outside the diff) · Confidence: medium

- Problem: The bound text and the row are formatted by different code for the same value.
- Evidence:
  - fact: On a varchar column, the row holds `2018-01-26T12:00` for a `LocalDateTime`, `2018-01-26 12:00:00.0` for a `Timestamp`, and `12:00` for `LocalTime` 12:00. Run over a stubbed connection, JVM time zone Europe/Berlin. The same getters were run on the text a new SELECT returns.
  - inference: The server stores `2018-01-26 12:00:00` for the timestamp parameter and `12:00:00` for the time parameter. The `Timestamp` is sent without a type as `2018-01-26 12:00:00+01`, which is stored as it is. No server was available to run this.
  - fact: The branch and its results are the same at the base.
- Reproducer:

  ```java
  // v is varchar
  rs.updateObject("v", LocalDateTime.of(2018, 1, 26, 12, 0));
  rs.updateRow();
  rs.getString("v");
  // current:  2018-01-26T12:00
  // expected: 2018-01-26 12:00:00, the value a new SELECT returns
  ```

- Proposed solution: The row has to hold the text the server stored, which F18 supplies. The text the driver sends is not enough, since the server drops the offset of a timestamp parameter.
- Retest: After an update of a varchar column with a `LocalDateTime`, a `Timestamp`, and a `LocalTime`, `getString` equals that of a new SELECT.
- Disposition: follow_up
- Follow-up: not filed

### F26 minor, pre-existing: A time whose fraction is below one microsecond is formatted with a bare trailing dot, such as `12:00:00.`, which the driver cannot read back (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:662-664` (outside the diff) · Confidence: medium

- Problem: This happens for 1 to 999 nanoseconds after a full second, in `LocalTime`, `LocalDateTime`, `OffsetDateTime`, and `Timestamp`. The same text is sent to the server.
- Evidence:
  - fact: After an update with `LocalTime` 12:00:00.0000005, `getString` returns `12:00:00.` and `getTime` throws `Bad value for type timestamp/date/time`. For a timestamp or timestamptz column, `getObject` with `LocalDateTime` or `OffsetDateTime` throws the same error. Run over a stubbed connection, JVM time zone Europe/Berlin. The same getters were run on the text a new SELECT returns.
  - fact: `appendTime` returns early only for `nanos == 0`. It then writes `nanos / 1000`, pads it to `000000`, and removes all the zeros.
  - inference: Recent PostgreSQL versions accept a fraction with no digits and store 12:00:00, so the update succeeds and the row cannot be read; where a server rejects the text, the update fails. No server was available to run this.
  - fact: `appendTime` is unchanged from the base, where an update with a `Timestamp` with 500 ns stores `2018-01-26 12:00:00.+01` in the row and `getTimestamp` throws. Run over a stubbed connection, JVM time zone Europe/Berlin.
- Reproducer:

  ```java
  rs.updateObject("t", LocalTime.of(12, 0, 0, 500)); // t is time
  rs.updateRow();
  rs.getTime("t");
  // current:  PSQLException: Bad value for type timestamp/date/time
  // expected: 12:00:00
  ```

- Proposed solution: Test the value that is printed: return before the dot when `nanos` is less than 1000. The input then gives `12:00:00`, both for the server and for the row. F18 does not replace this, because the text is also a parameter.
- Retest: `TimestampUtils.toString` gives `12:00:00` for `LocalTime` with 1, 500, and 999 nanoseconds, and `12:00:00.000001` for 1000. `LocalDateTime`, `OffsetDateTime`, and `Timestamp` with 500 nanoseconds give no trailing dot either.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- No PostgreSQL server was available, so no updateRow() or insertRow() round trip and none of the new tests ran; a run could change the findings that rest on how the server casts or rejects a value.
