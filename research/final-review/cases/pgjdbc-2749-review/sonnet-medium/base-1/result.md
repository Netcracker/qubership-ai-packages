Status: I've read the diff, the skill, and the code around the changed constant. Now I'm writing the report.

# Final review: `2956b74..HEAD` ("Fix: regression in PgResultSet LONG_MIN copy paste error", Issue #2748)

**Inputs.** I read the full diff, the commit message, the issue text from the task, and the output of `comment-drift.py`. I also read `readLongValue`, its four callers, and `ResultSetTest`. I loaded `test-authoring` and read §§1–7 and §11 (lines 1–782 of 942) and the header of `english-developer-style`. `javadoc-authoring` is not among the three skills, so I did not load it. I did not run anything.

The change has two hunks. In `PgResultSet.java:3470`, `LONG_MAX_DOUBLE` now derives from `Long.MAX_VALUE`. In `ResultSetTest.java:601-605`, a block is appended to `testgetInt`.

## Item 1: comments consistent with the code and with each other

**Drift script.**
- It lists `PgResultSet.readDoubleValue(byte[], int, String) @3447` as `code-changed, comment-unchanged`. This is a false positive. The changed line (3470) lies after that method, and `readDoubleValue` does not use the constant. Its comment ("This method does no overflow checking") is still true.
- It lists `ResultSetTest.testgetInt() @542` as `code-changed, no-comment`.
- The comment that sits above the changed code is `readLongValue`'s javadoc. It says the method is "used by getByte, getShort, getInt and getLong" and throws "if the value is out of range". Both statements are true of the fixed code.

**Comments in the change.**
- The inline comment in `readLongValue`, "for double values within the values of a long, just directly cast to long", is unchanged, and the new constant makes it true again.
- The only added comment is `// test for Issue #2748` at `ResultSetTest.java:601`. It names a position-free fact (an issue number) and nothing else. `test-authoring` §7 puts the issue number in the commit message and says a comment above a test carries nothing the name and rows already show. This one is **taste**: a reader loses nothing if it stays, and nothing breaks if it goes. It sits inside `testgetInt`, so it is not the one past-tense defect sentence a regression test's comment may carry.
- Added expressions with no comment that a reader would misread: none. The change is a one-token fix.
- Terms the change coins: none.

Findings: none that are substantive.

## Item 2: claimed cases covered

Claims come from the task statement and the commit message, because the diff adds no test class comment.

| Claimed case | Test |
| --- | --- |
| `getInt()` on a `double precision` column holding 2.0 no longer throws "Bad value for type int : 2" | `ResultSetTest.testgetInt`, lines 601-605, in both parameterized binary modes |
| `LONG_MAX_DOUBLE` derives from `Long.MAX_VALUE` | none directly. The only observable route is a float8 value bounded by it, and no test sends a float8 near that bound |

- **Claim 1 is covered.** The query goes through the `Parameterized` runner (`binary = {0}`), so it runs once per `BinaryMode`. I did not run it, so I cannot say whether each mode actually reaches the binary `Oid.FLOAT8` branch of `readLongValue`. The test is only useful in the binary-transfer modes. A one-line check that the `FORCE` mode returns float8 in binary would settle this.
- **Claim 2 has no test of its own.** It is only covered through claim 1.
- **No command lines** are added, and **no hunk goes beyond the claim.** The stray blank line at `ResultSetTest.java:606` is trivial and not reported.

Findings: none that are substantive.

## Item 3: boundaries, partitions, and the negative control

This is where the suite falls short. The changed check is `d <= LONG_MAX_DOUBLE && d >= LONG_MIN_DOUBLE`, and the test exercises exactly one value (2.0), which sits in the middle of the range. The following are missing.

- **Upper boundary.**
  - There is no test at `LONG_MAX_DOUBLE`, `9.223372036854775807E18` (which is 2^63), or the large neighbors.
  - Replacing the constant with a wrong expression such as `Long.MAX_VALUE / 2` or `0` would still pass 2.0 only for the second, and would pass for the first. Only a boundary case catches that class of copy-paste error.
  - The value just outside the bound has no case either. A float8 of 1e19 should raise "Bad value for type …". Today `testgetInt` throws on out-of-range *numeric* rows, not on float8.
- **Negative control.**
  - There is no negative float8 case. `-2.0` goes through `LONG_MIN_DOUBLE`, which was already correct and stays green on the base commit.
  - Without it, nothing shows that the fix did not break the lower side.
- **Sibling getters of the same defect.** `getByte`, `getShort`, and `getLong` all pass through the same check (`PgResultSet.java:2415, 2474, 2501, 2529`). None of them is tested with a float8 column. On the base commit, `getLong` of 2.0 and `getShort` of 2.0 fail the same way as `getInt`. The issue is titled "double precision column → int" but the defect is in the shared helper.
- **Empty value or NULL.** No NULL float8 case. The NULL path returns before `readLongValue`, so this is not owed.
- **State left by an earlier version.** Not applicable.

**Substantive.**
- The suite tests only one interior value, with no upper-boundary case, no out-of-range case, and no negative control.
- It also does not cover the other three getters that share the helper.
- **Request:** add cases that go through `getInt` (2.0, -2.0, and an out-of-range float8 expecting an exception) and at least one through `getLong` or `getShort`.

## Item 3a: level, placement, and the environment

- **Level.** The test needs a server, so the in-process route is worth asking about. `readLongValue` is private and takes `byte[]`, so a no-server test would have to go through the `ResultSet`. A test built on a hand-built `byte[]` row would need the `PgResultSet` constructor, which is heavyweight. I do not request one. The server-backed test is the same level as the neighboring `testgetInt` and `testgetLong`.
- **Placement.** The new block sits inside the existing `testgetInt`, in the file named for the unit. It shares `con` and the class's `BinaryMode` parameterization, so no fixture is copied.
- **Reading the structure with `test-authoring` §7 principle 3.** The new block is an act after an assert: it comes after the `while` loop that ends with `rs.close()`, and it is a different scenario (a float8 column, not the `testnumeric` table). It is a second scenario in one test, so its failure is hidden behind any earlier failure in the method, and the test name `testgetInt` cannot name both. **Substantive.** The request is a separate test, for example one named for float8 values within the range of `long`, which could also hold the controls from item 3.
- **Optional prerequisites.** None needed.

## Item 4: names by content, not by position

- `testgetInt` is a method name tied to the getter, not an ordinal. The comment `// test for Issue #2748` refers by issue number, which is a position in the tracker, not a content name. It carries the same taste finding as item 1, and I do not list it twice.
- No ordinals, "below", or "above" in the added text.

Findings: none beyond the one filed under item 1.

## Item 5: the failure report

- `assertEquals(2, rs.getInt(1))` prints expected and actual, in JUnit order (expected first). Good.
- `assertTrue(rs.next())` is a boolean on a boolean-returning method. This is the file's own pattern and is acceptable.
- The new block has no assertion message. The operands print, and nothing else needs saying, so none is owed.
- Parameterized case ids come from `binary = {0}`, which is a name, not an index.

Findings: none.

## Item 6: what the writer says it verified

The commit message and the diff carry no statement of a red run on the base commit and no mutation verdict. The change does look able to fail on the base: with `LONG_MAX_DOUBLE` derived from `Long.MIN_VALUE`, `nextDown(-2^63)` is negative, so `2.0 <= LONG_MAX_DOUBLE` is false and the exception in the issue is thrown. But that is my reading, not evidence from the writer, and I did not run the suite. Neither is stated, so I report it as missing. The request is the failing output on the base commit for the new block, in both binary modes.

## Item 7: siblings of the change

- **Callers of the repaired constants.**
  - `LONG_MAX_DOUBLE` has one use (`PgResultSet.java:3520`).
  - `LONG_MAX_FLOAT` and `LONG_MIN_FLOAT` have one use each (`:3510`). I compared them with the double constants. `LONG_MAX_FLOAT = nextDown(Long.MAX_VALUE)` and `LONG_MIN_FLOAT = nextUp(Long.MIN_VALUE)` are derived from the matching bound, so the same copy-paste error does not apply. I did not evaluate whether the overload resolution picks the `float` form of `nextDown`/`nextUp`, since that is outside this change.
- **Callers of `readLongValue`.** There are 4 (byte, short, int, long). All reach the changed check when the column is float8 and the binary protocol is used. So the same defect applied to `getByte`, `getShort`, and `getLong`, and the fix covers all of them. They are not tested (see item 3). The description does not say so. **Substantive** only in the sense of item 3, which carries the request.
- **Text-mode counterpart.** `toLong(String)` at about `:3305` is a separate path using `LONGMAX`/`LONGMIN` as `BigInteger`, not these constants. I did not find the same error there.
- **Other places that list the members.** None: no member is added to a set.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Only one interior float8 value is tested. There is no upper-boundary case, no out-of-range float8 case, no negative control, and no coverage of `getShort`, `getByte`, and `getLong` through the same helper | Substantive | `ResultSetTest.java:601-605` | 3 |
| The new block is a second scenario (float8 column) appended after the `testnumeric` loop in `testgetInt`, so the name does not describe it and an earlier failure hides it | Substantive | `ResultSetTest.java:601-605` | 3a |
| No red run on the base commit and no mutation verdict is stated | Substantive | change as a whole | 6 |
| `// test for Issue #2748` names a tracker number and restates nothing a reader needs | Taste | `ResultSetTest.java:601` | 1 |

The check I could not do is whether each `BinaryMode` of the class sends float8 in binary for a plain `createStatement()` query. I did not run the suite or read `BaseTest4`, so I did not confirm that the new test hits the changed branch in every mode.
