# Review: Add java.time support to ResultSet.updateObject

Result: REQUEST_CHANGES (7 major, 7 minor, 5 nit)
Revision: `0d51370b68cd26ccfa92b0bae4a66da1015cf9ee...d6d7e45f13cd5f11300758de4646fa6011aa4324`

The most urgent problem is F1: `updateDate` worked before this change and now throws, after the database has already been written. Changing `instanceof Timestamp` to `instanceof Date` stops the exception. `getString` on that `ResultSet` would still show a `+00` suffix, which F21 covers.

## Main problems

1. **The row cache is rebuilt on the client after the write** (major): `updateRowBuffer` builds the cached row from the caller's Java object instead of reading what the server stored. F21 proposes filling it from the row the server returns (`RETURNING`), which I have not prototyped. Findings F1, F2, F3, F4, F9, F21, F24.

## Findings

Paths: `PgResultSet.java` is in `pgjdbc/src/main/java/org/postgresql/jdbc/`; `UpdateObject310Test.java` is in `pgjdbc/src/test/java/org/postgresql/test/jdbc42/`; `TestUtil.java` is in `pgjdbc/src/test/java/org/postgresql/test/`.

- **F1 major** `PgResultSet.java:1720`: `updateDate`, and `updateObject` with a `java.sql.Date`, on a `date` column now throw after the row has been written.
- **F2 major** `PgResultSet.java:1771`: `updateRow()` and `insertRow()` write the value and then throw "conversion ... not supported" for pairs the server accepts, such as `LocalDate` into `timestamp`. The `java.time` cases also failed after the write before this change, with `ClassCastException`.
- **F3 major** `PgResultSet.java:1767`: after writing an `OffsetDateTime` to a `timestamp` or `timestamptz` column, the same `ResultSet` returns text that differs from what was stored. For `timestamp`, the time differs too.
- **F4 major** `UpdateObject310Test.java:113`: `testWrongClass` still passes with all three new `DATATYPE_MISMATCH` throws removed, so it does not test them.
- **F5 major** `UpdateObject310Test.java:87`: the tests re-query the table and never read the updated `ResultSet`, so a wrong cached value passes.
- **F21 major** `PgResultSet.java:1389`: `updateRowBuffer` rebuilds the cached row in 14 branches after the write, so it throws for stored values and caches text the server does not hold. This is the shared cause behind the findings listed above.
- **F24 major** `PgResultSet.java:1746`: after writing a `LocalTime` to a `timetz` column, `getTime` can return a different instant from a new query.
- **F9 minor** `PgResultSet.java:1764`: after `updateRow()` with a `LocalDateTime`, `getString` on a `timestamp` column returns a `+00` offset.
- **F10 minor** `PgResultSet.java:1772`: the new errors name the column type by number ("conversion to 91 from java.sql.Date not supported").
- **F11 minor** `UpdateObject310Test.java:101`: `testWrongClass` has a comment copied from `test()` that says nothing about the wrong class.
- **F12 minor** `docs/documentation/head/java8-date-time.md:71`: the Java 8 date and time page does not say that `ResultSet.updateObject` accepts these types.
- **F13 minor** `PgResultSet.java:1727`: `insertRow()` with `java.time` values has no test.
- **F14 minor** `UpdateObject310Test.java:38`: the infinity values (`MAX`/`MIN`) and `LocalTime.MAX` are not tested through `updateObject`.
- **F15 minor** (commit history): squash the eleven commits into one `feat:` commit; most are fixups.
- **F16 nit** `PgResultSet.java:1758`: the `valueObject == null ||` test in the three new conditions can never be true.
- **F17 nit** `UpdateObject310Test.java:41`: test inputs come from `now()`, so a failure cannot be repeated.
- **F18 nit** `UpdateObject310Test.java:38`: test names say neither the type nor the expected outcome.
- **F19 nit** `UpdateObject310Test.java:117`: `testWrongClass` drops the error text when the SQLState differs.
- **F20 nit** `TestUtil.java:396`: `createTableWithPrimaryKey` duplicates `createTable`.

## Older than this change

These don't count towards the result. This is a local review with no tracker, so no follow-up issues were filed.

- **F6 major, pre-existing** `TimestampUtils.java:776`: a `LocalDateTime` in a daylight-saving gap of the JVM time zone is stored later than given.
- **F7 major, pre-existing** `TimestampUtils.java:781`: BC dates are stored one year off, and ISO year 0 is rejected for `LocalDate`.
- **F8 major, pre-existing** `TimestampUtils.java:662`: a time with a fraction of 1–999 ns is sent as `10:00:00.`, which the server rejects.
- **F22 major, pre-existing** `PgResultSet.java:1782`: writing a `String` to `bytea` with `stringtype=unspecified` throws `ClassCastException` after the write.
- **F23 major, pre-existing** `PgResultSet.java:1799`: after `updateRow()`, `bool`, array, `xml`, `hstore` and other columns can read back wrong.
- **F25 major, pre-existing** `PgResultSet.java:1708`: after writing a `PGobject`, the `ResultSet` returns the caller's text, on which `getDate` or `getObject` can fail.
- **F26 major, pre-existing** `PgConnection.java:1165`: `createArrayOf` sends `java.time` elements as `toString()`, so the server rejects BC dates, years above 9999 and infinity values.
- **F27 major, pre-existing** `PgPreparedStatement.java:672`: `setObject` with `Types.OTHER` has the same `toString()` problem.
- **F28 major, pre-existing** `TimestampUtils.java:716`: `java.time` values are formatted for the server in six places, and each gets some value wrong.
- **F29 minor, pre-existing** `PgResultSet.java:1739`: after `updateTime`, `getString` on a `time` column returns a zone offset.
- **F30 minor, pre-existing** `PgResultSet.java:1758`: after `updateTimestamp`, `getString` on a `timestamp` column returns a zone offset.
- **F31 minor, pre-existing** `PgResultSet.java:1788`: after `updateBytes`, `getString` returns a different `bytea` format from a query.
- **F32 nit, pre-existing** `TimestampUtils.java:759`: an `OffsetDateTime` with an offset beyond ±15:59:59 is rejected by the server.

## Limits of this review

- Runtime checks used the JDK 8 (JDBC 4.2) build on PostgreSQL 9.6 and 14. The JDBC 4.0 and 4.1 builds were not compiled.
- The full test suite was not run, only `UpdateObject310Test` and targeted probes.
- No coverage tool was available for this Maven build.
- Nothing was checked against the text of the JDBC 4.2 specification, as there was no local copy.

Nothing was published, and the checkout is unchanged. The temporary worktrees have been removed. The ledger has the evidence, proposed fixes and retest criteria for each finding. Files are in `/var/tmp/eval-247/tmp/tmp.X9P1Uw7j6F/cache/adversarial-code-review/local-repo-d6d7e45f/round-1-d6d7e45f/`:
- `review.json`
- `ledger.md`
