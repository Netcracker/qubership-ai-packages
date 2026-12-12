# Final review of pgjdbc #2749

Reviewed `2956b74df04e` through `661f9dd26aeb` using the supplied PR title and issue #2748. The PR description and a separately identified PR merge base were unavailable, so the PR diff itself is unknown. The review uses the supplied comparison range for the code and the issue text for the reported behavior.

## 1. Comments consistent with the code and with each other

**Explain the upper-bound rounding.** At `PgResultSet.java:3470`, casting `Long.MAX_VALUE` to `double` rounds to 2⁶³. The explicit cast selects the double overload, and `nextDown` gives the largest representable double strictly below 2⁶³. Add a short explanation beside the constant so the cast and adjustment each have a clear purpose. The drift script associated the field initializer with `readDoubleValue`. That method and its Javadoc are unchanged, and the new issue reference in the test makes no claim about a callee. See the review form §2, item 1, and English developer style §4.

## 2. Claimed cases covered

- **The `float8` value `2.0` converts to Java `int` value `2`.** `ResultSetTest.testgetInt[binary = FORCE]` executes the reported SQL and asserts the value at `ResultSetTest.java:602–604`. It reaches the changed bound when the statement uses extended query mode with binary transfer. `testgetInt[binary = REGULAR]` exercises the text path under the default preparation settings.
- **The reported error, “Bad value for type int : 2,” disappears for this valid value.** The same binary case exercises that outcome. Reading the base code shows why it throws SQLSTATE `22003` before the value assertion. The faulty upper bound is below the lower bound, so the guard rejects `2.0`. The example would fail if the initializer reverted to `Long.MIN_VALUE`. The test asserts successful conversion and leaves the localized exception text out of the contract.
- **Scope.** The title's claim about the copy-paste error agrees with the reviewed tree. The changed field is named `LONG_MAX_DOUBLE` in the source. The commit message describes the same fix, and the diff contains the bound correction and its regression test. The test class comment claims only that the class tests `ResultSet`.

## 3. Boundaries, partitions, and the negative control

**Cover the conversion rule at each target's boundaries.** A finite binary `float8` value converts to a signed integral JDBC target when its truncation toward zero fits the target. The axes are the source value and its representation, and the target range selected by the getter. `ResultSetTest.java:542–605` adds only the in-range `2.0` case for `int`. The existing boundary checks in `testgetInt` and `testgetLong` use SQL `numeric` or `real` and bypass the changed guard.

Add independently reported binary `float8` cases with these inputs. For each rejected value assert SQLSTATE `22003`.

| Getter | Accepted examples | Rejected examples |
| --- | --- | --- |
| `getByte` | `-128`, `127`, and fractional inputs `-128.5` and `127.5` | `-129`, `128` |
| `getShort` | `-32768`, `32767`, and fractional inputs `-32768.5` and `32767.5` | `-32769`, `32768` |
| `getInt` | `-2147483648`, `2147483647`, and fractional inputs `-2147483648.5` and `2147483647.5` | `-2147483649`, `2147483648` |
| `getLong` | `-2^63 + 1024`, `2^63 - 2048`, and `2^63 - 1024`. See item 7 for `-2^63`. | `-2^63 - 2048`, `2^63` |

Also cover the shared nonfinite guard with separate `NaN`, positive infinity, and negative infinity inputs, and the null partition with `NULL::float8` returning zero with `wasNull()` true. The existing `REGULAR` parameter supplies the expected base-green text control for `2.0` under default settings. See test-authoring §4.

## 3a. Level, placement, and the environment

**Ensure CI exercises the binary case.** `ResultSetTest.java:602` uses a plain `Statement`. `PgStatement.java:330–335` uses simple execution for both `simple` and `extendedForPrepared`, and its force-binary describe step requires extended execution at line 477. Those modes can therefore make both test parameters exercise text. The shared `BaseTest4` PostgreSQL fixture fits the wire-level reproducer, and the `build-test` job starts PostgreSQL and runs the tests. Its matrix explicitly requires a simple-mode entry and samples the other query modes. Make a binary-capable entry deterministic and assert the returned column format there, using the metadata check already present in `BinaryTest.java:133–135`. A prepared statement can exercise the binary path in `extendedForPrepared` as well. The conversion itself is observable in-process through `PgResultSet.getInt(int)` with a binary `FLOAT8` field and a tuple. See test-authoring §3 and §9.

## 4. Names by content, not by position

**Give the regression its own test name.** The issue-number comment introduces a new query in `ResultSetTest.testgetInt` at `ResultSetTest.java:601–604`. A failure is reported under the generic getter name, and a failure in the earlier `numeric` checks prevents the regression assertion from running. Move the block to a named test in the same fixture, such as `getIntConvertsInRangeDoublePrecision`. See test-authoring §7.

## 5. The failure report

**Identify the expected row.** At `ResultSetTest.java:603`, `assertTrue(rs.next())` emits no explanation if the query returns no rows. Add a message such as “SELECT 2.0::double precision returned no row.” The equality assertion already prints the expected and actual integers. See test-authoring §7 and the JUnit 4 assertion reference.

## 6. What the writer says it verified

None. The commit message and the supplied PR title and issue text contain neither a red run on the base plus a green run on the fix nor a mutation verdict. The writer can supply the focused binary failure and the passing text control from the base, followed by the results on the fix. See test-authoring §1.

## 7. Siblings of the change

**The exact lower `long` endpoint is still rejected.** `PgResultSet.java:3471` uses `nextUp` on `(double) Long.MIN_VALUE`. The input −2⁶³ is exactly representable, and the guard at line 3520 rejects it through binary `getLong` on both revisions. The parallel binary `real` branch has the same lower-end exclusion at lines 3469 and 3510. Use an inclusive lower bound for each floating-point representation and test binary `getLong` with −2⁶³ and its immediate out-of-range neighbor in each representation. Alternatively, record the inputs and affected paths as an open defect in the change record. See test-authoring §4.

The four direct callers of `readLongValue` are `getByte` (2415), `getShort` (2474), `getInt` (2501), and `getLong` (2529). Binary `float8` value `2.0` reaches the same guard through each and is repaired by the shared upper bound. The label overloads at 2895–2911 delegate to the index overloads. Text getters use separate parsing, and the `getObject` dispatch for `float8` uses `getDouble`. The sibling `nextDown` use at 3468 already takes `Long.MAX_VALUE` for binary `real`. A search of source and docs found no current text that describes the erroneous upper bound as intended behavior.

## 8. Cases added at one site

None. `comment-drift.py --history` returned no candidates, and the review range contains one commit.

## Findings index

| Finding | File and line | Item |
| --- | --- | --- |
| Upper-bound cast and rounding adjustment need a rationale | `PgResultSet.java:3470` | 1 |
| Binary `float8` boundaries, invalid partitions, and getter cases lack coverage | `ResultSetTest.java:602` | 3 |
| CI can exercise only text for both regression parameters | `ResultSetTest.java:602`, `.github/workflows/matrix.js:225` | 3a |
| The new regression has no scenario-specific test name | `ResultSetTest.java:601` | 4 |
| The row assertion gives no diagnostic | `ResultSetTest.java:603` | 5 |
| Both binary floating-point paths reject exactly `Long.MIN_VALUE` through `getLong` | `PgResultSet.java:3469`, `PgResultSet.java:3471` | 7 |

The checkout was reviewed read-only. Per the review instructions, the project was neither built nor tested. The comparison of base and head behavior is from source inspection.
