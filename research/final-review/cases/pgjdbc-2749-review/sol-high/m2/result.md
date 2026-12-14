## Final review of `2956b74..661f9dd`

The fix restores `ResultSet.getInt()` for binary `float8` `2.0`. The same conversion helper still rejects the exactly representable value `Long.MIN_VALUE` when read through `getLong()`.

### 1. Comments consistent with the code and with each other

**Substantive.** Explain why `LONG_MAX_DOUBLE` uses `nextDown`. Converting `Long.MAX_VALUE` to `double` rounds up to `2^63`, and casting `2^63` back to `long` saturates at `Long.MAX_VALUE`. Without that explanation, a maintainer could remove `nextDown` and silently accept an out-of-range input. [PgResultSet.java:3470](pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3470)

The drift script attributed the field initializer to the preceding `readDoubleValue` method. Its body and Javadoc are unchanged. The added inline comment identifies Issue #2748. It introduces no dense wording or coined term under `english-developer-style` §§4–4a. [PgResultSet.java:3438](pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3438)

### 2. Claimed cases covered

**None.** `ResultSetTest.testgetInt[binary = FORCE]` selects `2.0::double precision` and expects `getInt(1)` to return `2`. Source inspection shows that the base takes the error branch for that input, producing SQLSTATE `22003` and the reported English message `Bad value for type int : 2`. The success assertion covers the reported failure without pinning the wording, as `test-authoring` §7 prescribes. Both hunks serve the commit’s stated fix. [ResultSetTest.java:602](pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:602)

The supplied title agrees with the reviewed change. The PR description and a separately identified PR merge base were unavailable, so the full PR diff could not be checked.

### 3. Boundaries, partitions, and the negative control

**Substantive.** A finite `float8` value must convert to its integer value truncated toward zero when that result fits the requested Java type. The axes are the wire format, the value, and the destination getter. Under the default settings, `testgetInt[binary = REGULAR]` supplies the text-format control for `2.0`. The existing integer boundary cases use PostgreSQL `numeric`, and the floating-point cases in `testgetLong` use `float4`. Neither exercises the changed binary `float8` bounds. [ResultSetTest.java:542](pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:542)

Add named binary `float8` cases under `test-authoring` §4. Check `getByte`, `getShort`, and `getInt` immediately inside and at the first rejected values on both sides. For `getInt`, the first rejected values are `-2147483649.0` and `2147483648.0`. Check `getLong` with the largest `double` below `2^63`, which should succeed, and with `2^63`, which should raise `22003`. Check `NaN`, positive infinity, and negative infinity individually. The lower `long` endpoint is covered by the request in item 7. These cases would catch premature rejection, overflow accepted through Java’s saturating cast, and incorrect handling of nonfinite values. [PgResultSet.java:3517](pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3517)

### 3a. Level, placement, and the environment

**None.** The regression shares the existing `ResultSetTest` fixture, and the JDBC test matrix starts PostgreSQL before running it. An in-process test could also call `PgResultSet.getInt` with a preloaded binary tuple. [main.yml:143](.github/workflows/main.yml:143)

### 4. Names by content, not by position

**None.** The new comment identifies the issue, and the parameterized report identifies the transfer mode by its enum value. [ResultSetTest.java:54](pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:54)

### 5. The failure report

**Substantive.** Give the `float8` regression its own test method, such as `getIntConvertsDoublePrecisionTwo`, and give `assertTrue(rs.next())` a message such as `Expected a row from SELECT 2.0::double precision`. An earlier `numeric` assertion can currently prevent the regression query from running, and JUnit 4’s bare `assertTrue` gives no diagnostic message if the query returns no row. The value assertion already prints expected and actual in the correct order. See `test-authoring` §7 and its JUnit 4 assertion reference. [ResultSetTest.java:601](pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:601)

### 6. What the writer says it verified

The supplied material contains no recorded failure of the regression test on the base commit and no mutation verdict. The expected failure in item 2 comes from source inspection. [ResultSetTest.java:604](pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:604)

### 7. Siblings of the change

**Substantive.** Binary `getLong()` still throws `22003` for `-2^63` in both `float8` and `float4`. Both formats represent that value exactly, but `LONG_MIN_DOUBLE` and `LONG_MIN_FLOAT` use `nextUp`, which excludes it. Use inclusive lower bounds and test `-2^63` and the adjacent representable value below it in each format. The former should return `Long.MIN_VALUE` and the latter should raise `22003`. If the fix stays scoped to Issue #2748, record these inputs and paths as an open defect under `test-authoring` §4. [PgResultSet.java:3469](pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3469)

All four direct callers of `readLongValue` were checked. `getByte` at line 2415, `getShort` at 2474, `getInt` at 2501, and `getLong` at 2529 all benefit from the corrected `float8` upper bound. Only `getLong` can represent the remaining lower endpoint, and the column-label overloads delegate to the same getters. The repository search found no current documentation that describes the erroneous rejection as supported behavior. [PgResultSet.java:2415](pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2415)

### 8. Cases added at one site

**None.** The drift history check found no qualifying member in the one-commit range.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The upper-bound calculation lacks its rounding rationale | Substantive | `PgResultSet.java:3470` | 1 |
| Binary `float8` boundaries and invalid inputs lack coverage | Substantive | `ResultSetTest.java:602` | 3 |
| The regression can be masked and its row assertion gives no context | Substantive | `ResultSetTest.java:603` | 5 |
| Binary floating-point conversion excludes `Long.MIN_VALUE` | Substantive | `PgResultSet.java:3469` | 7 |

This was a read-only review. Builds and project tests were skipped as requested.
