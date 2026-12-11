## 1. Comments consistent with the code and with each other

**Substantive.** The changed `LONG_MAX_DOUBLE` initializer leaves the reason for `StrictMath.nextDown` implicit. Converting `Long.MAX_VALUE` to `double` rounds it to `2^63`, which is outside the `long` range. Using that rounded value as an inclusive bound would let an overflow through and Java’s cast would saturate to `Long.MAX_VALUE`. Add a short comment explaining the rounding and why the bound uses the preceding representable `double`. [PgResultSet.java:3470](pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3470)

The drift script attributed the field edit to the preceding `readDoubleValue` method. Its body and Javadoc are intact. The adjacent `readLongValue` Javadoc still describes the conversion and its range exception.

## 2. Claimed cases covered

**None.** `ResultSetTest.testgetInt[binary = FORCE]` in extended query mode selects `2.0::double precision` and expects `getInt(1)` to return `2`. With the base initializer, every binary `float8` value fails the range predicate, so this call would raise the reported `Bad value for type int : 2` exception before reaching the assertion. The issue calls the field `LONG_MAX_VALUE`. Its source name is `LONG_MAX_DOUBLE`, and the title and commit describe the correction in the supplied range. The PR description and a separately identified PR merge base were unavailable. [ResultSetTest.java:601](pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:601)

## 3. Boundaries, partitions, and the negative control

**Substantive.** A binary `float8` value should truncate toward zero and produce its integral result when that result fits the requested getter’s type. The relevant axes are the value, the destination type, and the transfer format. The new case covers one in-range whole number. The existing boundary tests use PostgreSQL `numeric`, which takes a separate conversion path. The `REGULAR` invocation of the new query supplies the text-format control under the default configuration. Reading the base code shows that this control returns `2`. [ResultSetTest.java:139](pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:139) · [BaseTest4.java:52](pgjdbc/src/test/java/org/postgresql/test/jdbc2/BaseTest4.java:52)

Add binary `float8` cases for the following gaps under `test-authoring` §4. Assert SQLSTATE `22003` for each rejected value.

| Getter | Values and expected outcomes |
| --- | --- |
| `getByte` | Accept `-128` and `127`. Reject `-129` and `128`. |
| `getShort` | Accept `-32768` and `32767`. Reject `-32769` and `32768`. |
| `getInt` | Accept `-2147483648` and `2147483647`. Reject `-2147483649` and `2147483648`. Check `-2.5` → `-2`, SQL `NULL` → `0` with `wasNull()`, and reject `NaN`, `+Infinity`, and `-Infinity` separately. |
| `getLong` | Accept `Math.nextDown(0x1.0p63)` as `9223372036854774784`. Reject `0x1.0p63` and `Math.nextDown(-0x1.0p63)`. The exact lower endpoint is covered by item 7. |

## 3a. Level, placement, and the environment

**Substantive.** The SQL case shares the existing fixture, and CI starts PostgreSQL before running the matrix tests. But the case is appended after the `numeric` assertions in `testgetInt`, so an earlier failure can mask it. The conversion is also observable in-process through `PgResultSet.getInt(int)`. Under `test-authoring` §§3 and 9, give the `float8` regression its own named test using a `PgResultSet` with a binary `FLOAT8` field and one tuple. [ResultSetTest.java:542](pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:542) · [PgResultSet.java:155](pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:155) · [main.yml:143](.github/workflows/main.yml:143)

## 4. Names by content, not by position

**None.** The JUnit parameter labels identify the transfer mode as `REGULAR` or `FORCE`, and the new case introduces no positional name. [ResultSetTest.java:54](pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:54)

## 5. The failure report

**Substantive.** The new `assertTrue(rs.next())` gives only an `AssertionError` and a stack frame if the query returns no row. Give it a message identifying the `2.0::double precision` query and the missing row, as specified in `test-authoring` §7 and its JUnit 4 assertion reference. The following `assertEquals` already prints expected and actual values. [ResultSetTest.java:603](pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:603)

## 6. What the writer says it verified

**None recorded.** The commit and supplied task text contain neither a failing run on the base commit nor a mutation verdict. The regression and control outcomes above are from source inspection.

## 7. Siblings of the change

**Substantive.** The four direct callers of `readLongValue` are `getByte`, `getShort`, `getInt`, and `getLong`. The shared correction fixes binary `float8` `2.0` for all four, including their column-label overloads. However, binary `float8` and `float4` values of exactly `-2^63` still make `getLong` throw `22003` on both revisions. Both floating-point types represent that value exactly, and `nextUp` moves each lower bound above it. Make the lower bounds inclusive of `Long.MIN_VALUE` and test the endpoint in both formats, or record both inputs as an open defect under `test-authoring` §4. The narrower getters should reject this value because it falls outside their destination ranges. [PgResultSet.java:3468](pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3468) · [PgResultSet.java:3507](pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3507)

## 8. Cases added at one site

**None.** The drift history report was empty, and the range contains one commit. No member reaches the three-change threshold.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The upper bound’s rounding rationale is missing | Substantive | `PgResultSet.java:3470` | 1 |
| Binary `float8` boundaries and invalid inputs lack coverage | Substantive | `ResultSetTest.java:602` | 3 |
| The regression lacks an independent in-process test | Substantive | `ResultSetTest.java:542` | 3a |
| The row assertion omits query context | Substantive | `ResultSetTest.java:603` | 5 |
| Binary `getLong` rejects exact `Long.MIN_VALUE` | Substantive | `PgResultSet.java:3469` | 7 |

Both drift checks completed. The review was static, with no build, test execution, file edits, or commits.
