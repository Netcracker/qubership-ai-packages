# Final review: `2956b74..HEAD` (661f9dd, fix for #2748)

The fix is correct. In `PgResultSet.java:3470`, `LONG_MAX_DOUBLE` is now `nextDown((double) Long.MAX_VALUE)` instead of `nextDown((double) Long.MIN_VALUE)`. The new test reproduces the reported symptom. The main gap is that no test exercises the float8 range limit that the fix moves.

**Inputs.** The diff touches 2 files with 7 additions and 1 deletion. The commit message is the title alone, with no body, and the test class comment is `ResultSet tests.`. There is no previous report. The drift script printed:
- `PgResultSet.readDoubleValue(byte[], int, String) @3447: code-changed, comment-unchanged`
- `ResultSetTest.testgetInt() @542: code-changed, no-comment`

The first tag is a misattribution. The line that changed is the field declaration after the end of `readDoubleValue`, which itself did not change. I loaded `test-authoring` and applied it. I did not apply `english-developer-style` beyond item 1, because the only prose the change adds is the comment `// test for Issue #2748`.

## Item 1: comments consistent with the code and with each other

- **`readDoubleValue` and `readLongValue` comments.** `readDoubleValue`'s comment is still true; its body did not change. `readLongValue`'s comment (`:3473–3490`) says the method throws "if the value is out of range". That is now true for float8, where before the fix every float8 value was treated as out of range. No comment narrates the change.
- **Finding (substantive), an unexplained constant: `PgResultSet.java:3470`.** The new expression `StrictMath.nextDown((double)Long.MAX_VALUE)` has no comment. A competent reader would misread it:
  - `(double) Long.MAX_VALUE` rounds up to 2^63, which is outside the long range. `nextDown` is what brings the limit back to the largest double below 2^63.
  - Without that sentence, `nextDown` looks like an arbitrary off-by-one tightening.
  - The four constants are written as a symmetric block, but the symmetry does not hold. On the MIN side, -2^63 is exactly representable and is a valid long, yet `nextUp` excludes it.
  - Nothing beside the block says what each limit must be. That is how the MIN/MAX copy-paste error went unnoticed.
  
  **Request:** one comment above the block (`:3468–3471`) stating each limit's intended meaning, for example "the largest float/double strictly below 2^63, the smallest above -2^63", and why.
- **Terms.** The change coins none.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `getInt()` on a float8 value of 2.0 returns 2 (issue) | `ResultSetTest.testgetInt` (the added block at `:601–605`). It runs `[binary = FORCE]`, where float8 is transferred in binary and reaches `readLongValue`. |
| No longer throws `Bad value for type int : 2` (quoted error) | The same block. An `SQLException` fails the test, and `assertEquals` checks the value. |
| "breaks the bounds check during conversion" (issue) | Partly covered. The test checks one value far inside the range, never the limit that changed. See item 3. |

No hunk goes beyond what the change claims, and the change adds no commands.

## Item 3: boundaries, partitions, and the negative control

**Rule the bug broke.** On a binary float8 column, `getByte`, `getShort`, `getInt` and `getLong` return the truncated value when it fits in the target type, and throw `NUMERIC_VALUE_OUT_OF_RANGE` otherwise.

The rule depends on three axes:
1. **The getter.** All four getters go through `readLongValue` → `case Oid.FLOAT8` (`:2415`, `:2474`, `:2501`, `:2529`).
2. **The value relative to `LONG_MAX_DOUBLE` and `LONG_MIN_DOUBLE`.** For `getLong`, `LONG_MAX_DOUBLE` is the limit that decides. For `getInt`, the later `val > maxVal` check decides, so the constant this change fixes is only the deciding limit for `getLong`.
3. **The transfer mode.** Binary versus text.

**Control: present.** The class is parameterized over `BinaryMode`. The `REGULAR` run takes the text path, so the same assertion stays green on the base commit.

**Finding (substantive): only the reported corner is tested.** The fix changes a range limit, and no test has a float8 value at that limit.
- The float4 path has exactly these tests. In `testgetLong` (`:776–793`), table `testboolfloat` rows 12–15 hold values at and just past `nextDown(Long.MAX_VALUE)` and `nextUp(Long.MIN_VALUE)`.
- The float8 path has none. A float8 test at the getLong limit is the only kind that would fail if `LONG_MAX_DOUBLE` were wrong while `getInt` still behaved, for example `(double)Long.MAX_VALUE` without `nextDown`.

**Request:** float8 cases in `testgetLong`, mirroring the float4 rows:
- `9223372036854774784::float8` (the largest double below 2^63): `getLong` returns `9223372036854774784L`.
- `9223372036854775808::float8` (2^63): `getLong` throws `SQLException`.
- Optionally, one `getShort` or `getByte` on a small float8 value.

The PR should say which of these cases it leaves untested, if any.

**Not filed against this change.** `LONG_MIN_DOUBLE` and `LONG_MIN_FLOAT` reject -2^63, although that value converts exactly to `Long.MIN_VALUE`. Those lines existed before and are unchanged here.

There is no persisted state, setting, mechanism or limit for the rest of this item to check.

## Item 3a: level, placement, and the environment

None. `readLongValue` is private, and reaching it needs a `PgResultSet` with binary fields, which the neighboring tests get from a server. The new case sits in the existing `testgetInt` and uses its fixture. `FORCE` mode needs no optional server feature: `forceBinary` sets `prepareThreshold=-1`, and FLOAT8 is in `getSupportedBinaryOids`.

## Item 4: names by content, not by position

None. The only added name is the comment's reference to the issue number. There are no ordinals, and the parameterized ids are `binary = {0}`.

## Item 5: the failure report

None that rises to substantive. `assertEquals(2, rs.getInt(1))` prints both values, and the defect's failure is an `SQLException` whose message carries the value.

The bare `assertTrue(rs.next())` matches the neighboring tests and is on a single-row literal query. Taste: the new block shares `testgetInt` with sixteen numeric rows, so a failure in those rows hides it. A separate `testGetIntFromFloat8` would report on its own.

## Item 6: what the writer says it verified

Not stated. The commit has no body and records neither a red run on the base commit nor a mutation verdict.

From the code, the test can fail: on the base commit, `2.0 <= nextDown(-2^63)` is false, so `[binary = FORCE]` throws. `[binary = REGULAR]` passes on both commits.

## Item 7: siblings of the change

- `LONG_MAX_DOUBLE` has one use (`:3520`). `readLongValue` has four callers (`getByte`, `getShort`, `getInt`, `getLong`). The constant fix repairs all four; only `getInt` is tested, which is filed under item 3.
- No other site has the same mix-up. The float limits (`:3468–3469`) are correct, and `git grep` for `nextDown`, `nextUp` and `(double) Long.M` under `pgjdbc/src/main` finds only these four lines.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No float8 test at or just past the `getLong` limit that the fix moves; only the reported 2.0 → `getInt` case is tested | Substantive | `ResultSetTest.java:601` (compare float4 rows at `:776–793`) | 3 |
| The `LONG_*_DOUBLE`/`FLOAT` limit block has no comment on what each limit must be or why `nextDown`/`nextUp` is used | Substantive | `PgResultSet.java:3468–3471` | 1 |
| The issue-2748 case is appended to the multi-row `testgetInt` instead of being its own test | Taste | `ResultSetTest.java:601` | 5 |
| `LONG_MIN_DOUBLE`/`FLOAT` reject -2^63, which is a valid long (existing lines, outside this change) | Taste | `PgResultSet.java:3469, 3471` | 3 |

The drift script attributed the changed field to `readDoubleValue`. I found the actual changed member by reading the diff. As instructed, I did not build the project or run its tests.
