## Comments consistent with the code and with each other

**Substantive.** Explain why the corrected `LONG_MAX_DOUBLE` expression uses `nextDown`. Converting `Long.MAX_VALUE` to `double` rounds up to `2^63`, so the preceding representable double is the upper bound. Using the rounded value with the inclusive check would admit `2^63` and silently narrow it to `Long.MAX_VALUE`. The drift script attributed the field change to the preceding `readDoubleValue` method. Its body and Javadoc are unaffected by the field edit. [PgResultSet.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/pgjdbc-2749-review/session/pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3470)

## Claimed cases covered

**None.** `ResultSetTest.testgetInt[binary = FORCE]` selects `2.0::double precision` and requires `getInt(1)` to return `2`. The historical `Bad value for type int : 2` exception would fail that assertion path. The commit title agrees with the diff from `2956b74` to `661f9dd`. The PR description and an explicitly identified PR merge base were unavailable. [ResultSetTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/pgjdbc-2749-review/session/pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:601)

## Boundaries, partitions, and the negative control

**Substantive.** Binary floating-point conversion must truncate finite values toward zero and return the result when it fits the requested integral type. The axes are source encoding, value category, and target width. The existing `testgetByte`, `testgetShort`, `testgetInt`, and `testgetLong` tests cover `numeric` inputs. `testgetLong` also covers `real`. The new binary `float8` case covers one interior integral input. Add direct binary `float8` cases for `getByte`, `getShort`, and `getLong`, for a fractional value such as `-2.5`, and for each narrower getter's endpoints and the adjacent out-of-range integers. For `getLong`, require acceptance of `Math.nextDown(0x1.0p63)` and `Math.nextUp(-0x1.0p63)`, and SQLSTATE `22003` for `0x1.0p63` and `Math.nextDown(-0x1.0p63)`. Exercise `NaN` and both infinities individually. These cases would catch a width-specific failure, saturation at the rounded upper bound, or rejection of valid values near the bounds while `2.0` still passes. The exact lower endpoint is covered by the sibling finding below. See `test-authoring` §4. [ResultSetTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/pgjdbc-2749-review/session/pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:542)

The regular-mode invocation of the same one-shot query provides the text-path control under default settings. Source inspection shows that text `2` takes the unchanged parsing path. [BaseTest4.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/pgjdbc-2749-review/session/pgjdbc/src/test/java/org/postgresql/test/jdbc2/BaseTest4.java:52) [PgStatement.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/pgjdbc-2749-review/session/pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:398)

## Level, placement, and the environment

**None.** The case reuses the `ResultSetTest` fixture and observes the conversion through JDBC with actual PostgreSQL wire formats. The build-test workflow starts PostgreSQL before running Gradle tests. [CI workflow](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/pgjdbc-2749-review/session/.github/workflows/main.yml:143)

## Names by content

**None.** The touched test names the getter, and the parameterized labels identify `REGULAR` and `FORCE` by mode. [ResultSetTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/pgjdbc-2749-review/session/pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:54)

## The failure report

**Substantive.** Give `assertTrue(rs.next())` a message such as `SELECT 2.0::double precision should return one row`. A missing row currently produces a bare JUnit 4 assertion error within a method that checks many queries. `assertEquals(2, rs.getInt(1))` already reports the expected and actual values on a mismatch. See `test-authoring` §7 and `java/junit4-assert.md`. [ResultSetTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/pgjdbc-2749-review/session/pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:603)

## What the writer says it verified

No base-failure run or mutation verdict was supplied. The expected failure in binary mode follows from the base code and remains unverified by execution.

## Siblings of the change

**Substantive.** The `FLOAT4` and `FLOAT8` branches still reject exactly `-2^63` in `getLong`. Both binary types represent that value exactly, but `LONG_MIN_FLOAT` and `LONG_MIN_DOUBLE` use `nextUp`, so each guard throws `22003` on both the base and the patch. Accept the inclusive lower bound and test binary `getLong` for `-9223372036854775808::real` and `-9223372036854775808::double precision`, or record both inputs as an open defect. Otherwise an exactly representable in-range `long` still fails. [PgResultSet.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/pgjdbc-2749-review/session/pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3468)

The four direct `readLongValue` callers are `getByte`, `getShort`, `getInt`, and `getLong`. Their column-name overloads delegate to the indexed getters, so the shared correction reaches each for ordinary binary `float8` inputs. Boolean, float, and double getters use `readDoubleValue` or decode directly and bypass this guard. No current documentation located by repository search describes the erroneous failure as expected behavior. [PgResultSet.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/pgjdbc-2749-review/session/pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2403)

## Cases added at one site

**None.** The reviewed range contains one commit and `comment-drift.py --history` returned no member with three changes.

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Upper-bound rounding needs an explanation | Substantive | `PgResultSet.java:3470` | 1 |
| Binary `float8` coverage omits getter widths, boundaries, and invalid values | Substantive | `ResultSetTest.java:602` | 3 |
| Missing row produces a bare assertion error | Substantive | `ResultSetTest.java:603` | 5 |
| Binary `real` and `float8` reject exactly `Long.MIN_VALUE` | Substantive | `PgResultSet.java:3468` | 7 |

Verification was static. The host denied the read-only sandbox for `sb`, so sibling searches used `git grep`.
