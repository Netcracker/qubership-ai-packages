I'm finishing the review. The fix and its test have been read, the drift script has run, and I'm writing up the form now.

# Final review: `2956b74..HEAD` (PgResultSet LONG_MAX_DOUBLE, issue #2748)

I loaded `test-authoring` and read §§1–7 of it. I did not load `english-developer-style`, because the change adds only a one-line `//` comment and no doc comment.

The task statement was handed over. The diff is one line in `PgResultSet.java:3470` and one test hunk in `ResultSetTest.java:601-606`.

The drift script output was:
- `PgResultSet.readDoubleValue(byte[], int, String) @3447: code-changed, comment-unchanged`
- `ResultSetTest.testgetInt() @542: code-changed, no-comment`

## Item 1: comments consistent with the code and with each other
**Finding (taste).** `ResultSetTest.java:601`: `// test for Issue #2748` names an issue number instead of the rule. Two other points:
- The `readDoubleValue` flag is a parse artifact. Its doc comment ("no overflow checking", the parameters, `@throws`) is still true, and the body did not change. The constant sits below that method.
- No added comment narrates the change.

The constants have no comment. `LONG_MAX_FLOAT` and `LONG_MAX_DOUBLE` use `nextDown`, which is an arbitrary-looking expression, but it is not new in this change, so I make no request. The `readLongValue` comment on the double branch ("within the values of a long") is still true.

Coined terms: none.

## Item 2: claimed cases covered
The task statement claims one case: `getInt()` on a `float8` column holding 2.0 must return 2 instead of throwing `Bad value for type int : 2`. The test that covers it is `ResultSetTest.testgetInt`, in the new block at lines 601-605. `ResultSetTest` is parameterized by `BinaryMode`, so the case runs in both REGULAR and FORCE binary modes. The binary `FLOAT8` branch of `readLongValue` is only reached in FORCE mode, which is where the old code failed.

The test is a block appended to the end of a pre-existing test method, not a test of its own. The covering test's name does not mention `float8`.

No command line is claimed, and there is no hunk beyond the claimed fix. Nothing to report there.

## Item 3: boundaries, partitions, and the negative control
**Finding (substantive).** `ResultSetTest.java:601-606`: the test holds only the reported input.

- **Rule the bug broke:** a binary `float8` (and `float4`) value inside the range of `long` is converted by direct cast and accepted. A value outside the range is rejected with `NUMERIC_VALUE_OUT_OF_RANGE`.
- **Axes:**
  - the value, against both bounds of `LONG_MAX_DOUBLE` / `LONG_MIN_DOUBLE`;
  - the target getter (`getByte`, `getShort`, `getInt`, `getLong`), which share `readLongValue` (lines 2415, 2474, 2501, 2529);
  - the source type, `float4` and `float8`.
- **Untested partitions, with an input for each:**
  - A large in-range double read with `getLong`, such as `9.0E18`. This is the partition that was wrong, since every `d <= LONG_MAX_DOUBLE` check failed for any positive value.
  - A double above the upper bound, such as `1e19`, which must throw. This is the negative control that the corrected constant still rejects. It would fail if someone "fixed" the bug by removing the check.
  - A negative in-range double, such as `-2.0`. This is the control that stays green on the base commit.
  - A double just outside the upper boundary, `2^63` (`9.223372036854775808E18`), which must throw.
  - `float4`, such as `2.0::real`. `LONG_MAX_FLOAT` has the same shape but was not touched, and nothing tests it.
  - A range violation by the target type: `300.0::double precision` through `getByte` must throw, and `getInt` on a double above `Integer.MAX_VALUE` must throw.
- **Existing tests** cover only `numeric` columns (`testnumeric`), so none of these double partitions is already held.

Not requested: `-2^63` is rejected because `LONG_MIN_DOUBLE = nextUp(Long.MIN_VALUE)`, although it is a valid long. This predates the change and is outside it.

## Item 3a: level, placement, and the environment
**Finding (taste).** The behavior lives in a private method reached only through a `ResultSet` over binary bytes, and the existing neighbors (`testgetInt`, `testgetLong`) are server tests. A server-backed test beside them is the right level and sits in the same fixture, with no new class. A smaller unit test would need a widened visibility, which `test-authoring` §6 forbids. The test does not skip, and it needs no optional prerequisite. Nothing to request.

I did not check that a CI job runs FORCE mode.

## Item 4: names by content, not by position
**Finding (taste).** The comment `// test for Issue #2748` refers to the case by issue number, not by content. `test-authoring` §7 lists an issue number as something a test name does not carry. Name the case by the rule instead, for example "a float8 value within the range of long is converted by getInt".

## Item 5: the failure report
**Finding (substantive).**
- `ResultSetTest.java:603`: `assertTrue(rs.next())` is fine, since it is a boolean on a boolean result. The `assertEquals(2, rs.getInt(1))` assertion prints both operands.
- A thrown `PSQLException` from the old bug is the failure signal, and its message `Bad value for type int : 2` identifies it. I have no request on the assertion.
- `rs` is closed only on success, and the added `rs.close()` is followed by a stray blank line before `}` (line 606). That is cosmetic churn and I do not report it as a finding.

None for the assertions.

## Item 6: what the writer says it verified
I was not given a red run on the base commit and no mutation verdict, and nothing in the diff states either. The test would fail on the base for `float8` 2.0 in FORCE mode, because `d <= LONG_MAX_DOUBLE` is false when the constant is about -9.2E18. I did not run it, as instructed. The writer owes the red run.

## Item 7: siblings of the change
- **Callers of the constants:** `LONG_MAX_DOUBLE` and `LONG_MIN_DOUBLE` are read at `PgResultSet.java:3520` only. `LONG_MAX_FLOAT` and `LONG_MIN_FLOAT` are read at line 3510 only.
- **`LONG_MAX_FLOAT` and `LONG_MIN_FLOAT`:** the same defect does not apply. They are derived from `Long.MAX_VALUE` and `Long.MIN_VALUE` as they should be.
- **Callers of `readLongValue`:** 4 sites (`getByte`, `getShort`, `getInt`, `getLong`), and all go through the same corrected branch. All four were broken for positive `float8` values in binary mode, and only `getInt` has a test. `getLong` is the most exposed, since its upper bound is the constant itself.
- **`readDoubleValue`:** unrelated to the constants. Not affected.
- **Same symptom through another path:** the text-encoded path is a different code path (`toLong` and similar) and does not use the constants. I did not read it.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Test holds only the reported input: no upper-bound rejection control, no boundary, no `float4`, no `getLong`/`getByte`/`getShort`, no negative value | Substantive | `ResultSetTest.java:601-606` | 3 |
| Regression test is named by issue number, not by the rule | Taste | `ResultSetTest.java:601` | 1, 4 |
| No red run on the base commit or mutation verdict stated | Substantive | change as a whole | 6 |

All checks the form asks for were done. The drift script parsed both files. I read only the diff and the surrounding `readLongValue` code, not the text-path getters.
