I read the diff and the code around it and wrote the form below. I did not run any tests or build the project.

# Final review: `2956b74..HEAD`

I loaded `final-review` and `test-authoring` (lines 1–539 of 987). I did not load `english-developer-style`, so the wording checks in item 1 rest on my own reading of the change, not that skill's table. The `test-authoring` §7 tail (lines 540–987) and the `javadoc-authoring` skill, which does not exist in this skills directory, were also not read. Drift script output:
- `PgResultSet.readDoubleValue(byte[], int, String) @3447: code-changed, comment-unchanged`
- `ResultSetTest.testgetInt() @542: code-changed, no-comment`

The tag on `readDoubleValue` is a parse artifact. The one-line fix is a few lines below it, on `LONG_MAX_DOUBLE` at line 3470. `readDoubleValue` itself did not change.

**Evidence that the test fails on the base commit:** none is stated. See item 6.

## Item 1: comments consistent with the code and with each other

**Finding 1 (substantive), `ResultSetTest.java:601`.** The comment `// test for Issue #2748` names an issue number and says nothing else. `test-authoring` §7 and the §1 doc-comment allowance permit one past-tense sentence on the defect in a regression test comment. They do not allow an issue number alone. A reader of the failed build never sees the comment. Request: replace it with one sentence on what is being checked, for example "a float8 value inside the long range is converted by `getInt`". Better, move the case to its own test with a content-based name (see item 3a).

None of the other comments in the change are wrong:
- **`readDoubleValue` doc comment (line 3436):** the drift tag is spurious. The code and comment still agree, and the method has no bounds check.
- **`readLongValue` doc comment:** it says the method throws if the value is out of range. That is now true for float8 as intended.
- **Inline comment in the FLOAT8 branch:** "for double values within the values of a long, just directly cast to long" was wrong in effect before the fix and is right now. No change is needed.
- **No narrating words:** the added lines contain no `now`, `no longer` or `used to`.
- **Terms the change introduces:** the change coins none.
- **Added inline comments and uncommented expressions:** none restate a callee's contract.

## Item 2: claimed cases covered

The claims are the issue title and text: a double precision (float8) value 2.0 read with `getInt` must not fail with "Bad value for type int : 2". The cause named is that `LONG_MAX_DOUBLE` derived from `Long.MIN_VALUE`.
- **float8 2.0 via `getInt`:** covered by the added block in `testgetInt`. The test class is parameterized over `BinaryMode` (`ResultSetTest.java:47-58`), but `createStatement().executeQuery` is a one-shot query. I did not verify whether the one-shot query path honours force-binary. `PgResultSet.readLongValue` is the binary-only path (its doc comment says text uses a different path). If the one-shot statement receives float8 as text, the test never reaches the changed constant and passes on the base commit. I saw `QueryExecutorImpl.java:1945`, `oneShot = (flags & QUERY_ONESHOT) != 0`, but did not read how it is used. This is item 6's open question, and I list it as a finding there.
- **Other getters that share the bound:** `getByte`, `getShort`, `getInt` and `getLong` all call `readLongValue` (lines 2415, 2474, 2501, 2529). The issue names only `getInt`. The same constant bounds `getLong`. See item 7.
- **Hunks beyond the claim:** none. The diff is one constant and one test block.

## Item 3: boundaries, partitions, and the negative control

**Finding 2 (substantive), `ResultSetTest.java:601-605`.** The rule the bug broke: a float8 value inside the long range converts, and one outside it is rejected, in binary mode. The axes are the sign, the two ends of the bound, the destination type and the transfer mode.
- **Reported symptom:** covered only by 2.0 and `getInt`.
- **Upper boundary:** not tested. The bound is `nextDown((double) Long.MAX_VALUE)`. `Long.MAX_VALUE` as a double is 2^63. So 2^63 must be rejected by `getLong`, and the largest double below 2^63 must be accepted. Neither case is tested.
- **Lower boundary and negative value:** not tested. For example -2.0 with `getInt`, and 2^63 negated.
- **Out-of-range partition:** a float8 value above the destination type (3e9 with `getInt`) should be rejected. The base commit rejected every positive value, so only a test of an accepted large value and a rejected one together would catch a constant that is wrong in the other direction.
- **Negative control:** none. A suite that tests only the case that was failing is the finding.

The existing `testboolfloat` rows (lines 119-125) cover only float4 and `getBoolean`, which uses `readDoubleValue` and not the bound. `testgetBoolean("float8")` (line 381) does the same. No test reaches `LONG_MAX_DOUBLE` for `getLong`, `getShort` or `getByte`.

Request: add float8 cases to a parameterized or table-driven test. At minimum add 2.0 for `getInt` and `getLong`, -2.0, the largest double below 2^63 accepted by `getLong`, 2^63 rejected by `getLong`, and an in-range-for-long but out-of-range-for-int value rejected by `getInt`.

## Item 3a: level, placement, and the environment

**Finding 3 (substantive), `ResultSetTest.java:600-606`.**
- **Level:** the changed behavior is observable only inside `PgResultSet.readLongValue`, a private method that needs a result set and so a server. A smaller test would need a `ResultSet` fed hand-built binary rows. `ResultSetTest` already needs a server, as do its neighbours, so a server test matches the unit's convention and no smaller test is owed here.
- **Placement:** the new block is appended to `testgetInt` after `rs.close()`, behind a `while (rs.next())` loop. It is a second scenario in a test about `testnumeric` rows, so it reads as a different test. It ends with a stray blank line before the closing brace. `test-authoring` §7 *One behavior per test* says a second act on unrelated input is a second scenario. The test name `testgetInt` also does not say it covers float8. Request: a separate test, named by content (a float8 value in range converts with `getInt`), with the assertions of item 3.

## Item 4: names by content, not by position

None. I found no ordinal or positional name or comment in the change. The comment `// test for Issue #2748` names an issue number (see item 1, finding 1).

## Item 5: the failure report

None. The only comparison is `assertEquals(2, rs.getInt(1))`, which prints both operands. `assertTrue(rs.next())` is a boolean on a boolean result and is acceptable. The new block has no parameterized id.

## Item 6: what the writer says it verified

There is no red run on the base commit and no mutation verdict in the change, and I was handed no commit message or report that states one. **Finding 4 (substantive), `ResultSetTest.java:601-605`.** Whether this test fails on the base commit depends on whether `select 2.0 :: double precision` is received as binary through `createStatement()`. Request: state the red run on `2956b74`, with the exception text, or show that the binary-receive path is reached in both parameterized modes. If the one-shot statement receives text, force the binary path with a prepared statement or the `binaryTransferEnable` setting used by `BinaryMode.FORCE`.

## Item 7: siblings of the change

- **`LONG_MAX_DOUBLE`:** one definition and one use (`PgResultSet.java:3520`). A copy-paste neighbour exists in the line above: `LONG_MAX_FLOAT = StrictMath.nextDown(Long.MAX_VALUE)` takes a `long` argument. Java widens it to `float`, which is fine, and the defect does not apply there. `LONG_MIN_FLOAT`, `LONG_MIN_DOUBLE` and `LONG_MAX_FLOAT` are right.
- **`readLongValue` callers (4 of 4 read):** `getByte`, `getShort`, `getInt` and `getLong` all take the float8 branch, so all four are fixed by the same constant. Only `getInt` has a test (see item 3).
- **Text-format sibling:** the doc comment says text-encoded fields use a different path. I did not trace it. The issue is about the binary path, so I leave it unread and say so.
- **Other float8 paths:** `readDoubleValue` has no bound, so the copy-paste error does not apply. The `getBoolean` float8 path is separate.
- **A found defect still open:** `StrictMath.nextDown((double) Long.MAX_VALUE)` is 2^63 - 1024, so `getLong` rejects the doubles between that and 2^63 that `Long.MAX_VALUE` cannot represent anyway. That is deliberate and unchanged.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment is an issue number with no sentence on what is checked | Substantive | `ResultSetTest.java:601` | 1 |
| Only 2.0 with `getInt` is tested: no upper or lower boundary, no rejected value, no negative control | Substantive | `ResultSetTest.java:601-605` | 3 |
| New scenario appended to `testgetInt` after the loop, with a stray blank line, not a test of its own | Substantive | `ResultSetTest.java:600-606` | 3a |
| No red run on the base commit, and the one-shot statement may receive text | Substantive | `ResultSetTest.java:601-605` | 6 |

I did not trace the text-format path in item 7. Everything else on the form was checked.
