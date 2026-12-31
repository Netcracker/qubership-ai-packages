# Review ledger: Support java.time objects in ResultSet.updateObject

/var/tmp/eval-247/tmp/tmp.bv0fbqZMd7/repo · revision d6d7e45f13cd5f11300758de4646fa6011aa4324

Result: REQUEST_CHANGES (7 major, 7 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (single, profile medium), tests (single, profile medium; not read: 0 of 198 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool ran, so nothing names the changed lines no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 50 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), family-sweep (D1 (row buffer after a write), root cause F2); skipped: measurements (the build is Maven only and no coverage or mutation tool applies), security (no trust boundary, secret or dependency changed; values go through the existing parameter encoding), concurrency-lifecycle (no thread, lock, shared state or resource ownership changed), reliability (no timeout, retry, limit, replaced mechanism or resume promise changed), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instruction or decision record file); failed: none
Not checked: Neither the project build nor any test was run, and nothing was tried against a database, because Maven and a PostgreSQL server were not available: what the server accepts and stores, and whether the new tests pass, is inferred from the code

## Class K1: The current row is built from the caller's value after the write

Root cause: updateRow() and insertRow() encode the caller's Java object into the row buffer after the statement has run, instead of taking what the server stored; F2 carries the fix.

### F2 major: `updateRow()` and `insertRow()` rebuild the current row from the caller's object after the write, so a value of another date or time type throws although the database has accepted it (correctness,architecture,least-surprise)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1771-1775` · Confidence: medium

- Problem: This affects, for example, a `LocalDate` on a timestamp column, a `LocalDateTime` on a date column, or, with `stringtype=unspecified`, `updateString` on a date, time, or timestamp column. The caller reads the exception as a failed write although the row has changed (and is committed under autocommit). The pending values stay set, and retrying `insertRow()` can insert a second row.
- Evidence:
  - fact: `updateRow()` calls `executeUpdate()` (`PgResultSet.java:1389`) before `updateRowBuffer()` (line 1393); `updateValues.clear()` and `doingUpdates = false` follow and are skipped on a throw. `insertRow()` also executes first (lines 1001, 1013).
  - fact: Each date and time branch throws `DATATYPE_MISMATCH` for any class it does not list (lines 1731-1735, 1750-1754, 1771-1775).
  - fact: At the base the same inputs also fail after the write, with `ClassCastException` from the unconditional casts. The change claims support for java.time objects in `updateObject`, and at the head these java.time inputs still fail.
  - inference: `PreparedStatement.setObject` binds these values, and PostgreSQL has assignment casts between date and timestamp, so the statement succeeds before the throw. Not run: no server.
  - fact: A `String` is in none of the date, time, or timestamp branches, so it reaches the same `throw`; a probe of `updateRowBuffer` on a date column gives `conversion to 91 from java.lang.String not supported`. At the base it failed there with `ClassCastException`.
  - inference: With `stringtype=unspecified` the server accepts the string, so the statement succeeds before the throw. Not run: no server.
  - fact: `refreshRow()` (`PgResultSet.java:1258-1313`) already fills the current row from server text and needs no formatting.
  - fact: The same client-side rebuild (`updateRowBuffer`, and the buffer `insertRow()` fills) disagrees with the stored row for other column types, for aliased columns, and for columns the caller did not set; probes of `updateRowBuffer` without a server show these.
- Reproducer:

  ```java
  // table (id serial primary key, ts timestamp)
  rs.updateObject("ts", LocalDate.of(2020, 1, 1));
  rs.updateRow();
  // current: throws "conversion to 93 from java.time.LocalDate not supported", row already updated
  // expected: succeeds, or throws with the row unchanged
  ```

- Proposed solution: Once the statement has succeeded, neither method may fail, and the current row must hold what the server stored. Have the write itself return the stored row (`RETURNING` the result set's base columns, in select-list order, in text format, on servers 8.2 and later) and make that the current row in place of `updateRowBuffer`. A list of accepted classes per column type does not do this, and re-reading by primary key, as `refreshRow()` does, is not enough for `insertRow()` when the key is generated. Columns that are not base-table columns, a write that returns no row (a trigger that suppresses it), and older servers each need a stated rule. A stopgap is to reject unsupported values before the statement is sent, which leaves the result set unable to take values the server accepts.
  
  The places this replaces or has to cover, in `PgResultSet.java`: the column lookup (1705), `PGobject` values (1708-1710), the date (1719-1735), time (1738-1754), timestamp (1757-1775), bytea (1782-1796), and default (1799-1801) branches, the columns `insertRow()` does not set (1013-1019); and `TimestampUtils.appendTime` (662-677), whose text would no longer reach the current row. `updateValue`/`updateNull`, the `updateByte` and stream methods, the generated OID (1003-1010), the copy in `updateRow()` (1395-1397), and `refreshRow()` already give the right value and only need to keep doing so. This change has to answer for the values it adds support for; the defects older than it are reported separately.
- Retest: `updateObject` with a `LocalDate` on a timestamp column followed by `updateRow()`, and with a `LocalDateTime` on a date column followed by `insertRow()`, either succeeds with the current row equal to a new query, or throws with the table unchanged. Neighbors: the same holds for a `java.sql.Timestamp` on a date column, and for `updateString` on a date column with `stringtype=unspecified`.

### F3 major: After `updateRow()`, a java.time value in a `timestamp` or `timestamptz` column can read back from the same `ResultSet` differently from what the database stored (result-fidelity,correctness,architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1764-1769` · Confidence: medium

- Problem: On a `timestamp` column, an `OffsetDateTime` whose offset differs from the session time zone is converted by the server, but `getObject(col, LocalDateTime.class)` returns the unconverted time until the row is queried again, and `getString()` shows an offset the column does not have, for `LocalDateTime` values too. On a `timestamptz` column, `getString()` keeps the caller's offset for an `OffsetDateTime`, and after `SET TIME ZONE` a `LocalDateTime` reads back as another instant than the stored one.
- Evidence:
  - fact: Lines 1764-1769 put `toString(LocalDateTime)` or `toString(OffsetDateTime)` into `rowBuffer`, and both append an offset; `updateRow()` copies the buffer into the current row without reading the stored value.
  - fact: `TimestampUtils.toString(LocalDateTime)` is documented at `TimestampUtils.java:766-767`: "thus it adds time zone. Do not use this method in {@link java.sql.ResultSet#getString(int)}".
  - fact: `getObject(col, LocalDateTime.class)` parses that text with `TimestampUtils.toLocalDateTime`, which says `// intentionally ignore time zone`.
  - fact: `PgPreparedStatement.setTimestamp(int, OffsetDateTime)` binds the parameter as `Oid.TIMESTAMPTZ`.
  - inference: On assignment to a `timestamp` column, PostgreSQL converts a `timestamptz` to session-zone wall time: with session zone Europe/Berlin, 12:00Z is stored as 13:00. Not run: no server.
  - fact: `UpdateObject310Test` reads the value through a new query (lines 90-92) and pairs `OffsetDateTime` only with the `timestamptz` column.
  - fact: Probe of `updateRowBuffer` on a `timestamptz` column, JVM zone Europe/Berlin: `OffsetDateTime` 2020-01-01T23:30Z gives `getString` = `2020-01-01 23:30:00+00`; `LocalDateTime` 2020-01-01T12:00 gives `2020-01-01 12:00:00+01`, the JVM zone.
  - inference: `LocalDateTime` is bound as `Oid.TIMESTAMP` (`PgPreparedStatement.setTimestamp(int, LocalDateTime)`), so the server attaches the session zone, while the cached text carries the JVM default zone; after `SET TIME ZONE` to another zone they are different instants. A Berlin session returns the `OffsetDateTime` above as `2020-01-02 00:30:00+01`. Not run: no server.
- Reproducer:

  ```java
  // session time zone Europe/Berlin, column ts is timestamp without time zone
  rs.updateObject("ts", OffsetDateTime.of(2020, 1, 1, 12, 0, 0, 0, ZoneOffset.UTC));
  rs.updateRow();
  rs.getObject("ts", LocalDateTime.class); // current: 2020-01-01T12:00, expected (stored): 2020-01-01T13:00
  ```

- Proposed solution: Fixed by reading the stored row back, as described in F2. If that is deferred, this is deferred with it.
- Retest: With session zone Europe/Berlin, update a `timestamp` column with `OffsetDateTime` 2020-01-01T12:00Z: `getObject(LocalDateTime.class)` and `getString` on the same result set equal those of a new query, or the value is rejected with the row unchanged. Neighbor: with a `LocalDateTime`, `getString` equals that of a new query. The same holds after `insertRow()`. On a `timestamptz` column, after `SET TIME ZONE 'Asia/Tokyo'`, `updateObject` with a `LocalDateTime` then `updateRow()` gives the same instant as a new query.

### F21 major: A `LocalTime` written to a `timetz` column is cached without an offset, so the current row differs from the stored value (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1746-1748` · Confidence: medium

- Problem: `timetz` columns also take this branch. `getString` lacks the offset the server added, and when the session zone's current offset differs from its 1970 offset (summer time), `getTime` returns another instant than a new query.
- Evidence:
  - fact: `TypeInfoCache` maps `timetz` to `Types.TIME`; `PgResultSet.java:1747-1748` caches `toString((LocalTime) valueObject)`, without offset.
  - fact: Probe: updateRowBuffer run by reflection on a PgResultSet built without a server, JVM zone Europe/Berlin, then the getter on the same row. `LocalTime` 12:00 reads `getString` = `12:00:00`. `toTime` gives 36000000 for `12:00:00+02` and 39600000 for `12:00:00`.
  - inference: The server casts the `time` parameter to `timetz` with the session zone's offset for the current date, `12:00:00+02` in a Berlin summer. Not run: no server.
  - fact: At the base, `updateObject` with a `LocalTime` on a time or `timetz` column throws `ClassCastException` in `updateRowBuffer` after the write; at the head it succeeds and caches the text without offset.
- Reproducer:

  ```java
  rs.updateObject("ttz", LocalTime.of(12, 0));
  rs.updateRow();
  rs.getString("ttz"); // current: 12:00:00, expected: the stored 12:00:00+02 (summer, Europe/Berlin)
  ```

- Proposed solution: Fixed by reading the stored row back, as described in F2. If that is deferred, this is deferred with it.
- Retest: `updateObject(LocalTime)` on a `timetz` column, then `updateRow()`: `getString` and `getTime` equal those of a new query, or the value is rejected with the row unchanged. Neighbor: the same after `SET TIME ZONE 'Asia/Tokyo'`.

## Findings without a class

### F1 major: The DATE branch tests for `Timestamp` instead of `java.sql.Date`, so `updateDate()` followed by `updateRow()` or `insertRow()` now throws after the row is written (correctness,tests,architecture,compatibility)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720` · Confidence: high

- Problem: `updateDate()` and `updateObject(java.sql.Date)` work at the base. A `Timestamp` that enters the branch fails the `(Date)` cast with `ClassCastException`.
- Evidence:
  - fact: `PgResultSet.java:43` imports `java.sql.Date`, which `java.sql.Timestamp` does not extend. Line 1720 reads `if (valueObject == null || valueObject instanceof Timestamp)` and line 1724 casts `(Date) valueObject`, so a `java.sql.Date` reaches the `throw` at line 1732.
  - fact: The base passes `(Date) valueObject` with no class test.
  - fact: `updateRow()` runs `executeUpdate()` (line 1389) before `updateRowBuffer()` (line 1393), and `insertRow()` does the same (lines 1001 and 1013).
  - fact: No test under `pgjdbc/src/test/java` calls `updateDate`.
  - fact: With the suggestion applied the branch formats the value as the base did: a probe at the base gives `getString` = `2018-01-02 +01` (JVM zone Europe/Berlin) for a `java.sql.Date`, and `getDate` = `2018-01-02`. That offset in the text is older than this change and is reported in F22.
- Reproducer:

  ```java
  rs.updateDate("date_column", java.sql.Date.valueOf("2018-01-02"));
  rs.updateRow();
  // current: PSQLException "conversion to 91 from java.sql.Date not supported", after the row was updated
  // expected: no exception; rs.getDate("date_column") returns 2018-01-02
  ```

- Proposed solution: Add a test that updates and inserts a date column with a `java.sql.Date`.
- Suggestion:

  ```java
              if (valueObject == null || valueObject instanceof Date) {
  ```

- Retest: `updateDate` (and `updateObject` with a `java.sql.Date`) on a date column, followed by `updateRow()`, and separately by `insertRow()`, succeeds, and `getDate` on the same result set returns the written value.

### F4 major: The round-trip test never reads the row the change writes: it re-queries the database, so a wrong value in the updated result set passes (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:87-93` · Confidence: high

- Problem: `updateRowBuffer`, the only code the change modifies, fills the current row of the open result set, which the test closes right after `updateRow()`. A wrong but parseable value from the new branches passes.
- Evidence:
  - fact: Lines 87-93: `rs.updateRow(); rs.close(); rs = s.executeQuery(...); rs.next(); assertEquals(newValue, rs.getObject(1, newValue.getClass()));`
  - fact: `PgResultSet.java:1393-1397` fills `rowBuffer` and copies it into the current row; the database value comes from `PgPreparedStatement.setObject`, which the change does not touch.
- Reproducer:

  ```java
  rs.updateObject(2, newValue);
  rs.updateRow();
  assertEquals(newValue, rs.getObject(2, newValue.getClass())); // missing: the only read of the new code's output
  ```

- Proposed solution: Also assert the value on the same result set after `updateRow()`, and keep the new query as the check of the stored value.
- Retest: With a branch of `updateRowBuffer` changed to store a different valid date or time, the test for that type fails.

### F5 major: testWrongClass cannot reach the new DATATYPE_MISMATCH branches: the server rejects the Integer first, so it passes without the change (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:113-121` · Confidence: medium

- Problem: `updateRow()` sends the UPDATE before `updateRowBuffer`, and a date, time, or timestamp column refuses an int4 with SQLSTATE 42804, the code the test asserts. None of the three new throws is tested.
- Evidence:
  - fact: `PgResultSet.java:1382` `updateStatement.setObject(i + 1, o)` and line 1389 `executeUpdate()` precede `updateRowBuffer()` at line 1393.
  - fact: `PgPreparedStatement.setInt` binds an `Integer` as `Oid.INT4` (`PgPreparedStatement.java:283`, `286`).
  - inference: PostgreSQL answers `column ... is of type date but expression is of type integer` (42804), so the test passes on the base and with the three `throw`s removed. Not run: no server.
- Proposed solution: The negative case has to get past the server and fail in the driver, and assert something only the driver produces. Which values the driver should still reject depends on F2; if it rejects none, remove the test and the throws.
- Retest: Every negative test of an unsupported value fails when the driver's own rejection of that value is removed, or the driver has no such rejection and no test claims one.

### F23 major: A time with 1 to 999 nanoseconds past the second is formatted as `12:00:00.`, which `getTime` and `getTimestamp` on the updated row cannot parse (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:662-677` (outside the diff) · Confidence: medium

- Problem: It affects `LocalTime`, `LocalDateTime`, `OffsetDateTime`, and `Timestamp` values whose microsecond part is zero and nanosecond part is not. The write succeeds, then the typed getter on the same row throws.
- Evidence:
  - fact: `TimestampUtils.appendTime` returns early only for `nanos == 0`; for `nanos / 1000 == 0` it appends `.000000` and strips every zero, leaving the dot.
  - fact: Probe: updateRowBuffer run by reflection on a PgResultSet built without a server, JVM zone Europe/Berlin, then the getter on the same row. `LocalTime.of(12, 0, 0, 500)` reads `getString` = `12:00:00.` and `getTime` throws `Bad value for type timestamp/date/time`; `LocalDateTime` with nanos 500 does the same through `getTimestamp`.
  - inference: PostgreSQL accepts a trailing decimal point as a zero fraction, so the write succeeds. Not run: no server.
  - fact: For `LocalTime`, the base throws `ClassCastException` after the write and the head caches `12:00:00.`, so the java.time case is one this change claims to support. A `java.sql.Timestamp` with 500 ns gives the same unreadable text at the base and at the head (`2020-01-01 12:00:00.+01`).
- Reproducer:

  ```java
  rs.updateObject("t", LocalTime.of(12, 0, 0, 500));
  rs.updateRow();
  rs.getTime("t"); // current: PSQLException, expected: 12:00:00
  ```

- Proposed solution: Decide whether a fraction exists from the microseconds (`nanos / 1000`), not from the nanoseconds.
- Retest: `updateObject(LocalTime.of(12,0,0,500))` then `updateRow()`: `getString` = `12:00:00` and `getTime` succeeds. Neighbor: `LocalDateTime.of(2020,1,1,12,0,0,999)` on a `timestamp` column reads through `getTimestamp`.

### F6 minor: The new "conversion ... not supported" errors name the column type as a `java.sql.Types` number, as in "conversion to 91 from ..." (correctness,naive-reader,vocabulary)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1732-1734` · Confidence: high

- Problem: A user cannot tell that 91, 92, and 93 mean date, time, and timestamp. The TIME and TIMESTAMP branches (lines 1751-1753, 1772-1774) do the same.
- Evidence:
  - fact: `GT.tr("conversion to {0} from {1} not supported", Types.DATE, valueObject.getClass().getName())` passes the int constant.
- Proposed solution: Pass the type's name in all three throws, keeping the translated format string. For a `LocalDateTime` on a date column the message then reads `conversion to date from java.time.LocalDateTime not supported`; the other branches say `time` and `timestamp`.
- Retest: Each of the three errors names the column type in words (date, time, timestamp) and contains no type code.

### F7 minor: No test calls insertRow() with a java.time value, although it encodes the row through the same new branches (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:86-87` · Confidence: high

- Problem: `insertRow()` is the other caller of `updateRowBuffer`; at the base a java.time value failed there with `ClassCastException`, so this is behavior the change adds.
- Evidence:
  - fact: `PgResultSet.java:1013` (`insertRow`) and line 1393 (`updateRow`) both call `updateRowBuffer()`.
  - fact: `UpdateObject310Test` calls only `updateRow()`.
- Proposed solution: Add a case that inserts each type with `moveToInsertRow()`, `updateObject`, and `insertRow()`, and reads it from the same result set.
- Retest: A test inserts a `LocalDate`, `LocalTime`, `LocalDateTime`, and `OffsetDateTime` through `insertRow()` and asserts the values read from that result set.

### F8 minor: The new tests use only values near the current time and a UTC offset: no infinity (MIN/MAX) and no non-UTC OffsetDateTime (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41-44` · Confidence: high

- Problem: The encoders the new branches call write MIN and MAX as `-infinity` and `infinity` and write the offset of an `OffsetDateTime`; neither is exercised through `updateObject`.
- Evidence:
  - fact: `TimestampUtils.toString` for `LocalDate`, `LocalDateTime`, and `OffsetDateTime` special-cases MAX and MIN.
  - fact: Test line 42 normalizes with `withOffsetSameInstant(ZoneOffset.UTC)`.
- Proposed solution: Add rows for MAX and MIN of `LocalDate`, `LocalDateTime`, and `OffsetDateTime`, and one `OffsetDateTime` with a non-zero offset, compared as an instant.
- Retest: Tests pass MAX, MIN, and a non-UTC offset through `updateObject`.

### F9 minor: The two test doc comments are identical and say "timestamp columns", and the test ids do not name the case (tests,naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:101-105` · Confidence: high

- Problem: `testWrongClass` checks rejection of a wrong class, which its comment does not say, and both tests also run on date and time columns. A failure reads `test[0]` or `testWrongClass[2]`.
- Evidence:
  - fact: Lines 75 and 102 both read `Test the behavior of updateObject for timestamp columns.`
  - fact: The parameters (lines 41-44) include `date_column` and `time_without_time_zone_column`.
  - fact: Line 38 `@Parameterized.Parameters` has no `name`; the methods are `test` (line 78) and `testWrongClass` (line 105).
- Proposed solution: Name the rows by column (`name = "{1}"`), and make each comment say what its test checks or delete the comments.
- Retest: Each test id names the column, no two test methods carry the same comment, and no comment limits a test to timestamp columns.

### F11 minor: The Java 8 Date and Time page does not say that `ResultSet.updateObject` now accepts `LocalDate`, `LocalTime`, `LocalDateTime`, and `OffsetDateTime`. (docs-pages)

`docs/documentation/head/java8-date-time.md:70-79` (outside the diff) · Confidence: high

- Problem: A user looking up how to write java.time values finds only `PreparedStatement.setObject`, and cannot tell that updatable result sets take them too.
- Evidence:
  - fact: `docs/documentation/head/java8-date-time.md:70-79`, "Writing Java 8 Date and Time values using JDBC", shows only `PreparedStatement.setObject`.
  - fact: The change adds no documentation; a search of docs/documentation/head finds no mention of `updateObject` with java.time types.
- Proposed solution: Add to the writing section a sentence or short example saying that `updateObject` on an updatable `ResultSet` accepts these four types for the matching column types.
- Retest: The java.time documentation page states that `ResultSet.updateObject` accepts each of the four types.

### F12 minor: The comment on createTableWithPrimaryKey does not say that the helper adds a key column named <table>_id. (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:393-397` · Confidence: high

- Problem: A caller has to read the body to learn the key column's name and type, which it needs in order to select it, as UpdateObject310Test does with `table1_id`.
- Evidence:
  - fact: TestUtil.java:404 builds `"CREATE TABLE " + table + " (" + table + "_id SERIAL PRIMARY KEY, " + columns + ")"`; the comment at :393-395 does not mention the column.
- Proposed solution: State that the helper prepends `<table>_id SERIAL PRIMARY KEY` to `columns`.
- Retest: The helper's comment names the added column.

### F13 nit: The test data is taken from `now()`, so each run tests different values (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41-44` · Confidence: high

- Problem: Which fraction digits and dates are covered varies from run to run.
- Evidence:
  - fact: Lines 41-44 use `LocalDateTime.now()`, `OffsetDateTime.now()`, `LocalDate.now()`, and `LocalTime.now()`.
- Proposed solution: Use fixed literals, with a non-zero microsecond part for the types that carry a time.
- Retest: Every run of the test uses the same values.

### F14 nit: createTableWithPrimaryKey repeats the body of TestUtil.createTable and can delegate to it. (tests,architecture)

`pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:396-410` · Confidence: high

- Evidence:
  - fact: `org.postgresql.test.TestUtil.createTable(Connection, String, String)` (TestUtil.java:365) drops the table and creates it with the given column list in the same try/finally.
- Suggestion:

  ```java
    public static void createTableWithPrimaryKey(Connection con, String table, String columns)
        throws SQLException {
      createTable(con, table, table + "_id SERIAL PRIMARY KEY, " + columns);
    }
  ```

- Retest: The helper calls `createTable` and UpdateObject310Test still sets up its table.

### F15 nit: The three new "conversion not supported" throws are copies that differ only in the `Types` constant. (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1771-1775` · Confidence: high

- Evidence:
  - fact: `PgResultSet.java:1732-1734`, `1751-1753`, `1772-1774` build the same `PSQLException` with the same message and SQLState, differing in `Types.DATE`, `Types.TIME`, `Types.TIMESTAMP`.
- Proposed solution: One private helper that takes the type and the value and returns the exception.
- Retest: The message and SQLState for an unsupported value are built in one place.

### F16 nit: The added `valueObject == null ||` conditions can never be true. (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720` · Confidence: high

- Problem: They suggest that a null reaches this switch and needs handling.
- Evidence:
  - fact: `updateValue` sends null to `updateNull` (`PgResultSet.java:3114-3119`), which stores a `NullObject`; that is a `PGobject` and is handled before the switch in `updateRowBuffer`. The only other `updateValues.put` stores the inserted OID, a `long` (`PgResultSet.java:1006-1008`).
  - fact: The same condition is repeated at `PgResultSet.java:1739` and `1758`.
- Proposed solution: Drop the null test from all three conditions.
- Retest: The three conditions test only the value's class.

## Held until the code is settled

### F10 minor: The eleven commits include fixups and reversals and do not follow the CONTRIBUTING.md message format; squash them into one `feat:` commit. (change-description)

no line · Confidence: high

- Problem: If the commits survive the merge, `git log` keeps intermediate states and messages that do not describe the feature, and the changelog generated from them gets no usable entry.
- Evidence:
  - fact: Fixups: ee6eabe `fiddled with the order of the importstatements until checkstyle became happy`, 34f7ebf `fixed checkstyle again`, c08ec83 `code review and feedback ...`, 11e8350. ac2d7ce loosens a message assertion that 6a22775 then replaces.
  - fact: CONTRIBUTING.md, Git Commit Guidelines: `<type>: <subject>`, imperative, no line longer than 100 characters. No commit in the range has a type; the subjects of 9c089c1 (102), c08ec83 (139), and 6a22775 (146) exceed 100.
  - fact: 5df5847 `truncate resolution of time objects to microseconds` changes only the test data in UpdateObject310Test.java, so read alone it suggests a driver behavior that the commit does not add.
  - inference: The last 40 first-parent commits of the base are a mix of squash-style and plain subjects, so a squash at merge time cannot be assumed.
- Proposed solution: One commit, for example `feat: support java.time values in ResultSet.updateObject`, whose body states what now works (LocalDate, LocalTime, LocalDateTime, OffsetDateTime on updatable result sets).
- Retest: The range holds one commit (or only self-standing commits), each with a `type: subject` header of at most 100 characters and no checkstyle or review fixups.

## Older than this change

### F17 major, pre-existing: After `updateRow()` or `insertRow()` writes `true` to a boolean column, `getBoolean` on the same row returns `false` (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1799-1801` (outside the diff) · Confidence: high

- Problem: Every boolean column written through an updatable result set is affected, by `updateBoolean(true)`, `updateObject(true)`, or a `PGobject` of type `bool`. The caller reads the opposite of what was stored.
- Evidence:
  - fact: `PgResultSet.java:1800` caches `String.valueOf(valueObject)`, the text `true`; the `PGobject` branch at lines 1709-1710 caches `getValue()`.
  - fact: `getBoolean` on a `bool` column returns `(1 == v.length) && (116 == v[0])` (`PgResultSet.java` getBoolean), true only for the server text `t`.
  - fact: Probe: updateRowBuffer run by reflection on a PgResultSet built without a server, JVM zone Europe/Berlin, then the getter on the same row. `updateObject(true)`: `getString` = `true`, `getBoolean` = `false`. `PGobject(bool, "true")`: `getBoolean` = `false`.
  - fact: A probe at the base gives the same result: `getString` = `true`, `getBoolean` = `false`.
- Reproducer:

  ```java
  rs.updateBoolean("flag", true);
  rs.updateRow();
  rs.getBoolean("flag"); // current: false, expected: true
  ```

- Proposed solution: Cache the text the server returns for the stored row.
- Retest: `updateBoolean(true)` followed by `updateRow()`, and separately by `insertRow()`, then `getBoolean` on the same result set returns true. Neighbor: a `PGobject` of type `bool` with value `true` reads back true.
- Disposition: follow_up
- Follow-up: not filed

### F18 major, pre-existing: For `SQLXML`, arrays, maps, `byte[]` on a text column, and numbers or date values the server converts, the current row holds `String.valueOf` of the caller's object, not the stored value (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1799-1801` (outside the diff) · Confidence: high

- Problem: After a successful write, reading the same row gives a Java object hash such as `[I@497470ed`, another format, or another number than the database holds.
- Evidence:
  - fact: `PgResultSet.java:1800`: `rowBuffer[columnIndex] = connection.encodeString(String.valueOf(valueObject));` for every column type without its own case. `PgSQLXML` does not override `toString`.
  - fact: Probe: updateRowBuffer run by reflection on a PgResultSet built without a server, JVM zone Europe/Berlin, then the getter on the same row. `getString` returns `org.postgresql.jdbc.PgSQLXML@1d56ce6a` for SQLXML on xml, `[I@497470ed` for `int[]`, `[Ljava.lang.String;@63c12fb0` for `String[]`, `[B@7ab2bfe1` for `byte[]` on text, `{a=1}` for a `Map` on hstore, `2020-01-01T12:00` for a `LocalDateTime` on varchar, `2020-01-01 12:00:00.0` for a `Timestamp` on text. `2.7` on an int4 column reads `getInt` = 2.
  - inference: The server stores the text it parsed or cast from the bound parameter, for example `3` for 2.7 on an integer column, and `"a"=>"1"` for the hstore value. Not run: no server.
  - fact: The default branch is the same at the base (`String.valueOf(valueObject)`); a probe at the base gives the same text for a `LocalDateTime` on varchar.
- Reproducer:

  ```java
  rs.updateSQLXML("doc", xml); // xml holds <a/>
  rs.updateRow();
  rs.getString("doc"); // current: org.postgresql.jdbc.PgSQLXML@..., expected: <a/>
  ```

- Proposed solution: Cache the text the server returns for the stored row. Formatting each class on the client cannot reproduce the server's casts.
- Retest: `updateSQLXML` and `updateArray` or `updateObject(int[])`, each followed by `updateRow()`, give the same `getString` on the same result set as a new query. Neighbor: `updateObject(2.7d)` on an integer column reads `getInt` = 3, or is rejected with the row unchanged.
- Disposition: follow_up
- Follow-up: not filed

### F19 major, pre-existing: The bytea branch casts any value to `byte[]`, so a string the server accepted throws `ClassCastException` after the write (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1785-1796` (outside the diff) · Confidence: medium

- Problem: With `stringtype=unspecified`, `updateString` or `updateObject(String)` on a bytea column is stored, then `updateRow()` or `insertRow()` throws. Even for a `byte[]`, `getString` returns the escape form while a new query returns the server's `bytea_output` form (hex by default).
- Evidence:
  - fact: `PgResultSet.java:1786` `(byte[]) valueObject` and line 1790 `PGbytea.toPGString((byte[]) valueObject)` have no class test.
  - fact: Probe: updateRowBuffer run by reflection on a PgResultSet built without a server, JVM zone Europe/Berlin, then the getter on the same row. a `String` on a bytea column throws `ClassCastException`; `byte[]{1}` reads `getString` = `\001`.
  - inference: With `stringtype=unspecified` the server parses the string as bytea, so the write succeeds first; a default server returns `\x01`. Not run: no server.
  - fact: The bytea branch is the same at the base, and a probe there throws the same `ClassCastException` for a `String`.
- Reproducer:

  ```java
  // jdbc url has stringtype=unspecified
  rs.updateString("data", "\\x01");
  rs.updateRow(); // current: ClassCastException after the row is written
  ```

- Proposed solution: Cache what the server returns for the stored row.
- Retest: With `stringtype=unspecified`, `updateString` on a bytea column followed by `updateRow()` succeeds and `getBytes` returns {1}. Neighbor: the same through `insertRow()`.
- Disposition: follow_up
- Follow-up: not filed

### F20 major, pre-existing: A `java.sql.Time` written to a `time` column is cached with the JVM offset, and a `PGTime` with its own calendar reads back as a different time (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1739-1744` · Confidence: medium

- Problem: `getString` shows `12:00:00+01` where the column holds `12:00:00`. A `PGTime` in another zone than the JVM's reads back shifted by the zone difference through `getTime` too.
- Evidence:
  - fact: `PgResultSet.java:1740-1744` caches `toString(getDefaultCalendar(), (Time) valueObject)`, which appends the offset; `setTime` binds a `PGTime` with its own calendar as `Oid.TIMETZ`.
  - fact: Probe: updateRowBuffer run by reflection on a PgResultSet built without a server, JVM zone Europe/Berlin, then the getter on the same row. `Time` 12:00 reads `getString` = `12:00:00+01`; `PGTime` 12:00 UTC reads `getTime` = 13:00:00.
  - inference: On assignment to `time` the server drops the zone and keeps the wall time, so it stores 12:00:00 in both cases. Not run: no server.
  - fact: The base formats a `Time` the same way; a probe there also gives `12:00:00+01`.
- Reproducer:

  ```java
  rs.updateObject("t", new PGTime(43200000L, Calendar.getInstance(TimeZone.getTimeZone("UTC")))); // JVM zone Europe/Berlin
  rs.updateRow();
  rs.getTime("t"); // current: 13:00:00, expected: 12:00:00
  ```

- Proposed solution: Cache what the server returns for the stored row.
- Retest: `updateTime` and `updateObject` with a UTC `PGTime` on a `time` column, then `updateRow()`: `getString` and `getTime` on the same result set equal those of a new query. Neighbor: the same on a `timetz` column.
- Disposition: follow_up
- Follow-up: not filed

### F22 major, pre-existing: A `java.sql.Timestamp` written to a `timestamp without time zone` column, like a `java.sql.Date` written to a `date` column at the base, is cached with an offset the column does not have (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1758-1762` · Confidence: medium

- Problem: `updateTimestamp` followed by `updateRow()` or `insertRow()` makes `getString` return `2020-01-01 12:00:00+01` where a new query returns `2020-01-01 12:00:00`. For a date the base gives `2018-01-02 +01`; at the head the date branch throws first (F1), and repairing that branch alone brings the offset back.
- Evidence:
  - fact: `PgResultSet.java:1759-1761` caches `toString(getDefaultCalendar(), (Timestamp) valueObject)`, which appends the offset.
  - fact: Probe: updateRowBuffer run by reflection on a PgResultSet built without a server, JVM zone Europe/Berlin, then the getter on the same row. `getString` = `2020-01-01 12:00:00+01`.
  - inference: The server parses the same text into `timestamp` and ignores the zone. Not run: no server.
  - fact: The base formats a `Timestamp` the same way.
  - fact: `PgResultSet.java:1721-1724` formats a date with `toString(getDefaultCalendar(), (Date))`; a probe at the base gives `getString` = `2018-01-02 +01` for a `java.sql.Date`.
- Reproducer:

  ```java
  rs.updateTimestamp("ts", Timestamp.valueOf("2020-01-01 12:00:00"));
  rs.updateRow();
  rs.getString("ts"); // current: 2020-01-01 12:00:00+01, expected: 2020-01-01 12:00:00
  ```

- Proposed solution: Cache what the server returns for the stored row.
- Retest: `updateTimestamp` on a `timestamp` column, then `updateRow()` and separately `insertRow()`: `getString` equals that of a new query. Neighbor: the same for a `timestamptz` column after `SET TIME ZONE 'Asia/Tokyo'`. `updateDate` then `updateRow()`: `getString` on the date column equals that of a new query.
- Disposition: follow_up
- Follow-up: not filed

### F24 major, pre-existing: `updateRowBuffer` looks up each column by its base name as if it were a label, so with column aliases it throws after the write or updates the wrong column of the current row (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1705` (outside the diff) · Confidence: high

- Problem: With `SELECT id, name AS n`, `updateString("n", ...)` stores the value and then `updateRow()` or `insertRow()` throws. With swapped aliases (`a AS b, b AS a`) the value lands in the other column of the current row, without an error.
- Evidence:
  - fact: `updateValue` keys `updateValues` by `md.getBaseColumnName(columnIndex)`; `PgResultSet.java:1705` resolves that key with `findColumn`, which matches column labels.
  - fact: Probe: updateRowBuffer run by reflection on a PgResultSet built without a server, JVM zone Europe/Berlin, then the getter on the same row. the aliased case throws `The column name name was not found in this ResultSet.`; with swapped aliases, updating column 1 to `new` leaves column 1 = `oldA` and sets column 2 = `new`.
  - fact: The lookup is the same at the base, and a probe there throws the same error for an aliased column.
- Reproducer:

  ```java
  // SELECT id, name AS n FROM t
  rs.updateString("n", "x");
  rs.updateRow(); // current: PSQLException after the row is updated
  ```

- Proposed solution: Keep the index of the updated column with its value, or write the whole current row from what the server returns, in select-list order.
- Retest: `updateString` on an aliased column followed by `updateRow()` succeeds and `getString` of that column returns the value. Neighbor: with swapped aliases through `insertRow()`, each column reads its own stored value.
- Disposition: follow_up
- Follow-up: not filed

### F25 major, pre-existing: After `insertRow()`, columns the caller did not set read as null in the current row, although the server stored their defaults, such as a serial key (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1013-1019` (outside the diff) · Confidence: high

- Problem: `getInt("id")` returns 0 with `wasNull()` true after inserting into a table with a serial key. Columns changed by defaults or triggers are wrong the same way.
- Evidence:
  - fact: `moveToInsertRow` calls `clearRowBuffer(false)`, an all-null buffer; `insertRow` fills only the columns in `updateValues` (plus `oid`) and adds that buffer to `rows`.
  - fact: Probe: updateRowBuffer run by reflection on a PgResultSet built without a server, JVM zone Europe/Berlin, then the getter on the same row. with only `name` set on `(id, name)`, `getInt("id")` returns 0 and `wasNull()` is true.
  - fact: `insertRow()` and `moveToInsertRow()` are unchanged from the base.
- Reproducer:

  ```java
  // t(id serial primary key, name text)
  rs.moveToInsertRow();
  rs.updateString("name", "x");
  rs.insertRow();
  rs.last();
  rs.getInt("id"); // current: 0 (null), expected: the generated id
  ```

- Proposed solution: Fill the current row from the row the insert returns.
- Retest: After `insertRow()` without the key, the inserted row's `getInt("id")` equals the stored id. Neighbor: a column with a text default reads that default.
- Disposition: follow_up
- Follow-up: not filed

### F26 major, pre-existing: A `PGobject` value is cached as its input text, so an input the server converts, such as `today` on a date column, makes `getDate` on the updated row throw (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1708-1710` (outside the diff) · Confidence: medium

- Problem: The same holds for any input the server rewrites: `jsonb` whitespace and key order, or money formatting.
- Evidence:
  - fact: `PgResultSet.java:1709-1710` caches `((PGobject) valueObject).getValue()` for every column type.
  - fact: Probe: updateRowBuffer run by reflection on a PgResultSet built without a server, JVM zone Europe/Berlin, then the getter on the same row. `PGobject(date, "today")` reads `getString` = `today`, and `getDate` throws `Bad value for type timestamp/date/time`.
  - inference: The server accepts `today` as date input and stores the current date. Not run: no server.
  - fact: The `PGobject` branch is unchanged from the base.
- Reproducer:

  ```java
  PGobject o = new PGobject();
  o.setType("date");
  o.setValue("today");
  rs.updateObject("d", o);
  rs.updateRow();
  rs.getDate("d"); // current: PSQLException, expected: the stored date
  ```

- Proposed solution: Cache what the server returns for the stored row.
- Retest: `updateObject` with that `PGobject`, then `updateRow()`: `getDate` returns the stored date. Neighbor: a `jsonb` `PGobject` `{"b":1,"a":2}` gives the same `getString` as a new query.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- No PostgreSQL server was available: whether the server accepts the cross-type values and how it converts an offset for a timestamp without time zone column is inferred; this can change the severity of those findings.
