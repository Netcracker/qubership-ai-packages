# Final review of `2956b74..HEAD`: the issue #2748 fix

I took the claims from the task statement (the PR title and issue #2748) and from the commit message, which is only the PR title. I loaded `test-authoring` and `english-developer-style`. I did not load `javadoc-authoring`, because the change adds and edits no doc comment. I ran the drift script. It filed the constant hunk under `PgResultSet.readDoubleValue(byte[], int, String) @3447` as `code-changed, comment-unchanged`. The hunk is actually the uncommented constants block at `PgResultSet.java:3468-3471`, between `readDoubleValue` and `readLongValue`. It also tagged `ResultSetTest.testgetInt() @542` as `code-changed, no-comment`.

The defect, worked out from the base code: on the base commit, `LONG_MAX_DOUBLE` was `nextDown(-2^63)`, which is −2^63−2048, and `LONG_MIN_DOUBLE` was −2^63+1024. The check `d <= LONG_MAX_DOUBLE && d >= LONG_MIN_DOUBLE` at `PgResultSet.java:3520` could therefore never be true. Every binary `float8` value read through `readLongValue` threw, whatever its sign. That covers all four callers: `getByte`, `getShort`, `getInt` and `getLong`.

## Item 1: comments consistent with the code and with each other

- **`readDoubleValue`, tagged `code-changed, comment-unchanged`:** the tag is a misattribution. Its body and comment are unchanged, and the comment is still true.
- **Comment at `PgResultSet.java:3519`** ("for double values within the values of a long, just directly cast to long"): true again with the fixed constant.
- **Finding (substantive), uncommented constant at `PgResultSet.java:3470`:** `StrictMath.nextDown((double)Long.MAX_VALUE)` is an expression a competent reader finds arbitrary. The bug itself was a wrong operand in exactly this uncommented block. The reader is left asking why `nextDown` is there and what the bound is. The request is a comment that answers this: `(double) Long.MAX_VALUE` rounds up to 2^63, which is outside `long`, so `nextDown` gives the largest `double` (2^63−1024) that casts to `long` without saturating.
- **Terms:** the change coins none.
- **Test comment `// test for Issue #2748`** (`ResultSetTest.java:601`): it has no dense-sentence or coined-term problem. Its placement is covered under Item 5.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `getInt()` on a `float8` column holding 2.0 returns 2 instead of throwing "Bad value for type int : 2" | `ResultSetTest.testgetInt[binary = FORCE]`, lines 601–605. `FORCE` sets `prepareThreshold=-1`, and `FLOAT8` is in the default binary receive set (`PgConnection.java:387`), so this run reaches `readLongValue`. |
| `LONG_MAX_DOUBLE` is derived from `Long.MAX_VALUE` | No test fails if the constant is wrong in the other direction. See Item 3. |

- The change adds no commands.
- The diff has no hunk that its claims don't cover.
- On the base code the message would read `: 2.0`, not `: 2` as the issue quotes. This doesn't affect the fix.

## Item 3: boundaries, partitions, and the negative control

**Negative control:** present. The `binary = REGULAR` run of the same lines uses the text path (`toInt`) and stays green on the base commit.

**Finding (substantive): the suite tests only the failing corner, a small positive value read through `getInt`.**

- **The rule the bug broke** (`test-authoring` §4): a binary `float8` value `d` converts to `long` when it lies within `long`'s range. Otherwise it throws `NUMERIC_VALUE_OUT_OF_RANGE`. The target type's bounds then apply.
- **Its axes:**
  - the value's sign;
  - the upper bound of the range, from inside and from just outside;
  - the getter: `getByte`, `getShort`, `getInt`, `getLong`.
- **Why the upper bound needs `getLong`:** only there is the upper bound observable. For narrower targets, a saturated cast is rejected anyway by the target-bounds check at `:3545`.
- **What the added test misses:** it would stay green under the mutants `LONG_MAX_DOUBLE = Double.MAX_VALUE` and `nextUp((double)Long.MAX_VALUE)`. Under either one, `getLong` would silently return `Long.MAX_VALUE` for 1e19.
- **Untested cases, each with an input, in `FORCE` mode:**
  1. `select 9223372036854774784::float8` read with `getLong` returns `9223372036854774784L`. This is the largest value in range.
  2. `select 9223372036854775808::float8` (that is, 2^63) read with `getLong` throws `SQLException` with SQLState `22003`. This is just outside the range.
  3. `select -2.0::float8` read with `getInt` returns −2. This is the negative partition, and it was red on the base too.
  4. One narrower getter on a `float8` value, such as `getShort` on 2.0, so that a second caller is covered.

**Pre-existing state:** not applicable. The change reads no persisted state.

## Item 3a: level, placement, and the environment

`none`. `readLongValue` is private and only runs on binary-encoded result bytes. The repository observes it through a connected `ResultSet`, and `ResultSetTest`'s neighbouring tests run at that same level against the CI database. The new case sits in the existing class and reuses its fixture. It needs no optional prerequisite.

## Item 4: names by content, not by position

`none`. The added lines contain no ordinals or positional references.

## Item 5: the failure report

- **Finding (taste): the case has no name of its own.** It is appended to `testgetInt`, after the `testnumeric` rows and the expected-exception loop. A red build reports `testgetInt[binary = FORCE]`, which doesn't say a `float8` read failed (`test-authoring` §7, *the test name*). The issue number sits only in a comment that the report doesn't print. My preference is a separate method named for the scenario, for example `getIntReadsFloat8Value`, which could also hold the Item 3 cases.
- **`assertTrue(rs.next())` at `:603`** has no message, but it follows the file's convention. An empty one-row `select` is implausible. Not filed.
- **`assertEquals(2, rs.getInt(1))`** prints both operands. Fine.

## Item 6: what the writer says it verified

Neither the commit message nor any PR text states a red run on the base commit or a mutation verdict. Reading the code, the added lines would fail on the base in `FORCE` mode with "Bad value for type int : 2.0". That is a derivation, not the writer's evidence, so the evidence is missing (`test-authoring` §5, *A regression test never seen red*). Labelled substantive.

## Item 7: siblings of the change

**The helper:** `readLongValue` has 4 callers (`:2415`, `:2474`, `:2501`, `:2529`). All of them pass binary bytes, and the one-constant fix corrects all four. The float constants `LONG_MAX_FLOAT` and `LONG_MIN_FLOAT` (`:3468-3469`) are correct for the upper bound. No other copy of these bounds exists in `pgjdbc/src/main` (`git grep nextDown\|nextUp`).

**Finding (substantive): the sibling constant `LONG_MIN_DOUBLE` still breaks the same rule at its boundary.**

- `LONG_MIN_DOUBLE = nextUp((double)Long.MIN_VALUE)` is −2^63+1024. But −2^63 is exactly representable as a `double` and equals `Long.MIN_VALUE`.
- So `getLong` on `select (-9223372036854775808)::float8` throws, even though the value is within `long`'s range, as the comment at `:3519` promises.
- `LONG_MIN_FLOAT` at `:3469` has the same edge.
- **Request:** fix it in this change (`d >= (double) Long.MIN_VALUE`, with a test), or name it as an open defect in the PR description.

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `LONG_MAX_DOUBLE` bound has no comment saying why `nextDown` is applied to `(double) Long.MAX_VALUE`. The bug lived in this uncommented block. | Substantive | `PgResultSet.java:3470` | 1 |
| Only positive 2.0 via `getInt` is tested. The upper bound in and out via `getLong`, a negative value, and another getter are untested, so a too-high `LONG_MAX_DOUBLE` would survive. | Substantive | `ResultSetTest.java:601-605` | 3 |
| No red run on the base commit or mutation verdict is stated. | Substantive | commit `661f9dd` | 6 |
| `LONG_MIN_DOUBLE` and `LONG_MIN_FLOAT` reject the exactly representable `Long.MIN_VALUE`. | Substantive | `PgResultSet.java:3469-3471` | 7 |
| The `float8` case is appended to `testgetInt` and has no name of its own. | Taste | `ResultSetTest.java:601` | 5 |

The drift script attributed the constants hunk to `readDoubleValue`. I re-read the constants block by hand.
