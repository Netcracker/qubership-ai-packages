# Final review: `2956b74..HEAD` (PgResultSet LONG_MAX_DOUBLE copy-paste fix, issue #2748)

I loaded `final-review` and `test-authoring` (lines 1-539 of 985 read). I did not load `english-developer-style`, because the change adds no prose beyond a one-line test comment. Nothing was built or run. The diff is one line in `PgResultSet.java:3470` (`Long.MIN_VALUE` changed to `Long.MAX_VALUE` in `LONG_MAX_DOUBLE`) and one hunk in `ResultSetTest.java` (`testgetInt`, lines 601-605). The commit message is the title only. The task statement was the one handed over.

## Item 1: comments consistent with the code and with each other
**none.**
- The drift script tags `readDoubleValue(byte[], int, String)` `@3447` as `code-changed, comment-unchanged`. This is a mis-attribution. The hunk is the constant at line 3470, after the method. The method's doc ("does no overflow checking") is still true.
- `readLongValue`'s doc and its inline comment ("for double values within the values of a long, just directly cast to long") match the corrected bound.
- The `LONG_*` constants have no comment, and the new value is the obvious mirror of `LONG_MIN_DOUBLE` on the next line, so no comment is owed.
- The change adds no narrating comments (`now`, `no longer`) and no terms.
- The drift script also tags `testgetInt()` `@542` `code-changed, no-comment`. That test has no comment above it, and the test-authoring skill asks for none.

## Item 2: claimed cases covered
The claims are in the issue and the title:
- **`getInt()` on `float8` 2.0 must not throw `Bad value for type int : 2`.** Covered by `testgetInt`, line 601. The test is parameterized by `BinaryMode`, so it runs in both modes. I could not check from the code whether `binary=FORCE` makes the simple `Statement.executeQuery` use the binary path where `readLongValue` is used. Only the binary path has the defect. I did not run it.
- **The constant is derived from the wrong base.** This has no direct test. It is observable only through the `float8` bounds, which are item 3.
- **Unclaimed hunks.** None. The diff has two hunks, and both are the fix and its test.
- **Commands the change tells anyone to run.** None.

## Item 3: boundaries, partitions, and the negative control
**Finding (substantive): the rule the bug broke is tested at one value.**
- **Rule.** A binary `float8` value that fits the target integer type converts, and one outside it throws `NUMERIC_VALUE_OUT_OF_RANGE`. Its axes are the value, the sign, the target getter and the source type.
- **What the change tests.** Only the reported input, `2.0` through `getInt`.
- **Why that is a hole.** On the base commit every `float8` value above about -9.2e18 failed the check. The upper bound `LONG_MAX_DOUBLE` was therefore never exercised, in either direction.
- **Cases owed, `float8`, binary mode:**
  - `getLong` on `9.223372036854774784E18` (`nextDown(2^63)`): accepted.
  - `getLong` on `9.223372036854775808E18` (`2^63`): throws.
  - `getLong` on `-9.223372036854774784E18` (`nextUp(-2^63)`), plus a negative value such as `-2.0` through `getInt`: accepted.
  - `getLong` on `-9.223372036854775808E18` (`-2^63`): the code rejects it, because the bound is `nextUp(MIN)`. That is a pinned decision. If it is intended, a test or a message should say so.
  - `getInt` on `2147483648.0` (`Integer.MAX_VALUE + 1`): throws via `minVal`/`maxVal`. This holds the value-range check that `testgetInt` covers only for `numeric`.
- **Other source type.** `float4`, which uses `LONG_MAX_FLOAT` and `LONG_MIN_FLOAT` in the same method and has no test here.
- **Negative control.** The `numeric` rows of `testgetInt` stay green on the base commit. No `float8` out-of-range control exists, so nothing shows the bound still rejects.
- **Inherited state.** Not applicable. The change reads no persisted state.

## Item 3a: level, placement, and the environment
**Finding (taste): the new check lives in `testgetInt`.**
- **Placement.** The new case sits at the end of `testgetInt`, after the `while (rs.next())` loop over the `testnumeric` table. It is a second scenario (`float8`, not `numeric`) in a test whose name does not say so. A failure there would be reported as `testgetInt`.
- **Request.** A separate test, for example `getIntFromFloat8InRange`, next to the `testgetLong` family. This is taste: the two readings are both acceptable.
- **Level.** The behavior is observable only through `ResultSet`, which needs a server. `readLongValue` is private and `PgResultSet` has no in-process constructor path here, so a server test is the smallest level. This is not a finding.
- **Fixture.** The test reuses the `ResultSetTest` fixture, so it is not a copy.
- **Minor.** The blank line before the closing brace at 605 is stray whitespace. It is churn and not requested.

## Item 4: names by content, not by position
**Finding (taste): the comment `// test for Issue #2748` names an issue number.**
- It says nothing about content. A reader of the file learns nothing about the case.
- Request: a test name or comment that states the rule, for example `float8 2.0 converts to int`. Test-authoring §7 allows one past-tense sentence of the defect in a regression test's comment, and an issue number does not count as content.
- No ordinals or positions are used elsewhere.

## Item 5: the failure report
**none.**
- `assertEquals(2, rs.getInt(1))` prints both operands.
- `assertTrue(rs.next())` is a boolean on a boolean-returning method.
- If the reported bug returned, `getInt` would throw with `Bad value for type int : 2.0`, which names the symptom.

## Item 6: what the writer says it verified
**Finding (substantive): no evidence that the test fails on the base commit.**
- Neither the commit message nor the pull request description (title only) states a red run or a mutation verdict.
- By inspection the new assertion would throw on the base commit. For `d = 2.0`, `d <= nextDown((double)Long.MIN_VALUE)` is false, so the code throws the reported exception.
- Request: state the red run on `2956b74`. The skill says not to run the suite to supply it.
- The test also does not close its `Statement`. The surrounding code does the same, so this is not a finding.

## Item 7: siblings of the change
- **Helper `readLongValue`.** It has four callers: `getByte` (2415), `getShort` (2474), `getInt` (2501) and `getLong` (2529). All four pass through the single `FLOAT8` branch that this change repairs, so the one-line fix covers all of them. None of the four has a `float8` binary test in this file for the bound.
- **Constant `LONG_MAX_DOUBLE`.** It is read at one site, `PgResultSet.java:3520`.
- **Same-shaped constants.** `LONG_MAX_FLOAT` and `LONG_MIN_FLOAT` (3468-3469) are the `float4` siblings. I checked them for the same copy-paste defect and there is none. `StrictMath.nextDown(Long.MAX_VALUE)` resolves to the `float` overload, giving `2^63 - 2^39`. `LONG_MIN_DOUBLE` is correct.
- **`readDoubleValue`.** It is unrelated: it does no range check, and its callers are `getBoolean`, `getFloat` and `getDouble`.
- **Text path.** It parses the string and does not use these constants.
- The reading of the constants at the call site `f <= LONG_MAX_FLOAT` is correct, and the sibling check of `float4` is untested.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Only `2.0` through `getInt` is tested. The `float8` upper and lower bounds, a negative value, the other getters and the `float4` path have no test or negative control. | Substantive | `ResultSetTest.java:601`, `PgResultSet.java:3470` | 3 |
| No red-run or mutation evidence stated for the regression test | Substantive | `ResultSetTest.java:601` | 6 |
| The new scenario is appended to `testgetInt` after the `numeric` loop and reports as `testgetInt` | Taste | `ResultSetTest.java:601` | 3a |
| The comment `// test for Issue #2748` names an issue number, not the case | Taste | `ResultSetTest.java:601` | 4 |

Not done: I did not run the suite or check that `binary=FORCE` routes the simple `Statement.executeQuery` through `readLongValue`. The drift script's `readDoubleValue` tag is a parse artifact (item 1).
