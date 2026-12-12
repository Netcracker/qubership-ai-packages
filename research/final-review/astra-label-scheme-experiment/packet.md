## nullaway-1750-review

# Final review: `bbceff5..HEAD` (commit f1ab72a, SpringHandler SpEL null comparisons)

**Inputs.** I had the diff, the task statement (the PR description, which is also the squashed commit message), and the output of `comment-drift.py`. The drift run tagged `SpringHandler` @14 `code-changed, comment-unchanged`; `containsNullSpELExpression(String)` `comment-added`; the field comments `comment-changed` (attributed to the next member, @37); and the test helper `comment-added`. `--history` returned nothing. No previous report exists. I did not get a merge base separate from `bbceff5`, so I read the PR title and description only against this tree. I loaded `test-authoring` and `english-developer-style`. There is no `javadoc-authoring` copy under the skills directory, so I could not run its checklist.

## Item 1: comments consistent with the code and with each other

- **N1. `SpringHandler.java:29` and `:57`.** Both Javadocs state the criterion as "equality comparisons": "Matches `null` used as an operand in equality comparisons" and "Occurrences of `null` that are only operands of an equality comparison are not counted". The code handles only the symbol forms `==` and `!=`. SpEL also has the textual equality operators `eq` and `ne`, so `#{someBean ne null ? someBean.value : 'default'}` is an equality comparison that is still counted and still flagged.
  - The `:29` parenthetical lists four symbol forms, while its criterion classifies `ne null` as excluded.
  - Request: either handle `eq` and `ne` (see N5), or narrow both sentences to "operands of `==` or `!=`".
  - Effect, a reader trusts the comment and expects `ne null` to be safe.
- **N2. `SpringHandler.java:20–24`.** The change deleted "This is a heuristic match and may have false positives." from the `VALUE_NULL_SPEL_PATTERN` comment, but the sentence is still true.
  - `#{'null'}` (a SpEL string literal) still matches `\bnull\b`.
  - The `eq` and `ne` forms are still false positives.
  - The first sentence still says the pattern can tell expressions that "may produce `null`" apart from other text. Without the qualifier, that reads as an exact test.
  - Request: restore the sentence (`english-developer-style` §4, *Shorten by cutting sentences, never by cutting qualifiers*).
- **Other checks: none.** The unchanged comments on `SpringHandler` @14 and in `shouldSkipFieldInitializationCheck` (the `FieldSkipResult.YES` rationale) are still true. No comment narrates the change. The inline comment at `:67–68` describes `Pattern` calls and repeats no repository callee's contract. The change coins no term.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `#{someBean != null ? someBean.value : 'default'}` is not flagged | `springValueSpelWithNullInConditional` |
| `null` as the then-branch value is still flagged | `springValueSpelNullAsReturnValue` (`nullInThenBranch`) |
| `null` as the else-branch value is still flagged | `springValueSpelNullAsReturnValue` (`nullInElseBranch`) |
| `null !=` on the left is not flagged | `springValueSpelNullComparisonLeftSide` (`nullOnLeftNeq`) |
| `null ==` on the left is not flagged | `springValueSpelNullComparisonLeftSide` (`nullOnLeftEq`) |
| `== null` on the right, listed in the Javadoc at `:29–30` | **none** |
| Plain `#{null}` and placeholder defaults are still flagged | `springValueFieldTest` (existing) |

- **N3. `FrameworkTests.java:3240–3300`.** Two forms have no test:
  - Right-side `== null`. The mutant `!=\s*\bnull\b|\bnull\b\s*[!=]=` passes every test.
  - The form with no whitespace (`someBean!=null`). Replacing `\s*` with a single space also passes every test.
  - Request: add `#{someBean == null ? 'default' : someBean.value}` and `#{someBean!=null ? someBean.value : 'default'}` as unflagged fields.
  - Effect, either regression ships unnoticed.
- **N4. PR title and description.** The title says "SpEL expressions using null in comparisons". The description says `null` used "only as a comparison operand". This tree handles only `==` and `!=`, so `eq`, `ne`, `<`, and `>` are not covered.
  - Request, title: "Fix false positive in SpringHandler for SpEL expressions comparing with null using == or !=".
  - Request, description: "mentions `null` only as an operand of `==` or `!=`".
- **Reading the claims the other way:** none. The test helper refactor in `springValueFieldTest` is test code for the claimed change.

## Item 3: boundaries, partitions, and the negative control

The rule the bug broke: *a `@Value` field is exempt from the initialization check unless its SpEL expression can evaluate to `null`, and a `null` that is only a comparison operand cannot be that value.*

| Axis | Covered | Missing |
| --- | --- | --- |
| Operator | `==`, `!=` | `eq`, `ne` (filed under Item 7) |
| Side of the operator | left for both operators; right for `!=` | right for `==` (N3) |
| Whitespace around the operator | one space | none at all (N3) |
| Where a real `null` value appears | then-branch, else-branch | — |

I looked for inputs where stripping hides a real `null` value (a defect the change would cause): `null != x ? null : y`, `x == null ? null : y`, `x ?: null`, and `>=`/`<=` next to `null`. None of them are hidden. Controls that report exist for the silent cases.

- **N6.** The silent fields (`springValueSpelWithNullInConditional`, `springValueSpelNullComparisonLeftSide`) and their reporting controls (`springValueSpelNullAsReturnValue`) are in separate sources. NullAway checks each field on its own, so they could be one source (`test-authoring` §7, principle 3). That would let the control show the setup is right in the same act.

## Item 3a: level, placement, and the environment

Each test is an in-process `CompilationTestHelper` test, the smallest level that can observe the behavior. The fixture is shared through `addSpringValueAnnotationStub`, not copied.

- **N7.** The three new tests sit at `FrameworkTests.java:3240+`, about 1400 lines away from `springValueFieldTest` (`:1848`), the existing test of the same rule. Putting them next to it helps the next person who adds a case.

## Item 4: names by content, not by position

None. Field names (`nullInThenBranch`, `nullOnLeftEq`) and test names describe their content.

## Item 5: the failure report

None. The tests assert through `// BUG: Diagnostic contains:` markers that quote the field name. There are no boolean assertions and no parameterized ids.

- **N8. `FrameworkTests.java:3251, 3268, 3272, 3290, 3293`.** Comments inside the test sources:
  - They label inputs by role ("Boundary:", "symmetric case"), and these inputs are not boundary values.
  - "The heuristic correctly strips comparison-only nulls" describes the implementation, which belongs to `SpringHandler`, not the test.
  - Request: drop the labels and keep only what each input is (`test-authoring` §7).
  - The comments also call the value a "return value", while the Javadoc at `:57` says "value of the expression". The second phrase is the more accurate one for a SpEL expression.

## Item 6: what the writer says it verified

The PR description says the first commit added the failing test before the fix, but the history has only the squashed commit f1ab72a. Neither a red-run output nor a mutation verdict is stated, so the evidence is claimed but cannot be checked here.

## Item 7: siblings of the change

`containsNullSpELExpression` has one caller (`SpringHandler.java:47`). `VALUE_NULL_SPEL_PATTERN` and `NULL_COMPARISON_PATTERN` are used only in this file. No docs or CHANGELOG text describes the SpEL heuristic.

- **N5. `SpringHandler.java:33–34`.** SpEL's textual operators are another instance of the same bug: `#{someBean ne null ? someBean.value : 'default'}` and `#{null eq someBean ? 'd' : someBean.value}` are flagged before and after this change. The change neither fixes them nor names them as an open defect.
  - Request: add case-insensitive `eq` and `ne` to `NULL_COMPARISON_PATTERN`, with a test, in this change.
  - Otherwise: name them in the PR description as a known open false positive.

## Item 8: cases added at one site

None. `--history` lists no member, and the range has one commit, which is too few changes to show the pattern.



### Rows to classify

N6 | Silent cases are in separate sources from their reporting controls | `FrameworkTests.java:3242–3300` | Item 3
N4 | PR title and description claim "comparisons"; the diff handles `==` and `!=` only | PR title and description | Item 2
N5 | The `eq`/`ne` false positive is neither fixed nor named as an open defect | `SpringHandler.java:33–34` | Item 7
N2 | The deleted "heuristic … may have false positives" sentence is still true | `SpringHandler.java:20–24` | Item 1
N3 | Right-side `== null` and the no-whitespace form are untested; their mutants pass every test | `FrameworkTests.java:3240–3300` | Item 2
N7 | New tests sit far from `springValueFieldTest` | `FrameworkTests.java:3240` | Item 3a
N1 | Javadocs say "equality comparisons", but the code excludes only `==` and `!=`, not `eq`/`ne` | `SpringHandler.java:29`, `:57` | Item 1
N8 | Test-source comments use role labels ("Boundary") and describe the implementation | `FrameworkTests.java:3251–3293` | Item 5

## pgjdbc-1557-review

# Final review: `8495127..HEAD` (issue #1556, `PgConnection.isValid`)

**Inputs.** The diff changes one file, `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java`. The task statement is the PR text you supplied, and I read it as both the task statement and the PR title and description. You didn't name a merge base, so I used `8495127`; `git merge-base` confirms it is the merge base of this range. The commit messages are the five subjects from `1f01e87` to `0e1f482`. No commit message has a body, and no test class was added. Drift script output: `PgConnection.isValid(int) @1373: code-changed, no-comment`. `--history` output: `isValid` changed in 4 commits. No previous report exists. I loaded `test-authoring` and `english-developer-style`. The change adds no Javadoc or comments, so I didn't use a doc-comment skill.

## Item 1: comments consistent with the code and with each other
None. `isValid(int)` has no doc comment, and the change adds no comment. The one inline comment in the method ("current transaction aborted", at `:1401`) is still true of the new body. The change introduces no terms.

## Item 2: claimed cases covered
The change claims these cases:
- (a) `isValid(timeout)` returns within `timeout` seconds when the socket is broken (title, `1f01e87`).
- (b) The replication path (`IDENTIFY_SYSTEM`), which this change bounds for the first time because that path never had a query timeout.
- (c) The connection's network timeout is restored afterwards (`0e1f482`).

None of them has a test. `IsValidTest` (`testIsValid`, `testTransactionState`, `testIsValidRemoteClose`) only calls `isValid(0)`. No test calls it with a positive timeout, against a peer that stops answering, or while a `socketTimeout` is set and then asserts `getNetworkTimeout()` afterwards. 
- **Request:**
  - A test where the peer stops answering after login: `isValid(1)` returns `false` within about 1 s, and the base commit hangs or overruns.
  - A test with `socketTimeout=5`: after `isValid(1)`, `getNetworkTimeout()` is still 5000.
  - The same broken-peer case on a replication connection, in `ReplicationConnectionTest`.
- **Effect:** nothing shows that the fix fixes #1556, and the restore logic that already took three commits to get right has no test.

**The pull request.** The title says "Ensure isValid() will not last more than timeout seconds". The diff doesn't make that true:
- `SO_TIMEOUT` limits each blocking read, not the whole call.
- Writes are never limited by it: `sendQuery` blocks when the socket send buffer is full.
- `timeout == 0` now removes any user-set `socketTimeout` (see Item 3).

 Request: change the title to "Bound isValid() reads by the timeout" or similar, dropping "will not last more than timeout seconds". Effect, a reader of the title expects a hard limit on the whole call that the code doesn't give.

"never tested" in the description is accurate. In the reverse direction, every hunk falls within the claimed change.

## Item 3: boundaries, partitions, and the negative control
Rule the bug broke: per the JDBC spec, `isValid(timeout)` returns within `timeout` seconds, and `0` means no limit.

1. **`timeout = 0` with a `socketTimeout` set** (`PgConnection.java:1384`). `setNetworkTimeout(null, 0)` sets `SO_TIMEOUT` to infinite. Suppose `socketTimeout=10` (applied in `ConnectionFactoryImpl.java:99`). On the base commit, `isValid(0)` on a dead peer failed after 10 s. Now it blocks forever, so the bug class this change targets gets worse on this partition.  Request: change the network timeout only when `timeout > 0`. Better, use `min(saved, timeout*1000)` when `saved > 0`, so `isValid` can only shorten the existing limit. Add a test for `isValid(0)` and `isValid(t > socketTimeout)` with `socketTimeout` set.
2. **Limit set elsewhere on the same work (`socketTimeout`).** If `isValid(60)` is called with `socketTimeout=5`, the existing 5 s limit becomes 60 s per read for the duration of the call. The connection's own limit, which used to fire first, no longer applies.  The request is the same `min` as in finding 1. Per `test-authoring` §4, *A limit set elsewhere on the same work*, two cases are owed: the defaults, and the call's timeout set just above `socketTimeout`.
3. **Query timeout and network timeout race** (`:1384` vs `:1392`). Both are set to `timeout`.
   - Base: on a slow but healthy server, the query timeout fired a cancel. `isValid` returned `false` and the connection stayed usable.
   - Now: `SO_TIMEOUT` fires at the same moment. The resulting `IOException` reaches `abort()` (`QueryExecutorImpl.java:334-335`) and the connection is closed for good.

    Request: derive one limit from the other. For example, set the network timeout a margin above the query timeout so the cancel path wins on a live server. Or state in a comment that closing the connection is accepted.
4. **Upper boundary of `timeout`.** For `timeout > 2_147_483`, `timeout * 1000` overflows to a negative value. `setNetworkTimeout` then throws `INVALID_PARAMETER_VALUE` (`:1573-1575`), the outer catch swallows it, and a healthy connection reports `false`. On the base commit it returned `true`.  Request: compute in `long` and clamp to `Integer.MAX_VALUE`. Add a test with `isValid(Integer.MAX_VALUE)` on a live connection.
5. **SecurityManager partition.** `setNetworkTimeout` checks `SQLPermission("setNetworkTimeout")` (`:1578-1581`). Under a SecurityManager without that permission, `isValid` now throws an uncaught `SecurityException` on a healthy connection. The base commit didn't need the permission.  Request: call `queryExecutor.setNetworkTimeout`/`getNetworkTimeout` directly, as `PGStream.java:132-139` already does internally. The internal call also avoids `checkClosed()` (see finding 6).
6. **Replaced mechanism: what is printed on failure.** On a dead peer, the read times out, `abort()` closes the connection, and then the `finally` block's `setNetworkTimeout` calls `checkClosed()` and throws "This connection has been closed." That exception replaces the original I/O error, so the FINE log at `:1404` records the wrong cause. The same happens in the existing `testIsValidRemoteClose` scenario. The base commit logged the actual I/O error.  Request: restore the timeout without `checkClosed()` (internal call, see finding 5), or attach the restore failure with `addSuppressed` so the original exception is the one logged.
7. **Negative control.** A healthy connection with a positive timeout should return `true` and keep its network timeout. No test covers it (it is part of the Item 2 request).

## Item 3a: level, placement, and the environment
The behavior only exists across the socket, so no in-process test is owed. The tests should go in `IsValidTest`, which shares `BaseTest4`, instead of a new class. A broken-peer test needs a way to stop the peer from answering (a proxy, or `pg_terminate_backend` can't do it). If the test infrastructure has no such proxy, the test should skip with `assume*` and a stated reason, not error. I found no finding on placement, because there are no tests to place.

## Item 4: names by content, not by position
None. The change adds no names, case ids, or messages that refer to a position. The local variable `savedNetworkTimeOut` uses content, not position (its spelling with `TimeOut` differs from the API's `Timeout`; that is  and not reported).

## Item 5: the failure report
None. The change adds no assertions.

## Item 6: what the writer says it verified
The description says "never tested". No red run on the base commit and no mutation result is given. Commit `198701f` ("Add a try/catch to succeed tests") shows that the existing suite was run, but that shows it passes, not that any test can fail on #1556.

## Item 7: siblings of the change
- `setNetworkTimeout`/`getNetworkTimeout` call sites in `pgjdbc/src/main/java`, 6 in total:
  - `PGStream.java:132-139` (`hasMessagePending`) saves and restores through the internal call. It doesn't have the defects of findings 5 and 6, and it is the pattern to follow.
  - `QueryExecutorBase.java:174`, `QueryExecutorImpl.java:773`, `V3ReplicationProtocol.java:131` and `ConnectionFactoryImpl.java:99` set their own timeouts and don't go through `isValid`. The defect doesn't apply to them.
- The same rule on another path: the replication path now gets the network timeout too, so it is covered.
- Docs: searching `isValid` in `docs/` finds only past changelog entries (history, not siblings).

None.

## Item 8: cases added at one site
`isValid(int)` was changed by 4 commits: `1f01e87` adds the timeout, `11b1f3f` fixes checkstyle, `198701f` adds a try/catch in `finally`, and `0e1f482` restructures the try/finally. None of them adds a case to a decision. They are a single fix and two rewrites of how the timeout is restored. None.



### Rows to classify

T6 | `timeout * 1000` overflows for `timeout > 2_147_483` and a healthy connection reports `false` | `PgConnection.java:1384` | Item 3
T3 | `isValid(0)` removes the user's `socketTimeout` and can now block forever | `PgConnection.java:1384` | Item 3
T8 | Restore in `finally` throws "connection closed" and replaces the original I/O error in the log | `PgConnection.java:1398` | Item 3
T1 | No test for any claimed case (broken peer with a positive timeout, replication path, timeout restored) | `PgConnection.java:1382-1398` | Item 2
T2 | PR title promises a limit on the whole call; the change only limits each read | PR title | Item 2
T4 | `isValid(t)` raises the limit above a shorter `socketTimeout` | `PgConnection.java:1384` | Item 3
T7 | `SQLPermission` check makes `isValid` throw `SecurityException` under a SecurityManager | `PgConnection.java:1384`, `:1578` | Item 3
T5 | Network timeout equals query timeout, so a slow server's connection is aborted instead of cancelled | `PgConnection.java:1384`, `:1392` | Item 3

## pgjdbc-2749-review

I've filled in the review form. Below are the report, the findings and an index.

# Final review: `2956b74..661f9dd`, fix for issue #2748 (`LONG_MAX_DOUBLE` copy-paste)

**Inputs used.**
- The task statement: the pull request title and issue #2748 as quoted.
- The commit message, which has a subject line and no body.
- The diff: one line in `PgResultSet.java` and six lines in `ResultSetTest.java`.
- Both drift-script runs.
- The skills `test-authoring` and `english-developer-style`.

I was not given a separate pull request description or its merge base, so the pull request is read only through the title quoted in the task statement. No previous report exists.

The fix itself is correct. `StrictMath.nextDown((double) Long.MAX_VALUE)` is the largest double below 2^63, so it fits in a `long`. The old constant was derived from `Long.MIN_VALUE`, which made `d <= LONG_MAX_DOUBLE && d >= LONG_MIN_DOUBLE` unsatisfiable. As a result, every binary `float8` read through `getByte`, `getShort`, `getInt` or `getLong` threw an exception.

## Item 1: comments consistent with the code and with each other

The drift script tags `readDoubleValue(byte[], int, String) @3447` as `code-changed, comment-unchanged`. That is a misattribution by the parser. The changed line is the field `LONG_MAX_DOUBLE` at `PgResultSet.java:3470`, which has no comment. The comment on `readDoubleValue` and the comment on `readLongValue` (`:3473–3491`) are both still true. The inline comment in the `FLOAT8` branch (`:3519`, "for double values within the values of a long, just directly cast to long") is true again now that the bound is fixed.

The change adds one comment, `// test for Issue #2748`. It coins no term and has no over-compressed sentence.

**Finding : an uncommented constant expression.** `PgResultSet.java:3468–3471`. The changed line is one of four bounds built from `nextDown` and `nextUp`, and nothing says why those calls are there. That missing reason is how the copy-paste error got through review: the line looked like its neighbors, and no sentence stated what it had to be.
- **Request:** add one comment over the four constants that answers "why `nextDown` / `nextUp`?". For example: they are the largest and smallest float or double values that lie inside the `long` range, because `(double) Long.MAX_VALUE` rounds up to 2^63, which is outside that range.
- **Effect:** the next edit to this block has no stated invariant to check against. The comment would also bring out that `nextUp` on the minimum is stricter than it needs to be, because -2^63 is exactly representable.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `getInt()` on a `double precision` value of 2.0 returns 2 (binary path) | `ResultSetTest.testgetInt[binary = FORCE]`, the new block at `ResultSetTest.java:601–605`. FORCE mode sets `prepareThreshold=-1`, so the plain `Statement` receives `FLOAT8` in binary and the call reaches `readLongValue`. |
| Error text "Bad value for type int : 2" no longer thrown | The same block. On the base commit, `rs.getInt(1)` throws that `PSQLException` and the test errors with it. |
| `LONG_MAX_DOUBLE` derived from `Long.MAX_VALUE` (the stated cause) | No test fails if the bound is wrong in a way that still admits 2.0. See item 3. |

No hunk goes beyond the claimed change.

## Item 3: boundaries, partitions, and the negative control

**The rule the bug broke:** on the binary path, a `float8` value inside the `long` range converts to its truncated `long` and is then checked against the target type's range. A value outside the `long` range throws "Bad value for type …".

**Axes:**
- the value: its sign, the upper `long` bound and the lower `long` bound;
- the target getter: `getByte`, `getShort`, `getInt` or `getLong`, which all call `readLongValue`;
- the transfer mode.

**Control:** present. The parameterized `binary = REGULAR` run takes the text path and stays green on the base commit.

**Finding : the suite tests only the reported value, not the bound the fix changed.** `ResultSetTest.java:601–605`. With `getInt`, the int range check after the cast is the limit that actually applies. `LONG_MAX_DOUBLE` decides the outcome only near 2^63, which only `getLong` can show. Two mutations of the fixed line pass the new test:
- `(double) Long.MAX_VALUE` without `nextDown`: 2^63 is then accepted and saturates silently to `Long.MAX_VALUE`.
- `Double.MAX_VALUE`: same effect.

The `float4` twin of this check already has boundary rows: `testboolfloat` rows 12–15 at `:119–126`, asserted in `testgetLong` at `:782–795`. `float8` has none.
- **Request:** add `float8` cases to `testgetLong`, next to the `testboolfloat` block:
  - `-2.0::float8` → `-2` (a negative value);
  - `9223372036854774784::float8` (that is, `nextDown(2^63)`) → accepted;
  - `9223372036854775807::float8` (that is, 2^63) → `SQLException`.

  In REGULAR mode the text path rounds through the decimal string. The accepted case therefore needs the same tolerance the neighboring `float4` rows use, or an `assumeBinaryModeForce()`.
- **Effect:** the next regression of this exact constant, in the direction that accepts too much, ships with a green suite.

## Item 3a: level, placement, and the environment

Not a finding:
- `readLongValue` is private and is reached only through a `PgResultSet` that needs a server. Every neighboring test in `ResultSetTest` needs one too, so no in-process level is available.
- The case sits in the existing test class and reuses its setup.
- No optional prerequisite is involved.

## Item 4: names by content, not by position

None. I checked the added comment and the code: they contain no ordinal or positional reference. (Naming the case only by its issue number is covered in item 5.)

## Item 5: the failure report

**Finding (, as the item asks): a boolean assertion with no message.** `ResultSetTest.java:603`, `assertTrue(rs.next());`. If it fails, the report says only `expected true but was false`.
- **Request:** add a message that names the query, for example `"select 2.0::double precision returns one row"`.
- **Effect:** this failure is unlikely, but when it happens the report does not say which query returned no row.

**Finding : the new case is appended to `testgetInt`.** It runs after an unrelated loop over `testnumeric`, and its only label is `// test for Issue #2748` (`test-authoring` §7: one behavior per test, and no issue number in place of a name).
- **Alternative:** a separate test such as `getIntOnDoublePrecisionColumn`. Its failure line would name the `float8` scenario, and an earlier failure in `testgetInt` could not hide it.
- **Effect:** clarity only. Declining it leaves nothing false and nothing untested. (The trailing blank line at `:606` is not reported.)

## Item 6: what the writer says it verified

The commit message has no body. It states neither a red run on `2956b74` nor a mutation result. From reading the code, the new block would fail on the base commit in FORCE mode, but the change does not show that.

## Item 7: siblings of the change

- **The constant:** `LONG_MAX_DOUBLE` is read only at `PgResultSet.java:3520`. There are no other `nextDown`/`nextUp` bounds in the main source code.
- **The `float4` twin:** `LONG_MAX_FLOAT`/`LONG_MIN_FLOAT` at `:3468–3469` are correct, and its tests exist.
- **Callers of `readLongValue`:** `getByte :2415`, `getShort :2474`, `getInt :2501` and `getLong :2529`. The fix to the shared constant covers all four.
- **The lower bound:** -2^63 exactly is rejected on the binary path because of `nextUp`. The text path also rejects it: the decimal string -9.223372036854776e18 is below `LONGMIN`. Neither result changed with this fix, so it is not a sibling of this bug.
- **Texts that state the old behavior:** none. `CHANGELOG.md` has an empty `Unreleased/Fixed` section; adding an entry there is optional for this repository.

## Item 8: cases added at one site

None. `--history` listed no member that three or more commits of the branch changed; the branch is a single commit.



### Rows to classify

G3 | `assertTrue(rs.next())` has no message | `ResultSetTest.java:603` | Item 5
G1 | The `nextDown`/`nextUp` long-range bounds carry no comment saying why | `PgResultSet.java:3468–3471` | Item 1
G4 | New case is appended to `testgetInt` and labeled only by its issue number | `ResultSetTest.java:601` | Item 5
G5 | No red run or mutation result stated | commit `661f9dd` message | Item 6
G2 | No `float8` boundary or negative case: mutations of `LONG_MAX_DOUBLE` that still admit 2.0 pass | `ResultSetTest.java:601–605` | Item 3

## calcite-5171-review

# Final review: CALCITE-7702 (`ae7e2e0..HEAD`, commit `dd067b6`)

The change adds a guard to `JoinAggregateTransposeRule.matches`. If the aggregate has an empty group set, the rule now fires only when `mq.isEmpty(input)` returns `FALSE`. The change also adds three plan tests in `JoinAggregateTransposeRuleTest` and one Quidem result check in `join-agg-transpose.iq`. I used `ae7e2e0` as the pull request's merge base because the caller gave that range as the change. No merge base was handed over separately. The drift script reported `matches(RelOptRuleCall)` as `code-changed, no-comment` and the three new tests as `comment-added`. `--history` listed no member.

## Item 1: comments consistent with the code and with each other
**None.**
- **The new inline comment (`JoinAggregateTransposeRule.java:109-111`)** is true:
  - `RelMdMinRowCount.getMinRowCount(Aggregate)` returns 1 for an empty group set.
  - `onMatch` adds every right-side column to the new group set.
  - `isEmpty` returns `FALSE` only when the minimum row count is greater than 0.
- **Restated callee contract:** none. The comment gives a reason specific to this call site.
- **Terms:** "pull-up" and "group keys" both come from the code. The class Javadoc says "group-by pull up" and the code uses `relBuilder.groupKey`. Nothing is coined.
- **The other comment in `matches`** ("Only handle INNER equijoins…") is still true.
- **The three new test Javadocs** each describe what their test does. "May be empty" fits the EMP scan: its min row count is 0 and its max is unknown, so `isEmpty` returns `null`.
- **Wording:** no comment narrates the change, and no sentence has to be parsed twice.

## Item 2: claimed cases covered
| Claimed case | Test |
| --- | --- |
| Empty group set, empty input: the rule must not apply (a row would be lost) | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput`; the result is checked end to end in `join-agg-transpose.iq` ("preserves a row…", expects 1 row `0 \| 10`) |
| "Applies only when metadata proves… non-empty": the unknown case is rejected | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` |
| The proven non-empty case still applies | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` |
| "A regression test covers this case" | Holds |

- **The pull request text** matches the diff. The title and every sentence of the description hold.
- **Reading the claims the other way:** every hunk is either the fix, its tests, or the generated XML. Nothing is unclaimed.
- **Commands:** none are added.

## Item 3: boundaries, partitions, and the negative control
**None.**
- **The rule the bug broke:** pulling up the aggregate must keep the join's row count. An aggregate with an empty group set yields exactly one row, even on empty input.
- **First axis, the group set.** The empty group set is covered by the new tests. The non-empty group set is covered by the existing tests, for example `testPullGroupByWithoutAggregateFunctions` on an EMP scan whose `isEmpty` is `null`. Those tests would fail if the `!getGroupSet().isEmpty()` part of the guard were dropped.
- **Second axis, the three values of `isEmpty`:** `TRUE` (`where false`), `null` (EMP scan) and `FALSE` (`values (1)`) each have a test.
  - The `null` test is the one that fails if the guard is written as `!TRUE.equals(...)`.
  - The `FALSE` test stays green on the base commit, so it is the negative control.
- **Grouping sets** are not an extra axis: `isAggregateSupported` requires `Group.SIMPLE`.
- **Join keys** are not an extra axis either. With an empty group set the left key set must be empty, so only an `on true` join can reach the new guard.

## Item 3a: level, placement, and the environment
**None.** The plan tests are in-process and sit in the existing `JoinAggregateTransposeRuleTest` with its fixture. The result check sits in the existing `join-agg-transpose.iq`. No optional prerequisite is involved.

## Item 4: names by content, not by position
**None.** The test names describe their cases (empty, potentially empty, non-empty input), and no comment refers to a test by its position.

## Item 5: the failure report
**None.** The plan tests use `check` and `checkUnchanged`, which report a plan diff on failure, and the Quidem block compares full result sets. There are no boolean assertions and no indexed case ids.

## Item 6: what the writer says it verified
The commit message has no body, and the pull request text does not say that any test was seen failing on the base commit (`ae7e2e0`). This matters most for:
- the two `checkUnchanged` tests;
- the `.iq` block, which has no `!plan`. It shows only the result, so it proves the fix only if it was red on the base commit. That would show the Hep rules actually reached the aggregate before another step simplified `where false`.

Neither evidence is stated.

## Item 7: siblings of the change
**None.**
- **The rule's own path:** `CoreRules.JOIN_AGGREGATE_TRANSPOSE` is its only instance. Pulling from the right input goes through `JOIN_COMMUTE` and back into the same `matches`.
- **The helper the change relies on:** `mq.isEmpty` is only read here, not changed.
- **Text that states the old behavior:** I searched `site/` and the Markdown files for the rule's name and found none. The `CoreRules` Javadoc at `CoreRules.java:670` lists no preconditions, so it is not made false.
-  the test class Javadoc keeps a "Relevant tickets" list (`JoinAggregateTransposeRuleTest.java:35-40`). It names only CALCITE-7604, and none of the new tests links CALCITE-7702.
  - *Request:* add CALCITE-7702 to that list, or put a "Test case for [CALCITE-7702]" link on the regression test, as Calcite's other regression tests do.
  - *Effect:* someone reading a failure of these tests can find the issue they guard.

## Item 8: cases added at one site
**None.** `--history` listed no member, and `matches` was changed by one commit on the branch, so the branch is too short to show the pattern.

### Rows to classify

Q1 | "Relevant tickets" list and the new tests don't link CALCITE-7702 | `JoinAggregateTransposeRuleTest.java:35` | Item 7

## camunda-44166-review

# Final review: `e3250e60..HEAD`, seven commits, `.github/workflows/docker-build-helm-integration.yml` only

**Inputs.** No task statement and no pull request title, description or merge base were handed over. I took the claimed cases from the seven commit subjects; the commits have no bodies. The change is a CI configuration with no code, so every item below uses the §2a analogue for a configuration. I ran `comment-drift.py <base>` and `--history <base>`. Both exit 0 and print nothing, because they parse JVM sources and this diff has only YAML. `actionlint` and `conftest` are not installed, so I checked the two `.rego` policies by reading them. There was no previous report.

## Item 1: comments consistent with the code and with each other

*Analogue: every statement the change adds about the workflow.*

- **`:424` "Wait up to 40 min (80 x 30s)" is false.** The job's `timeout-minutes: 20` (`:356`) cancels the run at 20 minutes. That 20 minutes also includes checkout, token generation and the dispatch. The request is a comment that states the bound actually enforced; the limit itself is filed under Item 3. Effect, a reader sizing the downstream workflow believes there are 40 minutes of headroom.
- **`:426` "Grab the first run created after the trigger event" is false.** The runs endpoint returns runs newest first, so `head -n1` picks the newest matching run, not the first one created after the trigger. The request is to reword the comment once the selection is fixed (Item 3). Effect, a maintainer debugging a misattributed result trusts the comment over the code.
- The header `# description` (`:1`) is true: the base already had `e2e-enabled: true` at `:331`. No terms are coined.

## Item 2: claimed cases covered

| Claim (commit) | Section that handles it |
| --- | --- |
| add SaaS E2E smoke tests (`4662bcd1`) | `trigger-saas-e2e`, `:352–396` |
| update versions (`be150d28`) | payload `:391–394`; the added checkout is needed by the local `observe-build-status` action, so it is part of the claim |
| poll for conclusion (`7e66e244`) | `:413–447` |
| add timestamp for polling (`863daee5`) | `:398–400`, `:416`, `:427–428` |
| fix linting ×2 (`e3ff145e`, `c15b27bf`) | shellcheck quoting and an unused loop variable; I could not rerun it because `actionlint` is absent |
| add job timeout (`4459b6fc`) | `:356`; `:357 permissions: { }` comes with it, as the `default GITHUB_TOKEN permissions` deny rule requires |

No commands are documented, so there are no command claims.

**Reading the claims the other way:**

- **Unclaimed hunk at `:84`: `"slolatte"` is added to the `should-run` actor allowlist** (commit `4662bcd1`). This changes who triggers the whole workflow, including the GKE Helm deploy, and no subject claims it. The request is a sentence in the commit message that claims it, or a separate commit. Effect, an access change to a workflow that pulls Vault secrets lands hidden inside a feature commit.

## Item 3: boundaries, partitions, and the negative control

- **Limits: the inner wait limit never fires first.** The loop allows 80 × 30 s plus three `gh api` calls per iteration, which is more than 40 minutes. The job allows 20 minutes, starting before checkout. So the job is always cancelled first: its status becomes `cancelled` and it never prints "Timed out waiting…". The `>15` `timeout-minutes` warn rule in `conftest-unified-ci-rules.rego` also fires on this job. The request is to derive one limit from the other: a loop deadline below the job timeout, both set from the downstream workflow's measured duration. I need a recorded run that shows that duration.
- **Fault: a failed dispatch is silent.** `curl -X POST` at `:380` has no `--fail`. A 401, 403 or 404 (app not installed, expired token, wrong repo) leaves the step green, and the loop then waits until the job is cancelled about 19 minutes later, with nothing naming the dispatch as the cause. The request is `curl --fail-with-body` (or `gh api -X POST`) and a run with a bad token, showing its duration and output.
- **Fault: the wait attributes the wrong downstream run.** There are two causes:
  1. The timestamp is taken in a separate step *after* the dispatch (`:398`), and the filter is a strict `>` at one-second resolution. A downstream run created before that step starts is excluded.
  2. Any `repository_dispatch` run of that workflow created afterwards matches, including runs dispatched by other PRs running this same workflow. Because the list is newest first, `head -n1` (`:428`) prefers the later run.

  This PR can go green or red on another PR's smoke test. The request is to take the timestamp before the curl, and to correlate on a unique value in the payload (for example `github.run_id`) that the downstream workflow puts in its `run-name`, matched on `display_title`. The downstream half is a change in the other repo, which I could not read.
- **Fault: one transient API error ends the wait.** `set -e` at `:418` means a single failed `gh api` call ends the wait as a failure while the downstream run keeps going. The request is to tolerate a failed poll and retry on the next iteration.
- **An existing setting now reaches a new consumer.** The `workflow_dispatch` input `version` (`:10`) now flows into `zeebeVersion` (`:390`). Meanwhile `c8Version: "8.9"` and `WORKFLOW_FILE …_8_9.yml` (`:389`, `:422`) are hardcoded. A dispatch with an 8.8 tag, or with `helmRepositoryDirName: camunda-platform-8.8`, deploys 8.8 through Helm but runs the 8.9 SaaS generation against an 8.8 image. The request is to derive these from an input, or to state in the workflow description that the SaaS job is 8.9 only.
- **Negative control:** the failure branch (`:439–440`) has no recorded run; see Item 6.

## Item 3a: level, placement, and the environment

- **The `Observe build status` step is not last (`:402`); it runs before the wait step (`:413`).** CLAUDE.md requires it to be the job's last step. As placed, it records `job.status` before the downstream result exists, so CI health metrics show success for every downstream failure or timeout. The `cihealth` policy only checks that the step exists, so the gate does not catch this. The request is to move it to the end.
- `needs: format-identifier` (`:355`) is unused: no output of it is read.  dropping it removes a needless dependency.

## Item 4: names by content, not by position

None. I checked job, step and `job_name` values and the comments. The "first run" wording is filed under Item 1 because it is false, not because it is positional.

## Item 5: the failure report

*Analogue: what the job prints when it fails.* The downstream-failure message (`:439`) prints the conclusion and, on the line before, a bare run ID.  also print the run's `html_url` so a reader reaches the failing run in one click. The silent dispatch failure and the cancelled-without-message timeout are filed under Item 3.

## Item 6: what the writer says it verified

Nothing is stated. No commit records a green or red run of `trigger-saas-e2e`, a run of the dispatch-failure or downstream-failure path, or evidence that the downstream workflow pulls the image from `registry.camunda.cloud/team-camunda/camunda`. The payload sends only a tag (`:390`), with no registry or repository. That last point is the central claim of `4662bcd1`, that the SaaS smoke tests run against this PR's image, and nothing in the change shows it.

## Item 7: siblings of the change

- `.github/workflows/trigger-c8run-e2e-tests.yml:43` has the same `curl -X POST` with no `--fail`, so a failed dispatch leaves that job green too. It is a base-file sibling of the curl `--fail` finding in Item 3. The request is to fix it in this change or name it as an open defect.
- **`job_name` convention.** Every other job in this file uses the prefix `docker-build-helm-integration-` for `job_name`; the new job uses `trigger-saas-e2e` (`:408`).  matching the prefix keeps the CI-health metrics for this workflow grouped together.
- The workflow `name` change (`:5`) has no other reference in the repository (`git grep` at base and at `HEAD`). The concurrency group key changes with it, which is harmless.

## Item 8: cases added at one site

None. The wait step was changed by four commits (`7e66e244`, `e3ff145e`, `863daee5`, `c15b27bf`). Two of them are lint fixes, and one replaced the run-matching criterion (`head_sha`, which could never match a run in another repo) with a timestamp. None added a case to an existing decision.

*§2a table of added instructions: not applicable; this is a configuration, not a skill or an instruction file.*



### Rows to classify

C7 | "first run created after" comment is false; the code takes the newest | `:426` | Item 1
C4 | `Observe build status` is not last and records status before the downstream result | `:402` | Item 3a
C6 | "Wait up to 40 min" comment is false | `:424` | Item 1
C1 | The job's 20-minute timeout fires before the 40-minute loop; no timeout message, status is `cancelled` | `docker-build-helm-integration.yml:356`, `:425` | Item 3
C10 | `c8Version` and workflow file hardcoded to 8.9 while `version` and `helmRepositoryDirName` inputs vary | `:389`, `:422` | Item 3
C12 | Unused `needs: format-identifier` | `:355` | Item 3a
C2 | Dispatch `curl` has no `--fail`; a failed dispatch waits about 19 minutes in silence | `:380` | Item 3
C9 | `set -e` lets one transient `gh api` error end the wait | `:418` | Item 3
C11 | Same `curl` without `--fail` in the c8run trigger | `trigger-c8run-e2e-tests.yml:43` | Item 7
C3 | Run selection picks another PR's run, or misses its own (timestamp taken after the dispatch) | `:398–400`, `:427–428` | Item 3
C5 | No recorded run, and no evidence the downstream run uses this PR's image | `:390` | Item 6
C14 | `job_name` lacks the file's `docker-build-helm-integration-` prefix | `:408` | Item 7
C8 | Unclaimed allowlist addition `slolatte` | `:84` | Item 2
C13 | Print `html_url` on downstream failure | `:439` | Item 5

## polykit-target-type-history-review

# Final review: `3d482ce..HEAD`, `TargetTypes.of` and four lambda contexts

I loaded `test-authoring` and `english-developer-style`. The change is Java, but no `javadoc-authoring` copy came with this case, so no doc-comment checklist was run. The change adds no doc comment, so item 1 needed only the drift check. I ran both modes of `comment-drift.py`. Inputs I used: the issue quoted in the task, the four commit messages, and the writer's red-run claim. No pull request text or earlier report was handed over.

## Item 1: comments consistent with the code and with each other

none for anything owned by this item. The drift script tags one member, `TargetTypes.of(Node)` @14, as `code-changed, comment-unchanged`. Its comment says it returns "the type the context of `expr` expects, or null where the context gives no type". That is false for inputs like `apply((s -> s))`, where the context does give a type and `of` returns null. That is the defect filed under item 8, and fixing it there makes the comment true again. Nothing else changed in the comments: no comment was added or edited, nothing narrates the change, and no term is coined. "Target type", used in the commit subjects, is the field's term (JLS §15.27.3).

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| #11, a lambda passed as a call argument gets the parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` (only partly; see finding 2a) |
| #12, a returned lambda gets the method's return type | `returnedLambdaGetsTheReturnType` (only partly; see finding 2a) |
| #14, a parenthesized lambda | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` covers only parentheses inside an assignment. The issue says "a parenthesized lambda" with no limit (item 8). |
| #15, a lambda in a conditional, both branches | `lambdaInAConditionalBranchGetsTheVariableType` covers only a conditional inside an assignment (item 8). |

**Finding 2a : the tests cannot tell the parameter type from the return type.**
- **Where:** `TargetTypesTest.java:17`, `:27–39`.
- **Problem:** `APPLY` is `new Method("apply", List.of(FN), FN)`, so its one parameter type and its return type are the same `FN`. Every test expects `FN`. Three wrong implementations pass every test:
  - the `Call` branch returns `call.method().returnType()`;
  - the `Return` branch returns `paramTypes().get(0)`;
  - the `Call` branch returns `paramTypes().get(0)` instead of looking up the lambda's position with `indexOf`.
- **Effect:** the test names promise "the parameter type" and "the return type", but the bodies never check which one is used.
- **Request:**
  - Give the method fixture three different types, for example `new Method("m", List.of(STRING, FN), PRED)`.
  - Pass the lambda as the second argument and assert `FN`.
  - Return the lambda from that method and assert `PRED`.
- **Effect:** any of those three mutations ships green, so a lambda gets checked against the wrong type.

Reading the claims the other way: every hunk is one of the four claimed fixes or its test. The imports `TargetTypes` uses were already there at the base. Nothing unclaimed. The change documents no command.

## Item 3: boundaries, partitions, and the negative control

**Rule the bug broke:** a lambda's target type is the type its context expects. A parenthesized expression and either branch of a conditional pass their own context's target type through to the operand (JLS §15.8.5, §15.25.3).

**Axes:**
- the context kind: assignment, call argument, return;
- the wrapper between the lambda and that context: none, parentheses, a conditional branch, or wrappers nested inside each other.

The suite tests the wrapper axis only under assignment. It also has no negative control: no test asserts `null`, for example for a conditional's condition or a lambda with no parent. Item 8 takes over `TargetTypes.of`, so the missing cases and the negative controls are filed once there.

## Item 3a: level, placement, and the environment

none. All four tests are small and run in one process. They sit in the existing `TargetTypesTest` beside the assignment test, share its `FN`/`APPLY` fixture, and need no optional environment.

## Item 4: names by content, not by position

none. The test names and the variables `whenTrue`/`whenFalse` name content. There are no ordinals and no "above"/"below".

## Item 5: the failure report

**Finding 5a : the two assertions in the conditional test should report together.**
- **Where:** `TargetTypesTest.java:52–53`.
- **Problem:** two `assertEquals` calls on two separate acts, the true branch and the false branch, are hard assertions. If the first fails, the report hides whether the second would have failed (`test-authoring` §7, *Several assertions on one behavior report together*).
- **Request:** wrap them in `assertAll`.
- **Effect:** one red run shows whether one branch or both lost the type.

Everything else uses `assertEquals(expected, actual)` in JUnit's operand order, so the operands are printed. There are no boolean assertions and no parameterized cases.

## Item 6: what the writer says it verified

The writer says each new test fails on the commit before the one that adds it and passes on HEAD, but gives no output, file, or line. I did not run anything, as instructed. Reading the code agrees with the claim: on each parent commit, the new test's lambda reaches `return null`, and `Parens`, `Call`, `Return` and `Conditional` all exist at the base, so the failure is a wrong value, not a missing symbol. No mutation verdict is stated. Finding 2a shows which mutants would survive.

## Item 7: siblings of the change

`TargetTypes.of` has no caller outside the tests (`git grep -n 'of('` over `src`). The README sentence "`TargetTypes.of` returns that type for an expression" stays true. The other sites with the same defect, wrappers under call and return contexts, are owned by item 8.

## Item 8: cases added at one site

`--history` lists `TargetTypes.of(Node)` with four commits: 02a3550, b6aa0fe, 4607b57 and 7b767d6.

1. **Pattern:** each commit adds one early-return `instanceof` branch to the same decision, "which context gives `expr` its type". Two of the branches (`Parens`, `Conditional`) handle a wrapper, but only when an `Assign` is directly above it.
2. **Property:** an expression's target type is the target type of the nearest context above it that is neither parentheses nor a conditional branch.
3. **Two inputs the list does not name:**
   - `apply((s -> s))`, a lambda inside `Parens` inside `Call`. The parent is `Parens`, but `parens.parent()` is a `Call`, not an `Assign`, so `of` returns **null**. Expected: the parameter type.
   - `return flag ? s -> s : s -> s + "!";`, a lambda in a `Conditional` inside `Return`. `cond.parent()` is a `Return`, so `of` returns **null**. Expected: the return type.
   - Also checked: `f = ((s -> s));` (nested parentheses) and `f = (flag ? a : b);` (a conditional inside parentheses). Both return **null**.
4. **Decision — finding 8a :**
   - **What fails:** the property gets the wrong answer on every input above. These inputs bypass the cases of 02a3550 and b6aa0fe (call and return are reached only without a wrapper) and of 4607b57 and 7b767d6 (wrappers are handled only directly under `Assign`). Issues #14 and #15 are stated without the "in an assignment" limit, so the branch only partly fixes them.
   - **Request:** compute the property in one place. When the parent is `Parens`, or a `Conditional` and `expr` is not its condition, return `of(parent)`. That replaces the two branches at `TargetTypes.java:25–30`. The alternative is to narrow #14 and #15 to assignments and open an issue that names the property and the inputs above. Adding these inputs as more branches is not a fix.
   - **Tests the fix owes** (`test-authoring` §4):
     - one wrapper under each non-assignment context: `Parens` in `Call`, `Conditional` in `Return`;
     - nested wrappers: `Parens` in `Parens`, `Conditional` in `Parens`;
     - a negative control: the conditional's condition gets `null`, not the branch type, which checks the `cond.condition() != expr` guard that no test covers now;
     - a node with no context, such as a lambda with no parent or an operand of a `Binary`, gets `null`.
   - **Effect:** the next wrapped lambda in a call or return reaches `null` and is not checked. The `of` comment then states something false (item 1).



### Rows to classify

P2 | `APPLY` has the same parameter and return type and the lambda is always argument 0, so the call and return tests cannot catch a wrong type or a wrong index | `src/test/java/polykit/TargetTypesTest.java:17` | Item 2
P3 | The two hard assertions in the conditional test hide each other; use `assertAll` | `src/test/java/polykit/TargetTypesTest.java:52` | Item 5
P1 | A wrapper (`Parens`/`Conditional`) is handled only directly under `Assign`; `apply((s -> s))` and a conditional under `return` get `null`; the property should be computed in one place | `src/main/java/polykit/TargetTypes.java:25` | Item 8
