# Final review: `2956b74..HEAD` (PgResultSet `LONG_MAX_DOUBLE` fix, issue #2748)

I did not run the build or the tests. The task statement came from the prompt. There is no earlier report for this change. I did not load `english-developer-style` or the Java doc-comment skill (`javadoc-authoring`). This was not done because the diff adds one code comment, which is not a doc comment, and no new prose. I read the first 539 of 979 lines of `test-authoring/SKILL.md`, and §7 is only partly covered by that, so its later principles were not applied.

## Item 1: comments consistent with the code and with each other

**Answer: one taste finding on the added test comment.**

- The drift script tags `PgResultSet.readDoubleValue(byte[], int, String)` (line 3447) as `code-changed, comment-unchanged`.
  - That tag is a mis-attribution by the parse. The changed line (3470) is the constant `LONG_MAX_DOUBLE`, which sits after that method.
  - `readDoubleValue` has no code change. Its doc comment ("does no overflow checking") is still true.
- The comment at `readLongValue`'s FLOAT8 branch (`PgResultSet.java:~3519`, "for double values within the values of a long, just directly cast") is true of the corrected bound.
  - The constants `LONG_MAX_DOUBLE` and `LONG_MIN_DOUBLE` have no comment. Not owed: the corrected line now reads like its three siblings.
- `readLongValue`'s doc comment is unaffected by the change, and no sibling comment says anything different about the bound.
- The drift script also tags `ResultSetTest.testgetInt()` as `code-changed, no-comment`. Not a finding here.
- The added comment `// test for Issue #2748` (`ResultSetTest.java:601`) carries only an issue number.
  - An issue number belongs in the commit message, and `test-authoring` §7 keeps it out of the name.
  - Request: drop the comment, or replace it with a name that says what is established (Item 3a).
- There is no change narration, no term coined in the change, no over-compressed sentence, and no new inline comment that restates a callee.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `getInt()` on `float8` 2.0 returns 2 (the issue). The statement does not name the transfer format. | `ResultSetTest.testgetInt` (`ResultSetTest.java:601-604`). The class is parameterized over `BinaryMode` {REGULAR, FORCE}. |
| The cause named in the statement: `LONG_MAX_DOUBLE` derived from `Long.MIN_VALUE` | The same assertion. On the base commit `d <= LONG_MAX_DOUBLE` is `d <= nextDown(-2^63)`, which is false for 2.0, so it throws. |

- The binary path is the only one that reaches the changed constant.
  - Binary transfer is forced through `forceBinary()`, which sets `PREPARE_THRESHOLD=-1` and the binary-transfer property. `PgStatement.java:160` reads `c.getForceBinary()`.
  - I did not verify by running that `float8` actually comes back binary for a plain `createStatement().executeQuery`. The `REGULAR` row should stay green on the base commit.
- A test that reaches the changed constant exists, so item 2 has no finding.
- The commit message claims nothing beyond the constant fix. There is no unclaimed hunk.
- The title says `LONG_MIN`. The hunk is the `LONG_MAX_DOUBLE` line. That is consistent.

## Item 3: boundaries, partitions, and the negative control

**Answer: finding, substantive.**

- **Rule the bug broke:** a binary `float8` value is accepted when it lies within the target integer type's range after the cast to `long`, and rejected otherwise. The axes are the value, the target getter, and the source type.
- **Value:** the only value tested is 2.0.
  - Not tested: `float8` just inside `[nextUp(-2^63), nextDown(2^63)]`, and just outside it.
  - Not tested: a negative value such as -2.0. A fix that raised the lower bound wrongly would not be caught.
  - On the base commit every `float8` value was rejected. The suite has no `float8` case that must still throw.
- **Negative control:** the existing `while (rs.next())` loop that expects exceptions reads the `numeric` column `testnumeric.a`. It never reaches `FLOAT8`.
  - A fix that deleted the upper-bound check altogether would still pass.
  - Request: add a `float8` value above the `int` range and above `Long.MAX_VALUE` that must throw (for example `getInt` on `1e10`, `getLong` on `1e19`), and one `float8` value of -2.0.
- **Sibling getters:** `getByte`, `getShort`, `getLong` all share the constant. `getLong` on a `float8` near the bound is the only one where the constant, not the narrower `minVal`/`maxVal`, decides the outcome. It is untested.
- **Float sibling:** `LONG_MAX_FLOAT` and `LONG_MIN_FLOAT` have the same shape. They have no test either, but there is no defect shown there.
- The change reads no earlier state, moves no limit and replaces no mechanism. Those parts of the item do not apply.

## Item 3a: level, placement, and the environment

**Answer: finding, substantive.**

- The change adds the assertion to `testgetInt`, in the same class and fixture as the other `getInt` tests. Placement is fine.
- The assertion comes after the `while`/`fail` loop and reuses `rs`.
  - It is a second scenario in one test ("one behavior per test", `test-authoring` §7). If the earlier loop fails, this case never runs. A failure report would name `testgetInt`, not `float8`.
  - Request: a separate test (for example `getIntReadsADoublePrecisionWholeNumber`) that also holds the Item 3 cases.
- The test needs a server, and `REGULAR` plus `FORCE` modes are both covered.
  - The conversion is a private method of `PgResultSet` over `byte[]`. An in-process test would have to build a `PgResultSet` over a `Field[]`/`Tuple` fixture. I did not check whether the repository has one. If it has, that would be the smaller-level test. Otherwise the server test is the right level.

## Item 4: names by content, not by position

**Answer: none.** The diff adds a comment naming an issue number, not an ordinal or a position. The existing test has no ordinal names.

## Item 5: the failure report

**Answer: none.** The added assertion is `assertEquals(2, rs.getInt(1))` (expected before actual, operands printed). `assertTrue(rs.next())` is a boolean on a boolean-returning method, which is right. The parameterized id is the `binary = {0}` name, not an index.

## Item 6: what the writer says it verified

No red run on the base commit and no mutation verdict is stated in the commit message or the task. The mechanism says the test fails there, but this is a claim, not evidence. I did not run the suite.

## Item 7: siblings of the change

**Answer: no unfixed sibling.**

- Helper `readLongValue(`: 5 sites, all read (`PgResultSet.java:2415` getByte, `2474` getShort, `2501` getInt, `2529` getLong, plus the definition). All four callers pass through the changed bound for `FLOAT8`, so the fix covers them. None has its own copy of the bound.
- Other readers of the constants: `LONG_MAX_DOUBLE` and `LONG_MIN_DOUBLE` are used only at line 3520. `LONG_MAX_FLOAT` and `LONG_MIN_FLOAT` are right (`nextDown(Long.MAX_VALUE)`, `nextUp(Long.MIN_VALUE)`).
- Other places that build the same literal: none found by `git grep` on the constant names.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Test comment carries only an issue number | Taste | `ResultSetTest.java:601` | 1 |
| Only `float8` 2.0 tested: no boundary, no negative value, no `float8` value that must still throw, `getLong` untested | Substantive | `ResultSetTest.java:601-604` | 3 |
| Second scenario appended after the exception loop in `testgetInt`; a failure of the loop hides it | Substantive | `ResultSetTest.java:598-604` | 3a |
| No red-run or mutation evidence stated | Substantive (to be stated by the writer) | whole change | 6 |

The drift script's `readDoubleValue` tag is a parse artifact, not a finding. I did not check whether an in-process fixture for `PgResultSet` exists (Item 3a).
