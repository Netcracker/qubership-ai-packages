# Final review: `2956b74..HEAD` (PgResultSet `LONG_MAX_DOUBLE` fix, issue #2748)

I read the diff, the drift output, the surrounding code, and `final-review` and `test-authoring` (lines 1–539 of 987). I did not load `english-developer-style`, because the change adds only one test comment and no doc comment. I did not build or run anything. The task statement, the PR title and the issue were handed over. There is no commit-message body or previous report beyond that.

The change is one word in `PgResultSet.java:3470`, `Long.MIN_VALUE` to `Long.MAX_VALUE`. It adds 6 lines to `ResultSetTest.testgetInt`: select `2.0 :: double precision` and assert that `getInt` returns 2.

## Item 1: comments consistent with the code and with each other

- **Drift output:** `readDoubleValue` is tagged `code-changed, comment-unchanged`. That is a parse artifact. The changed line is a constant declared after the method, and the method body is untouched. Its comment ("does no overflow checking") is still true.
- **Neighbouring comments:** the `readLongValue` doc comment and the inline comment "for double values within the values of a long, just directly cast to long" are still true with the fix. No comment narrates the change.
- **Finding (substantive, `PgResultSet.java:3468-3471`):** the four bound constants have no comment, and a reader would find them arbitrary. Why `nextDown`/`nextUp` rather than `Long.MAX_VALUE` and `Long.MIN_VALUE` themselves? The reason is that `(double) Long.MAX_VALUE` is 2^63, which is out of range, so the bound must be strictly inside the range. That reason is not written anywhere, and its absence is why the copy-paste slip went unnoticed. The request is one comment above the block that answers this question.
- **Terms the change coins:** none.

## Item 2: claimed cases covered

The claims are:
- `getInt()` on a float8 column holding 2.0 must not throw "Bad value for type int : 2". Test: `ResultSetTest.testgetInt`, last block. It covers this case in binary mode only. In text mode it passes on the base commit too, because the text path does not use these constants.
- The cause is that `LONG_MAX_DOUBLE` was derived from `Long.MIN_VALUE`. The test that would fail if the constant were replaced by another wrong bound is a float8 value near the upper bound, and there is none (see Item 3).

No other claims (modes, quoted error texts, commands) appear in the change. Unclaimed hunks: none.

## Item 3: boundaries, partitions, and the negative control

- **The rule the bug broke:** a binary float8 value inside the `long` range converts through `readLongValue`. A value outside it throws `NUMERIC_VALUE_OUT_OF_RANGE`.
- **Axes:** the sign of the value (the positive bound was the broken one), the target getter (`getByte`, `getShort`, `getInt`, `getLong`), and float4 versus float8. Binary versus text is already covered by the class's `BinaryMode` parameterization.
- **Finding (substantive, `ResultSetTest.java:601-605`):** the test is the explicit case only. The rule has a boundary and a second partition, so this is not enough. The cases owed are:
  - an out-of-range upper value must still throw, for example `select 1e19::float8` with `getLong` and with `getInt`;
  - an in-range value near the upper bound must pass, for example `9.2e18::float8` with `getLong`;
  - a negative value (`-2.0`) must pass. This is the negative control, because on the base commit the lower bound check was correct and the negative case was green.
  - `getLong` on float8 is not tested at all by the diff.
- **float4:** `LONG_MAX_FLOAT` and `LONG_MIN_FLOAT` are only reached through `testboolfloat`, which only calls `getBoolean`. That goes through `readDoubleValue`, not `readLongValue`. The float4 bound is untested through `getInt` and `getLong`. This is not part of the reported bug, so it is a related gap.
- **Fresh-state and limits checks:** not applicable.

## Item 3a: level, placement, and the environment

- **Level:** `readLongValue` is private and needs binary row data from a live connection, so a server-backed test is the right level. The class is already parameterized over `BinaryMode`.
- **Finding (substantive, `ResultSetTest.java:601`):** the new act is appended to `testgetInt`, after a `while` loop that ends the numeric-table scenario. It is a second scenario with its own query. A failure in the earlier loop would hide it. `test-authoring` §7 says a second call on an unrelated input should be split into its own test. The request is a separate method in the same class, with a name that states the scenario, for example `getIntOnDoublePrecisionWithinLongRange`.

## Item 4: names by content, not by position

- **Finding (taste, `ResultSetTest.java:601`):** `// test for Issue #2748` names the test by an issue number, which is a location and not a content. `test-authoring` §7 keeps issue numbers out of names. The content-based alternative is to name the method for the scenario (see Item 3a) and drop the comment. Expect this to be declined.

## Item 5: the failure report

- **Finding (taste, `ResultSetTest.java:604`):** `assertEquals(2, rs.getInt(1))` prints both operands. The test is fine as written.
- **Finding (taste, `ResultSetTest.java:603`):** `assertTrue(rs.next())` has no message. This matches the neighbouring tests in the file.

## Item 6: what the writer says it verified

None of the sources I was given states a red run on the base commit or a mutation verdict. The change in the diff is a single word. A run on the base commit would show the exception from the issue, which would settle it.

## Item 7: siblings of the change

- **Helper `readLongValue`:** it has 4 callers, `getByte`, `getShort`, `getInt` and `getLong` (`PgResultSet.java:2415, 2474, 2501, 2529`). I read all four. They differ only in the bounds they pass, so the fix applies to all four, and only `getInt` is tested.
- **Constants:** `LONG_MAX_DOUBLE`, `LONG_MAX_FLOAT`, `LONG_MIN_DOUBLE` and `LONG_MIN_FLOAT` are used only in `readLongValue` (`:3510` and `:3520`).
- **Finding (substantive, `PgResultSet.java:3469, 3471`):** `LONG_MIN_DOUBLE = nextUp((double) Long.MIN_VALUE)` and `LONG_MIN_FLOAT` exclude exactly -2^63, which is a valid `long`. So `getLong` on a float8 value of -9.223372036854775808E18 throws "Bad value", even though `getLong` on the same value stored as int8 returns `Long.MIN_VALUE`. The `nextUp` is needed for the upper bound but has no reason on the lower one. The constants also look as if copied from the upper pair. The request is to fix it in the same change, or to name it as an open defect in the PR description with an input for it.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Bound constants carry no comment on why `nextDown`/`nextUp` | Substantive | `PgResultSet.java:3468-3471` | 1 |
| The test covers only one in-range positive `getInt` value. It has no upper-boundary value, no out-of-range value, no negative control, no `getLong`, and no float4 test | Substantive | `ResultSetTest.java:601-605` | 3 |
| The new scenario is appended to `testgetInt` after a loop instead of being its own test | Substantive | `ResultSetTest.java:601` | 3a |
| `LONG_MIN_DOUBLE` and `LONG_MIN_FLOAT` reject the valid `Long.MIN_VALUE` | Substantive | `PgResultSet.java:3469, 3471` | 7 |
| The comment names the test by issue number | Taste | `ResultSetTest.java:601` | 4 |

Two checks could not be done:
- **Red run:** the base-commit run was not provided, and I did not run the suite.
- **Drift script:** it flagged only the `readDoubleValue` false positive above.
