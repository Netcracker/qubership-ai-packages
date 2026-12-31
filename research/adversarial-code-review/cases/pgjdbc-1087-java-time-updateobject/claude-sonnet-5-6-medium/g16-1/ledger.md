# Review ledger: Add java.time support to ResultSet.updateObject (eleven commits)

0d51370b68cd26ccfa92b0bae4a66da1015cf9ee..d6d7e45f13cd5f11300758de4646fa6011aa4324 · revision d6d7e45f13cd5f11300758de4646fa6011aa4324

Result: REQUEST_CHANGES (7 major, 7 minor, 5 nit)
Axes run: correctness (single, profile medium; every added line read), compatibility (single, profile medium), tests (single, profile medium; no coverage or mutation tool, so nothing measured which changed lines a test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium), security (group-2, profile medium), least-surprise (group-2, profile medium), performance (group-2, profile medium), simplicity (group-2, profile medium), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), family-sweep (swept fam-1 (accepted value classes, root cause F21), fam-2 (cached row text, root cause F21, shared with fam-1 because one mechanism fixes both) and fam-3 (java.time wire text, root cause F28)); skipped: concurrency-lifecycle (no threads, locks, shared state or ownership change), reliability (no timeout, retry, limit, replaced mechanism or resume promise), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instruction or decision-record file changed), measurements (no diff coverage or mutation tool for this Maven build); failed: none

## Class C1: The row cache is rebuilt on the client after the write

Root cause: `updateRowBuffer` derives the cached row from the caller's Java object after the statement has run, instead of reading what the server stored (F21).

### F1 major: `updateDate`, and `updateObject` with a `java.sql.Date`, on a `date` column now throw after the row has been written, because the DATE branch tests `instanceof Timestamp` instead of `instanceof Date` (correctness,compatibility,intent-scope,tests,architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1720` · Confidence: high

- Problem: Both `updateRow()` and `insertRow()` report SQLState 42804 for a call that worked before, although the database already holds the new value.
- Evidence:
  - fact: PgResultSet.java:1720 reads `if (valueObject == null || valueObject instanceof Timestamp) {` and the branch casts `(Date) valueObject`, where `Date` is `java.sql.Date`. `Timestamp` does not extend `java.sql.Date`.
  - fact: Run on PostgreSQL 9.6 with JDK 8: at head `updateDate` followed by `updateRow()` or `insertRow()` throws `conversion to 91 from java.sql.Date not supported` and the table holds 2020-05-05; at 0d51370b both calls succeed.
  - fact: Run at head with the suggested line applied, JVM zone UTC: `updateDate` succeeds through `updateRow()` and `insertRow()`; `getString` then returns `2020-05-05 +00` where a query returns `2020-05-05`, which comes from the formatting call, not from this condition.
- Reproducer:

  ```java
  rs.updateDate(2, Date.valueOf("2020-05-05")); // column c date
  rs.updateRow();
  // now: PSQLException "conversion to 91 from java.sql.Date not supported", row already updated
  // expected: no exception, rs.getDate(2) is 2020-05-05
  ```

- Proposed solution: This restores the call. The `+00` that `getString` then shows comes from the formatting call and is covered by F21.
- Suggestion:

  ```java
              if (valueObject == null || valueObject instanceof Date) {
  ```

- Retest: A test updates a `date` column with `updateDate` and with `updateObject(java.sql.Date)`, through both `updateRow()` and `insertRow()`: each call succeeds and `getDate` on the same ResultSet returns the date. It fails without the fix.
- Introduced by: ee6eabe0f44ae054323773d022c81a60cede0a2c

### F2 major: `updateRow()` and `insertRow()` write the value first and then throw "conversion ... not supported" for pairs the server accepts, such as `LocalDate` into a `timestamp` column (correctness,result-fidelity,architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1771-1775` · Confidence: high

- Problem: The caller is told the write failed although it happened, and the ResultSet keeps the old row; retrying `insertRow()` can insert a duplicate. Each branch of `updateRowBuffer` lists the classes it accepts for a column type, but the server has already decided what it accepts.
- Evidence:
  - fact: `updateRow()` calls `updateStatement.executeUpdate()` (PgResultSet.java:1389) before `updateRowBuffer()` (line 1393); `insertRow()` does the same (lines 1001 and 1013).
  - fact: Run on PostgreSQL 9.6 at head: `LocalDate` or `java.sql.Date` into `timestamp`, and `LocalDateTime` into `date`, throw 42804 and the table holds the new value. `updateTimestamp` on a `date` column throws `ClassCastException`, also after the write.
  - fact: Run at head, through `updateRow()` and `insertRow()`, each also throwing 42804 after the value is stored: `OffsetDateTime` into `date` and into `time`, `LocalDateTime` and `java.sql.Timestamp` into `time`, and, with `stringtype=unspecified`, a `String` into `date`, `time` and `timestamp`.
  - fact: Run at 0d51370b: these inputs also failed after the write, with `ClassCastException`; this change adds an explicit statement that the conversion is not supported.
- Reproducer:

  ```java
  // column c timestamp
  rs.updateObject(2, LocalDate.of(2020, 5, 5));
  rs.updateRow(); // now: throws 42804, but c is already 2020-05-05 00:00:00
  // expected: success, or an exception with the row unchanged
  ```

- Proposed solution: Covered by the change F21 asks for: cache the row the server returns, so no pair the server accepted is rejected afterwards. If F21 is deferred, defer this with it.
- Retest: For `LocalDate` and `java.sql.Date` into `timestamp`, `LocalDateTime` into `date`, `Timestamp` into `date`, `OffsetDateTime` into `date` and `time`, `LocalDateTime` into `time`, and a `String` with `stringtype=unspecified` into `date`, `time` and `timestamp`, through `updateRow()` and `insertRow()`: either the call succeeds and the getters match a fresh query, or it throws and the table is unchanged.

### F4 major: `testWrongClass` passes with all three new `DATATYPE_MISMATCH` throws removed, so it does not test them (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:113-119` · Confidence: high

- Problem: `updateRow()` sends the `Integer` to the server before `updateRowBuffer()` runs, and the server's type error carries the same SQLState.
- Evidence:
  - fact: With the three `else throw` branches of `updateRowBuffer` deleted, all 8 cases of `UpdateObject310Test` pass (`mvn -pl pgjdbc -am test -Dtest=UpdateObject310Test`, JDK 8, PostgreSQL 9.6).
  - fact: At 0d51370b, with this test class and `TestUtil` copied over, the four `test` cases fail and the four `testWrongClass` cases pass.
  - fact: The test asserts only that the SQLState equals `PSQLState.DATATYPE_MISMATCH` (line 119).
- Reproducer:

  ```java
  rs.updateObject(2, 23);
  rs.updateRow(); // at base and head: server error, SQLState 42804; the new driver check never runs
  ```

- Proposed solution: Which values the driver still rejects is decided by F21; each rejection it keeps needs a case that reaches the driver's check, that is, a value the server accepts for the column. If F21 is deferred, defer this with it.
- Retest: Every rejection the driver keeps has a test that fails when that rejection is removed, for each column type it applies to (`date`, `time`, `timestamp`); if none is kept, no test claims to check one.

### F21 major: `updateRowBuffer` rebuilds the cached row from the caller's object in 14 branches after the write, so it throws for stored values and caches text the server does not hold; fill the row cache from the row the server returns (architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1389-1393` (outside the diff) · Confidence: high

- Problem: The client cannot predict from the Java class what the server accepted or how it stored it: that depends on the column type, the session time zone, and server-side conversion. Callers get an exception for a write that happened, and getters on the same ResultSet return wrong values.
- Evidence:
  - fact: `updateRowBuffer()` runs after `executeUpdate()` (PgResultSet.java:1389 and 1393, 1001 and 1013), and fills the cache from `updateValues` alone (PgResultSet.java:1702-1802).
  - fact: Run on PostgreSQL 9.6 with JDK 8 at head, through `updateRow()` and `insertRow()`: `OffsetDateTime` into `date` or `time`, `LocalDateTime` or `Timestamp` into `time`, and, with `stringtype=unspecified`, a `String` into `date`, `time`, `timestamp` or `bytea` throw although the value is stored.
  - fact: Same runs: `bool`, `timetz`, `time`, `timestamp`, `timestamptz`, `bytea`, `jsonb`, `interval`, `hstore`, `xml`, `int4[]`, `numeric(10,2)` and `text` columns gave `getString` text different from a new query.
  - fact: `updateDate` on a `date` column, with the DATE branch testing `instanceof Date`, caches `2020-05-05 +00` where a query returns `2020-05-05`, because `toString(Calendar, Date)` appends the zone (PgResultSet.java:1721-1724).
  - fact: At 0d51370b the `java.time` inputs threw `ClassCastException` after the write; this change sets out to make `updateObject` accept them.
  - inference: Reading the row back with `RETURNING` was not prototyped.
- Reproducer:

  ```java
  // column c time
  rs.updateObject(2, OffsetDateTime.parse("2020-05-05T10:11:12+05:00"));
  rs.updateRow(); // now: 42804, but c is already stored; expected: success

  // column c bool
  rs.updateBoolean(2, true);
  rs.updateRow();
  rs.getBoolean(2); // now false, expected true
  ```

- Proposed solution: Take the cached row from the server instead of rebuilding it from the caller's object: run `updateRow()` and `insertRow()` as `UPDATE ... RETURNING` and `INSERT ... RETURNING` of the result set's base columns, in text format, and copy the returned row into `rowBuffer`, as `refreshRow()` already does with a `SELECT`. `updateRowBuffer` and its per-type branches then go away. Servers without `RETURNING` (before 8.2) need a re-read by key. A trigger that suppresses the write returns no row, which has to be handled. Sites this replaces or keeps: `PgResultSet.java:1309` (`refreshRow`, right), `PgResultSet.java:1708` (`PGobject`), `PgResultSet.java:1720` (`java.sql` date branch), `PgResultSet.java:1727` (`LocalDate`, right), `PgResultSet.java:1731` (date rejection), `PgResultSet.java:1739` (`Time`), `PgResultSet.java:1746` (`LocalTime`), `PgResultSet.java:1750` (time rejection), `PgResultSet.java:1758` (`Timestamp`), `PgResultSet.java:1764` (`LocalDateTime`), `PgResultSet.java:1767` (`OffsetDateTime`), `PgResultSet.java:1771` (timestamp rejection), `PgResultSet.java:1778` (`Types.NULL`, right), `PgResultSet.java:1782` (binary types), `PgResultSet.java:1799` (default). Triggers and column defaults are then reflected too.
- Retest: Every value the server accepts for a `date`, `time`, `timestamp` or `bytea` column, including `OffsetDateTime` into `time` and a `String` with `stringtype=unspecified` into `bytea`, goes through `updateRow()` and `insertRow()` without an exception. For those columns and for `bool`, `timetz`, `timestamptz`, `numeric(10,2)`, `int4[]` and `text` (written with `OffsetDateTime`) columns, `getString` and `getObject` right after the write equal those of a new query; so does `getString` after `updateDate`.

### F24 major: After writing a `LocalTime` to a `timetz` column, `getTime` on the same ResultSet can return a different instant from a new query (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1746-1748` · Confidence: high

- Problem: The server adds the session zone's current offset, the cache holds no offset, and `getTime` then applies the offset of 1970-01-01. The two differ in zones whose offset has changed since 1970, or by daylight saving.
- Evidence:
  - fact: PgResultSet.java:1747-1748 caches `TimestampUtils.toString(LocalTime)`, which has no offset.
  - fact: Run on PostgreSQL 9.6 with JDK 8 at head, through both `updateRow()` and `insertRow()`: JVM zone Asia/Singapore, `LocalTime.of(10, 11, 12)`: `getString` returns `10:11:12`, a new query returns `10:11:12+08`, and `getTime().getTime()` is 9672000 on the updated ResultSet and 7872000 on the new query (30 minutes apart).
  - fact: Run at 0d51370b: the same input throws `ClassCastException` after the write, so no wrong text was cached; the change adds the branch that caches it.
- Reproducer:

  ```java
  // JVM zone Asia/Singapore, column c timetz
  rs.updateObject(2, LocalTime.of(10, 11, 12));
  rs.updateRow();
  rs.getString(2); // now "10:11:12", expected "10:11:12+08"
  rs.getTime(2);   // now 30 minutes off the value a new query returns
  ```

- Proposed solution: Covered by the change F21 asks for: cache the row the server returns, which carries the offset the server stored. If F21 is deferred, defer this with it.
- Retest: With JVM zones Asia/Singapore and UTC, `getString` and `getTime` on a `timetz` column right after `updateRow()` and `insertRow()` of a `LocalTime` equal those of a new query.

## Findings without a class

### F3 major: After `updateObject` writes an `OffsetDateTime` to a `timestamp` or `timestamptz` column, the same ResultSet returns text, and for `timestamp` a time, that differ from what was stored (correctness,result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1767-1769` · Confidence: high

- Problem: The server converts the value to session time, but the cached row keeps the caller's local time and offset. On `timestamp`, `getString` and `getObject(LocalDateTime.class)` return a value that is not in the database; on `timestamptz` the instant is right and `getString` differs.
- Evidence:
  - fact: PgResultSet.java:1769 caches `TimestampUtils.toString(OffsetDateTime)`, which keeps the value's local time and appends its offset, for every `Types.TIMESTAMP` column (`timestamp` and `timestamptz`).
  - fact: Run on PostgreSQL 9.6, JVM zone UTC, value `2020-05-05T02:00+05:00`, through `updateRow()` and `insertRow()`: the database holds `2020-05-04 21:00:00`, `getString` returns `2020-05-05 02:00:00+05` and `getObject(LocalDateTime.class)` returns `2020-05-05T02:00`.
  - fact: Run on a `timestamptz` column, JVM zone UTC, value `2020-05-05T10:11:12+05:00`: `getString` returns `2020-05-05 10:11:12+05`, a new query `2020-05-05 05:11:12+00`. At 0d51370b the call threw `ClassCastException` after the write.
- Reproducer:

  ```java
  // column c timestamp, JVM zone UTC
  rs.updateObject(2, OffsetDateTime.parse("2020-05-05T02:00+05:00"));
  rs.updateRow();
  rs.getObject(2, LocalDateTime.class); // now 2020-05-05T02:00, stored and expected 2020-05-04T21:00
  ```

- Proposed solution: Covered by the change F21 asks for: cache what the server stored. If F21 is deferred, defer this with it.
- Retest: After writing `OffsetDateTime` values with offsets `+05:00` and `-07:00` to `timestamp` and `timestamptz` columns, through `updateRow()` and `insertRow()`, `getString` on the same ResultSet, and `getObject(LocalDateTime.class)` on `timestamp`, equal those of a fresh query.
- Introduced by: d6d7e45f13cd5f11300758de4646fa6011aa4324

### F5 major: The tests re-query the table and never read the updated ResultSet, so a wrong value written to the row buffer passes (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:87-92` · Confidence: high

- Problem: Encoding java.time values into the current row is what the change adds; the database write goes through `setObject`, which the change does not touch.
- Evidence:
  - fact: With the four new `toString(...)` calls in `updateRowBuffer` replaced by `"garbage"`, all 8 cases of `UpdateObject310Test` still pass (JDK 8, PostgreSQL 9.6).
  - fact: The test closes `rs` right after `updateRow()` (line 88) and asserts on a new query (lines 90-92).
- Reproducer:

  ```java
  rs.updateObject(2, newValue);
  rs.updateRow();
  assertEquals(newValue, rs.getObject(2, newValue.getClass())); // missing
  ```

- Proposed solution: Also assert the value read from the updated ResultSet after `updateRow()`, for each of the four types.
- Retest: Corrupting the value that `updateRowBuffer` caches for any one of the four java.time types makes at least one test fail.

### F9 minor: After `updateRow()` with a `LocalDateTime`, `getString` on a `timestamp without time zone` column returns a `+00` offset the column does not have (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1764-1766` · Confidence: high

- Problem: The new branch caches the output of `toString(LocalDateTime)`, whose doc comment says not to use it for `getString`.
- Evidence:
  - fact: TimestampUtils.java:766-767: `Formats {@link LocalDateTime} to be sent to the backend, thus it adds time zone.` / `Do not use this method in {@link java.sql.ResultSet#getString(int)}`.
  - fact: Run with JVM zone UTC: `getString` returns `2020-01-02 03:04:05+00` after `updateRow()` and after `insertRow()`; the stored value is `2020-01-02 03:04:05`.
  - fact: The existing `Timestamp` path also caches a zone suffix.
- Reproducer:

  ```java
  rs.updateObject(2, LocalDateTime.parse("2020-01-02T03:04:05")); // column timestamp
  rs.updateRow();
  rs.getString(2); // now "2020-01-02 03:04:05+00", expected "2020-01-02 03:04:05"
  ```

- Proposed solution: Covered by the change F21 asks for: cache what the server stored. If F21 is deferred, defer this with it.
- Retest: `getString` right after `updateRow()` and after `insertRow()` equals `getString` after a re-query, for `LocalDateTime` values with and without a fraction on a `timestamp` column.

### F10 minor: The new conversion errors name the column type by its `java.sql.Types` number: "conversion to 91 from java.sql.Date not supported" (correctness,naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1772-1774` · Confidence: high

- Problem: A user cannot tell that 91 is DATE, 92 TIME, and 93 TIMESTAMP.
- Evidence:
  - fact: PgResultSet.java:1732-1733, 1751-1752 and 1772-1773 pass the ints `Types.DATE`, `Types.TIME` and `Types.TIMESTAMP` as `{0}`.
  - fact: A run printed `conversion to 93 from java.time.LocalDate not supported`.
- Proposed solution: Pass the column's type name, `getPGType(columnIndex + 1)`, at all three throws. For a `LocalDate` sent to a `timestamp` column the message then reads `conversion to timestamp from java.time.LocalDate not supported`.
- Retest: Each of the three messages that the driver keeps names the column type in words and contains no `Types` number.

### F11 minor: `testWrongClass` carries the same comment as `test()`, which says nothing about the wrong class and names only timestamp columns (comments,tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:101-105` · Confidence: high

- Evidence:
  - fact: Lines 75 and 102 both read `Test the behavior of updateObject for timestamp columns.`; the parameters at lines 41-44 include `date_column` and `time_without_time_zone_column`.
- Proposed solution: Correct the comment on `test()` (line 75) too: it covers date, time, and timestamp columns.
- Suggestion:

  ```java
    /**
     * updateObject with an Integer on a date, time, or timestamp column fails with DATATYPE_MISMATCH.
     */
    @Test
    public void testWrongClass() throws SQLException {
  ```

- Retest: Both test comments name the column types the tests run over, and the one on `testWrongClass` names the wrong-class failure.
- Introduced by: 9c089c156801fc2465240b0762cc29fda0820b76

### F12 minor: The Java 8 date and time page shows writing these values only through `PreparedStatement.setObject`, so readers do not learn that `ResultSet.updateObject` accepts them (docs-pages)

`docs/documentation/head/java8-date-time.md:71-79` (outside the diff) · Confidence: high

- Evidence:
  - fact: The writing example (docs/documentation/head/java8-date-time.md:71-79) uses only `st.setObject(1, localDate)`; a search of `docs/` finds no `updateObject`.
- Proposed solution: Add that `ResultSet.updateObject` with `updateRow()`/`insertRow()` accepts `LocalDate`, `LocalTime`, `LocalDateTime`, and `OffsetDateTime` for the matching column types.
- Retest: The page names `updateObject` and the class accepted for each column type, matching what the driver accepts.

### F13 minor: `insertRow()` with java.time values has no test (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1727-1730` · Confidence: high

- Problem: `insertRow()` is the second caller of `updateRowBuffer`, and only `updateRow()` is exercised.
- Evidence:
  - fact: `UpdateObject310Test` calls only `updateRow()`.
- Reproducer:

  ```java
  rs.moveToInsertRow();
  rs.updateObject("date_column", LocalDate.of(2018, 1, 2));
  rs.insertRow();
  ```

- Retest: A test inserts a row with each supported java.time type through `insertRow()` and reads it back from the same ResultSet; it fails at 0d51370b.

### F14 minor: The infinity values (`MAX`/`MIN`) and `LocalTime.MAX` are not tested through `updateObject` (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:38-46` · Confidence: high

- Problem: `TimestampUtils` formats them by separate branches, and the cached row has to parse each one back.
- Evidence:
  - fact: All four rows of `data()` are derived from `now()`.
  - fact: A probe at head round-trips `MAX` and `MIN` of `LocalDate`, `LocalDateTime` and `OffsetDateTime`, and `LocalTime.MAX`; no test holds that.
- Retest: Tests write `MAX` and `MIN` of `LocalDate`, `LocalDateTime` and `OffsetDateTime`, and `LocalTime.MAX`, with `updateRow()` and read them back from the same ResultSet and from a new query.

### F16 nit: The `valueObject == null ||` test in the three new conditions can never be true (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1758` · Confidence: high

- Problem: The same applies at lines 1720 and 1739.
- Evidence:
  - fact: `updateValue` turns `null` into `updateNull` (PgResultSet.java:3115-3116), which stores a `NullObject`, a `PGobject` handled before the `switch`; the only other `updateValues.put` (line 1008) stores a `long`.
- Retest: None of the three conditions tests `valueObject` for null, and `updateNull` on date, time, and timestamp columns still succeeds.
- Introduced by: ee6eabe0f44ae054323773d022c81a60cede0a2c

### F17 nit: The test inputs come from `now()`, so each run tests different values and a failure cannot be repeated (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:41-44` · Confidence: high

- Problem: Whether a non-zero or trailing-zero fraction is exercised depends on when the suite runs.
- Evidence:
  - fact: All four rows of `data()` call `now()`.
- Proposed solution: Use fixed literals, including one with a non-zero microsecond part.
- Retest: The rows of `data()` are literals.

### F18 nit: The test names say neither the type nor the outcome: a failure reads `test[2]` or `testWrongClass[2]` (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:38-39` · Confidence: high

- Evidence:
  - fact: `@Parameterized.Parameters` has no `name` pattern, and the methods are `test` (line 78) and `testWrongClass` (line 105).
- Proposed solution: Add a `name` pattern that prints the column or value type, and name the methods after the outcome.
- Retest: A failing case's name states the java.time type and what was expected.
- Introduced by: 51e4b6b5f409f9899dee4aba80f5d96e9bea44de

### F19 nit: `testWrongClass` drops the error text when the SQLState differs; pass `e.getMessage()` as the assertion message (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc42/UpdateObject310Test.java:117-119` · Confidence: high

- Evidence:
  - fact: Line 119 is `assertEquals(PSQLState.DATATYPE_MISMATCH.getState(), e.getSQLState());`, with no message.
  - fact: CONTRIBUTING.md says a failing test should look like a good bug report.
- Retest: With a different `PSQLException` thrown, the test report contains that error's message.

### F20 nit: `createTableWithPrimaryKey` duplicates `TestUtil.createTable`, which can take the primary key in its `columns` argument (architecture,tests)

`pgjdbc/src/test/java/org/postgresql/test/TestUtil.java:396-410` · Confidence: high

- Problem: The helper also adds a `<table>_id` column that its comment does not mention, although the test selects `table1_id` by name.
- Evidence:
  - fact: `createTable(con, table, columns)` drops the table and runs `CREATE TABLE <table> (<columns>)`; the new helper differs only by prefixing `<table>_id SERIAL PRIMARY KEY, `.
  - fact: `UpdateObject310Test.java:51` is its only caller.
- Proposed solution: Call `createTable` with `table1_id serial primary key, ...` and remove the helper.
- Retest: `TestUtil` has one helper for this statement, or the new helper's comment states the column it adds.
- Introduced by: 51e4b6b5f409f9899dee4aba80f5d96e9bea44de

## Held until the code is settled

### F15 minor: Squash the eleven commits into one `feat:` commit: most are fixups of earlier ones, and each subject would be listed in the release notes (change-description)

no line · Confidence: high

- Problem: Subjects such as `fixed checkstyle again` would reach users, and none follows the `<type>: <subject>` format of CONTRIBUTING.md. `truncate resolution of time objects to microseconds, ...` reads as driver behavior, but that commit changes only the test.
- Evidence:
  - fact: `34f7ebf fixed checkstyle again`, `ee6eabe fiddled with the order of the importstatements until checkstyle became happy`, `ac2d7ce`, `6a22775`, `c08ec83` and `11e8350` revise earlier commits of the branch.
  - fact: `git show --stat 5df5847` lists only `UpdateObject310Test.java`.
  - fact: `release_notes.sh` builds `Commits by author` from `git shortlog --no-merges` over commit subjects.
- Proposed solution: For example `feat: support java.time values in ResultSet.updateObject`, with a body that names the four classes and the error for other values.
- Retest: The branch has no fixup commits, and every remaining subject has a type prefix and describes its own commit.

## Older than this change

### F6 major, pre-existing: `updateObject` and `setObject` move a `LocalDateTime` that falls in a gap of the JVM zone later by the size of the gap (correctness,result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:776-778` (outside the diff) · Confidence: high

- Problem: A `timestamp without time zone` column has no daylight saving, yet the value is moved.
- Evidence:
  - fact: TimestampUtils.java:777 does `localDateTime.atZone(getDefaultTz().toZoneId())`, which moves a skipped time forward.
  - fact: Run with JVM zone Europe/Berlin: `LocalDateTime.of(2020,3,29,2,30)` is stored as `2020-03-29 03:30:00`, at head and at 0d51370b.
  - inference: By reading, 2020-03-08T02:30 in America/New_York is moved the same way.
  - fact: Run with JVM zone Pacific/Apia: `setObject(LocalDateTime.of(2011,12,30,12,0))` into a `timestamp` column stores `2011-12-31 12:00:00`, a day later. The Berlin gap value sent through `createArrayOf("timestamp", ...)` or `setObject(.., Types.OTHER)` is stored unchanged.
- Reproducer:

  ```java
  // JVM zone Europe/Berlin, column c timestamp
  rs.updateObject(2, LocalDateTime.of(2020, 3, 29, 2, 30));
  rs.updateRow();
  // stored: 2020-03-29 03:30:00, expected: 2020-03-29 02:30:00
  ```

- Proposed solution: Format a `LocalDateTime` bound for a `timestamp without time zone` column from its own fields, without passing it through the JVM zone.
- Retest: 2020-03-29T02:30 in Europe/Berlin and 2020-03-08T02:30 in America/New_York, written by `updateObject` and by `setObject` to a `timestamp` column, read back unchanged. 2011-12-30T12:00 in Pacific/Apia reads back unchanged too.
- Disposition: follow_up
- Follow-up: not filed

### F7 major, pre-existing: `updateObject` and `setObject` store a BC `LocalDate` or `OffsetDateTime` one year off, and reject ISO year 0 for `LocalDate` (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:781-786` (outside the diff) · Confidence: high

- Problem: ISO year -5 is 6 BC, but 5 BC is stored; year 0 (1 BC) is sent as `0000-01-01 BC`.
- Evidence:
  - fact: TimestampUtils.java:782 is `int year = Math.abs(localDate.getYear()); // year is negative for BC dates`.
  - fact: Run at head: `LocalDate.of(-5,1,1)` is stored as `0005-01-01 BC`; `LocalDate.of(0,1,1)` fails with `date/time field value out of range: "0000-01-01 BC"`. 0d51370b stores and rejects the same.
  - fact: `getObject(col, LocalDate.class)` on the stored BC date returns `0005-01-01`, losing the era.
  - fact: `toString(OffsetDateTime)` calls the same `appendDate` (TimestampUtils.java:756). Run at head, JVM and session zone Europe/Berlin: `OffsetDateTime.of(-5,1,1,1,0,0,0,UTC)` into `timestamptz` reads as `0005-01-01 01:53:28+00:53:28 BC`, expected year 6 BC.
- Reproducer:

  ```java
  rs.updateObject(2, LocalDate.of(-5, 1, 1));
  rs.updateRow(); // stored now: 0005-01-01 BC, expected: 0006-01-01 BC
  ```

- Proposed solution: Format BC years as year of era (`1 - year`), and keep the era when reading a `LocalDate`.
- Retest: `LocalDate.of(-5,1,1)`, `LocalDate.of(0,1,1)` and `LocalDateTime.of(-5,1,1,1,0)` round-trip unchanged through `updateObject` and `getObject`. `OffsetDateTime.of(-5,1,1,1,0,0,0,ZoneOffset.UTC)` in a `timestamptz` column denotes the same instant.
- Disposition: follow_up
- Follow-up: not filed

### F8 major, pre-existing: A time whose fraction is 1 to 999 ns is sent with a bare decimal point, such as `10:00:00.`, which the server rejects (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:662-678` (outside the diff) · Confidence: high

- Problem: `updateRow()` and `setObject` fail with a syntax error for a valid value.
- Evidence:
  - fact: `appendTime` returns early only when `nanos == 0` (TimestampUtils.java:662); otherwise it appends `.` and `nanos / 1000`, then strips the trailing zeros, leaving a bare `.`.
  - fact: Run: `LocalTime.of(10,0,0,500)` gives `invalid input syntax for type time: "10:00:00."`, and `LocalDateTime.of(2020,1,1,10,0,0,999)` gives the same error for `timestamp`, at head and at 0d51370b.
  - fact: Run at head and at 0d51370b: `OffsetDateTime.of(2020,1,1,10,0,0,500,UTC)` and `Timestamp.valueOf("2020-01-01 10:00:00.000000500")` fail the same way, through the same `appendTime` (TimestampUtils.java:648-678).
- Reproducer:

  ```java
  rs.updateObject(2, LocalTime.of(10, 0, 0, 500));
  rs.updateRow(); // now: invalid input syntax; expected: success
  ```

- Proposed solution: Emit no decimal point when the fraction is below one microsecond.
- Retest: `LocalTime.of(10,0,0,500)`, `LocalDateTime.of(2020,1,1,10,0,0,999)`, `OffsetDateTime.of(2020,1,1,10,0,0,500,ZoneOffset.UTC)` and a `Timestamp` with 500 nanos can be written without a server error.
- Disposition: follow_up
- Follow-up: not filed

### F22 major, pre-existing: Writing a `String` to a `bytea` column with `stringtype=unspecified` throws `ClassCastException` after the row has been written (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1782-1790` (outside the diff) · Confidence: high

- Problem: The binary branch casts every non-`PGobject` value to `byte[]`, so the caller is told the write failed although it happened.
- Evidence:
  - fact: PgResultSet.java:1786 and 1790 cast `(byte[]) valueObject`.
  - fact: Run on PostgreSQL 9.6 with JDK 8 at head, through both `updateRow()` and `insertRow()`: with `stringtype=unspecified`, `updateString(2, "\\x0102")` throws `java.lang.String cannot be cast to [B` and the column holds `\x0102`.
  - fact: Run at 0d51370b: the same input gives the same result as at head.
- Reproducer:

  ```java
  // stringtype=unspecified, column c bytea
  rs.updateString(2, "\\x0102");
  rs.updateRow(); // now: ClassCastException, row already updated
  ```

- Proposed solution: Cache the row the server returns. If the branch stays, it must not fail for a value the server has accepted.
- Retest: With `stringtype=unspecified`, `updateString` on a `bytea` column through `updateRow()` and `insertRow()` succeeds and `getBytes` returns the stored bytes.
- Disposition: follow_up
- Follow-up: not filed

### F23 major, pre-existing: After `updateRow()`, the same ResultSet returns wrong values for `bool`, array, `xml`, `hstore` and other columns, because the cache holds `String.valueOf(value)` (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1799-1801` (outside the diff) · Confidence: high

- Problem: `getBoolean` returns `false` after writing `true`; `getArray().getArray()` throws for `int4[]` and `getObject` throws for `hstore`; `getString` returns a Java object identity for `SQLXML`. The same branch caches `java.time` values written to `text` columns in ISO form, not as stored.
- Evidence:
  - fact: PgResultSet.java:1800 is `rowBuffer[columnIndex] = connection.encodeString(String.valueOf(valueObject));`.
  - fact: Run on PostgreSQL 9.6 with JDK 8 at head, through `updateRow()` and `insertRow()`: `updateBoolean(true)` caches `true` (stored `t`) and `getBoolean` returns `false`; `int[]` caches `[I@...`; a `Map` into `hstore` caches `{a=b}` and `getObject` throws; `updateSQLXML` and `updateObject` with a `Blob` into `oid` cache the object's identity.
  - fact: Run through `updateRow()`: `getArray(2).getArray()` after writing `new int[]{1, 2}` throws `ArrayIndexOutOfBoundsException`.
  - fact: Same run: `OffsetDateTime` into `text` caches `2020-05-05T10:11:12+05:00` and the server holds `2020-05-05 05:11:12+00`; `1.5` into `numeric(10,2)` caches `1.5`, stored `1.50`.
  - fact: `getBoolean` on a `bool` column tests the cached bytes for `t` (`(1 == v.length) && (116 == v[0])`).
  - fact: Run at 0d51370b: the `bool`, `int4[]`, `hstore`, `numeric` and `text` inputs give the same results as at head.
- Reproducer:

  ```java
  rs.updateBoolean(2, true); // column c bool
  rs.updateRow();
  rs.getBoolean(2); // now false, expected true
  ```

- Proposed solution: Cache the row the server returns; a list of formats per Java class would still miss server-side conversion by column type.
- Retest: `getBoolean` after `updateBoolean(true)`, `getArray().getArray()` after `updateObject(new int[]{1, 2})`, and `getString` after writing an `OffsetDateTime` to a `text` column agree with a new query, through `updateRow()` and `insertRow()`.
- Disposition: follow_up
- Follow-up: not filed

### F25 major, pre-existing: After writing a `PGobject`, the ResultSet returns the caller's text, not the stored value, and `getDate` or `getObject` can fail on it (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1708-1710` (outside the diff) · Confidence: high

- Problem: The server normalizes input text, and the driver's getters parse only the server's output form.
- Evidence:
  - fact: PgResultSet.java:1710 caches `((PGobject) valueObject).getValue()` for any column type.
  - fact: Run on PostgreSQL 9.6 with JDK 8 at head, through `updateRow()` and `insertRow()`: a `PGobject` of type `date` with value `May 5 2020` is stored as `2020-05-05`, and `getObject` on the updated ResultSet throws `Bad value for type timestamp/date/time`. `jsonb` `{"b":1,"a":2}` reads back unchanged, stored `{"a": 2, "b": 1}`; `new PGInterval("1 day")` gives `getString` `0 years 0 mons 1 days 0 hours 0 mins 0.00 secs`, a new query `1 day`.
  - fact: Run at 0d51370b: the same input gives the same result as at head.
- Reproducer:

  ```java
  PGobject o = new PGobject();
  o.setType("date");
  o.setValue("May 5 2020");
  rs.updateObject(2, o); // column c date
  rs.updateRow();
  rs.getDate(2); // now: PSQLException, expected 2020-05-05
  ```

- Proposed solution: Cache what the server returns for the column.
- Retest: After writing a `PGobject` date `May 5 2020` and a `jsonb` with unordered keys, the getters on the updated ResultSet equal those of a new query.
- Disposition: follow_up
- Follow-up: not filed

### F26 major, pre-existing: `createArrayOf` sends `java.time` elements as their `toString()`, so the server rejects arrays holding a BC date, a year above 9999 or an infinity value (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:1165-1167` (outside the diff) · Confidence: high

- Problem: `setArray`, and `updateObject` followed by `updateRow()` with such an array, fail for values that the same driver accepts as scalars (year 10000, `MAX`/`MIN` as `infinity`). ISO-8601 writes a BC year with a minus sign, a year above 9999 with a plus sign, and `MAX` as `+999999999-12-31`, none of which the server reads.
- Evidence:
  - fact: PgConnection.java:1166-1167 does `String s = o.toString(); PgArray.escapeArrayElement(sb, s);` for every element that is not an array.
  - fact: Run at head on PostgreSQL 14: `LocalDate.of(-5,1,1)` in a `date[]` gives `invalid input syntax for type date: "-0005-01-01"`; `LocalDate.of(10000,1,1)` and `LocalDate.MAX` give `time zone displacement out of range`; `LocalDateTime.MAX` in `timestamp[]` and `OffsetDateTime.of(-5,1,1,1,0,0,0,UTC)` in `timestamptz[]` are rejected too.
  - fact: Run: `rs.updateObject(2, con.createArrayOf("date", new Object[]{LocalDate.of(-5,1,1)}))` then `updateRow()` on a `date[]` column fails with the same error.
  - fact: `PgConnection.java` is unchanged by this change, and the direct inserts fail the same way at 0d51370b.
- Reproducer:

  ```java
  ps.setArray(1, con.createArrayOf("date", new Object[] {LocalDate.MAX}));
  ps.executeUpdate(); // now: time zone displacement out of range: "+999999999-12-31"; expected: {infinity}
  ```

- Proposed solution: Format `java.time` array elements the way the scalar setters do, through `TimestampUtils`, with BC years written correctly.
- Retest: `date[]` elements `LocalDate.MAX`, `LocalDate.of(10000,1,1)` and `LocalDate.of(-5,1,1)` are stored as `infinity`, `10000-01-01` and `0006-01-01 BC`; `OffsetDateTime.of(-5,1,1,1,0,0,0,ZoneOffset.UTC)` in a `timestamptz[]` denotes the same instant.
- Disposition: follow_up
- Follow-up: not filed

### F27 major, pre-existing: `setObject` with `Types.OTHER` sends a `java.time` value as its `toString()`, so the server rejects a BC date, a year above 9999 or `LocalDate.MAX` (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgPreparedStatement.java:672-678` (outside the diff) · Confidence: high

- Problem: The same values go through `setObject` without a target type (year 10000 and `MAX` as `infinity`). `Types.DISTINCT` takes the same `toString()` path.
- Evidence:
  - fact: PgPreparedStatement.java:678 is `bindString(parameterIndex, in.toString(), Oid.UNSPECIFIED);`; line 670 is the same call for `Types.DISTINCT`.
  - fact: Run at head on PostgreSQL 14, `setObject(1, v, Types.OTHER)` into a `date` column: `LocalDate.of(-5,1,1)` gives `invalid input syntax for type timestamp: "-0005-01-01"`; `LocalDate.of(10000,1,1)` and `LocalDate.MAX` give `time zone displacement out of range`.
  - fact: Run at 0d51370b: the same errors.
- Reproducer:

  ```java
  ps.setObject(1, LocalDate.MAX, Types.OTHER);
  ps.executeUpdate(); // now: time zone displacement out of range; expected: infinity
  ```

- Proposed solution: Route `java.time` instances in these branches to the same formatting as `setObject` without a target type, keeping the parameter type unspecified.
- Retest: `setObject(i, v, Types.OTHER)` into a `date` column stores `infinity` for `LocalDate.MAX` and `0006-01-01 BC` for `LocalDate.of(-5,1,1)`; `LocalDateTime.MAX` into a `timestamp` column stores `infinity`.
- Disposition: follow_up
- Follow-up: not filed

### F28 major, pre-existing: The text sent for a `java.time` value is built in six places (four `TimestampUtils` formatters and two `toString()` pass-throughs), and each gets some value wrong (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:716` (outside the diff) · Confidence: high

- Problem: Each place handles era, infinity, fraction and offset on its own, so a fix in one leaves the same value wrong in another.
- Evidence:
  - fact: `TimestampUtils.toString(LocalDate)`, `toString(LocalTime)`, `toString(OffsetDateTime)` and `toString(LocalDateTime)` (TimestampUtils.java:716, 731, 745, 769) get BC years, sub-microsecond fractions, large offsets or a daylight-saving gap wrong; run at head.
  - fact: `PgPreparedStatement.setObject` (lines 670, 678) and `PgConnection.appendArray` (line 1166) send `toString()`, which fails for BC, five-digit years and `MAX`; run at head for `Types.OTHER` and arrays, by reading for `Types.DISTINCT`.
  - fact: Run at 0d51370b: the `setObject` and `createArrayOf` inputs behave as at head.
- Proposed solution: Make `TimestampUtils` the one place that turns a `java.time` value into server text, from the value's own fields: year of era with ` BC`, no decimal point below one microsecond, `infinity`/`-infinity` for the `MAX`/`MIN` sentinels, no JVM zone for `LocalDateTime`, and UTC for offsets the server cannot read. Have `appendArray` and the `Types.OTHER`/`Types.DISTINCT` branches call it (`CHAR`/`VARCHAR` targets are character data and can keep `toString()`). Sites: TimestampUtils.java:648 (`appendTime`, wrong), :624 (`appendDate` by fields, right), :686 (`appendTimeZone`, right), :716 (wrong), :731 (wrong), :745 (wrong), :769 (wrong), :781 (`appendDate(LocalDate)`, wrong), :802 (`appendEra`, right); PgPreparedStatement.java:542-552 (`CHAR`/`VARCHAR`, right), :555-625 (date and time targets, right), :950-957 (dispatch, right), :670 and :678 (wrong), :1374, :1379, :1384, :1389 (typed setters, right); PgConnection.java:1166 (wrong); util/HStoreConverter.java:65 (hstore text, right); core/v3/SimpleParameterList.java:214-246 (simple query mode, right).
- Retest: Through `setObject` with and without `Types.OTHER`, `updateRow()` and `createArrayOf`: a BC date, a year above 9999, the `MAX` sentinel and a 500 ns fraction are each stored as the value given, and 2020-03-29T02:30 in Europe/Berlin is stored unchanged.
- Disposition: follow_up
- Follow-up: not filed

### F29 minor, pre-existing: After `updateTime`, `getString` on a `time without time zone` column returns a zone offset such as `+00` (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1739-1744` · Confidence: high

- Evidence:
  - fact: PgResultSet.java:1741-1743 caches `toString(getDefaultCalendar(), (Time) valueObject)`, which appends the zone.
  - fact: Run on PostgreSQL 9.6 with JDK 8 at head, through both `updateRow()` and `insertRow()`: JVM zone UTC, `updateTime` of 10:11:12: `getString` returns `10:11:12+00`; a new query returns `10:11:12`.
  - fact: Run at 0d51370b: the same input gives the same result as at head.
- Reproducer:

  ```java
  rs.updateTime(2, Time.valueOf("10:11:12")); // column c time
  rs.updateRow();
  rs.getString(2); // now "10:11:12+00", expected "10:11:12"
  ```

- Proposed solution: Cache what the server returns for the column.
- Retest: `getString` after `updateTime` on `time` and `timetz` columns equals `getString` of a new query, in UTC and in a non-UTC JVM zone.
- Disposition: follow_up
- Follow-up: not filed

### F30 minor, pre-existing: After `updateTimestamp`, `getString` on a `timestamp without time zone` column returns a zone offset such as `+00` (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1758-1762` · Confidence: high

- Evidence:
  - fact: PgResultSet.java:1759-1761 caches `toString(getDefaultCalendar(), (Timestamp) valueObject)`, which appends the zone.
  - fact: Run on PostgreSQL 9.6 with JDK 8 at head, through both `updateRow()` and `insertRow()`: JVM zone UTC: `getString` returns `2020-05-05 10:11:12+00`; a new query returns `2020-05-05 10:11:12`.
  - fact: Run at 0d51370b: the same input gives the same result as at head.
- Reproducer:

  ```java
  rs.updateTimestamp(2, Timestamp.valueOf("2020-05-05 10:11:12")); // column c timestamp
  rs.updateRow();
  rs.getString(2); // now "2020-05-05 10:11:12+00", expected without "+00"
  ```

- Proposed solution: Cache what the server returns for the column.
- Retest: `getString` after `updateTimestamp` on `timestamp` and `timestamptz` columns equals `getString` of a new query, in UTC and in a non-UTC JVM zone.
- Disposition: follow_up
- Follow-up: not filed

### F31 minor, pre-existing: After `updateBytes`, `getString` on a `bytea` column returns the escape format, while a query returns the server's hex format (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1788-1790` (outside the diff) · Confidence: high

- Evidence:
  - fact: PgResultSet.java:1789-1790 caches `PGbytea.toPGString((byte[]) valueObject)`.
  - fact: Run on PostgreSQL 9.6 with JDK 8 at head, through both `updateRow()` and `insertRow()`: bytes `{1, 2, 65}` give `getString` `\001\002A`; a new query gives `\x010241`.
  - fact: Run at 0d51370b: the same input gives the same result as at head.
- Reproducer:

  ```java
  rs.updateBytes(2, new byte[] {1, 2, 65}); // column c bytea
  rs.updateRow();
  rs.getString(2); // now "\\001\\002A", a new query returns "\\x010241"
  ```

- Proposed solution: Cache what the server returns for the column.
- Retest: `getString` after `updateBytes` equals `getString` of a new query on a server with `bytea_output=hex`.
- Disposition: follow_up
- Follow-up: not filed

### F32 nit, pre-existing: An `OffsetDateTime` with an offset beyond ±15:59:59 is sent with that offset, which the server rejects (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/TimestampUtils.java:759` (outside the diff) · Confidence: high

- Problem: `java.time` allows offsets up to ±18:00. No real time zone uses such an offset, but the instant itself is storable in `timestamptz`.
- Evidence:
  - fact: Run at head on PostgreSQL 14: `setObject(1, OffsetDateTime.of(2020,1,1,10,0,0,0,ZoneOffset.ofHours(18)))` gives `time zone displacement out of range: "2020-01-01 10:00:00+18"`; `ofHours(-16)` fails the same way.
  - fact: Run at 0d51370b: the same errors.
- Reproducer:

  ```java
  ps.setObject(1, OffsetDateTime.of(2020, 1, 1, 10, 0, 0, 0, ZoneOffset.ofHours(18)));
  ps.executeUpdate(); // now: time zone displacement out of range; expected: 2019-12-31 16:00:00Z
  ```

- Proposed solution: Convert such a value to UTC before formatting it.
- Retest: Offsets +18:00 and -16:00 are stored in a `timestamptz` column as the same instant.
- Disposition: follow_up
- Follow-up: not filed
