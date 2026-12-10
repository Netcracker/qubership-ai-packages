# Final review of `2956b74..HEAD`: one-line fix of `LONG_MAX_DOUBLE` in `PgResultSet`, plus one test

The fix is correct, but only one input is tested. In binary mode, every `float8` value failed the bounds check, so the `2.0` case would catch this exact defect. It would not catch an upper bound that is wrong by one step, and it only goes through `getInt`. I did not build or run anything, as instructed.

Inputs used: the diff, the task statement you quoted, and the commit message (a title with no body). The tests have no class comment and there is no previous report. The drift script printed:

```
PgResultSet.readDoubleValue(byte[], int, String) @3447: code-changed, comment-unchanged
ResultSetTest.testgetInt() @542: code-changed, no-comment
```

## Item 1: comments consistent with the code and with each other

- **`readDoubleValue`, tagged `code-changed, comment-unchanged`:** the script attributed the change to the wrong member. The changed line is the field at `PgResultSet.java:3470`, just after the method. The method's comment ("Converts any numeric binary field to double value. This method does no overflow checking.") is still true. Nothing to fix.
- **No doc comment was added or changed, and no comment narrates the change.**
- **Uncommented constant (substantive).** `PgResultSet.java:3468-3471`, with the changed expression at `:3470`: `LONG_MAX_DOUBLE = StrictMath.nextDown((double)Long.MAX_VALUE)`. The four bounds have no comment. A competent reader would find `nextDown` and `nextUp` arbitrary. The copy-paste defect survived review because nothing says what each bound is meant to be.
  - **Request:** add one comment above the block that answers: why is each bound one step inside `Long.MAX_VALUE` / `Long.MIN_VALUE`? The reason on the max side is that `(double) Long.MAX_VALUE` rounds to 2^63, which is not a `long`.
  - On the min side, -2^63 can be represented exactly and fits a `long`, so the comment also has to say whether stepping inside it with `nextUp` is intended (see Item 7).
- **Terms:** the change coins none.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `getInt()` on a `float8` value 2.0 returns 2 instead of throwing "Bad value for type int : 2" | `ResultSetTest.testgetInt` (`ResultSetTest.java:601-605`), in its `binary = FORCE` run with an extended query mode. That is the only run that uses the binary path, because `forceBinary` sets `prepareThreshold=-1` and `FLOAT8` is in `SUPPORTED_BINARY_OIDS`. |
| "`LONG_MAX_VALUE` derived from `Long.MIN_VALUE`" | The changed line `:3470`. |

- No command lines are added, and no hunk goes beyond what the fix needs.
- **Commit title (taste):** it says "LONG_MIN copy paste error", but the constant that was wrong and is now fixed is `LONG_MAX_DOUBLE`. "Fix LONG_MAX_DOUBLE derived from Long.MIN_VALUE" would let someone searching `git log` find it.

## Item 3: boundaries, partitions, and the negative control

**The rule the bug broke** (`test-authoring` §4): a binary `float8` value converts through `readLongValue` to `byte`, `short`, `int` or `long` when its integer part fits the target type. Otherwise the call fails with `NUMERIC_VALUE_OUT_OF_RANGE`.

**The axes:**
- the value, including the edges at `LONG_MAX_DOUBLE` and `LONG_MIN_DOUBLE`;
- the target accessor: `getByte`, `getShort`, `getInt` and `getLong` all reach `readLongValue`;
- the transfer format: binary vs. text.

**Covered:**
- one in-range positive value (2.0), through `getInt`;
- the transfer-format control: the `REGULAR` run and simple query mode use the text path. They pass on the base commit, so they act as the negative control.

**Not covered (substantive).** The only test is the failing corner, a value far from any bound. On the base commit every `float8` failed, because `d <= nextDown(-2^63)` and `d >= nextUp(-2^63)` cannot both hold. That is why `2.0` catches the bug. A bound wrong by one step, such as `(double)Long.MAX_VALUE` without `nextDown`, would still pass. Per the stopping rule in §4, the ordered axis has a boundary, so these cases are owed. No existing test covers them: the `float4` boundary rows in `testboolfloat` are only read as booleans.

**Request:** add a test in `ResultSetTest`, beside `testgetLong`, that runs under the existing `BinaryMode` parameter with:
- `select 9223372036854774784::float8`: `getLong` returns `9223372036854774784L`. This is the largest double below 2^63.
- `select 9223372036854775808::float8`: `getLong` throws `SQLException` with SQLState `NUMERIC_VALUE_OUT_OF_RANGE`.
- `select -2.0::float8`: `getInt` returns `-2`.
- `select 3e9::float8`: `getInt` throws with `NUMERIC_VALUE_OUT_OF_RANGE`. This covers the target range, which is checked after the long bounds.

No earlier state is read or replaced, so the inherited-state question does not apply.

## Item 3a: level, placement, and the environment

None. The defect is in a private constant that is only reachable through a `PgResultSet` built on a live connection. Every existing `PgResultSet` conversion test is a server test, and CI always provides the server, so no in-process test is owed. The new case sits in `testgetInt`, which shares the existing fixture. It needs no optional prerequisite.

## Item 4: names by content, not by position

None. The added comment and the assertion contain no positions or ordinals. The case ids are `binary = {0}`, which name the mode.

## Item 5: the failure report

None. `assertTrue(rs.next())` is a boolean assertion on a method that returns a boolean. `assertEquals(2, rs.getInt(1))` prints both operands. On the base commit, the thrown `PSQLException` ("Bad value for type int : 2.0") is the report.

**Taste:** the case has no name of its own, so a failure reads as `testgetInt[binary = FORCE]`. The comment `// test for Issue #2748` gives an issue number, which `test-authoring` §7 says carries nothing for the reader. A separate method named after the behavior would read better, for example `float8 in range converts to int`.

## Item 6: what the writer says it verified

The commit message has no body, and no red run on the base commit or mutation result is stated. From the code, the `FORCE` run in an extended query mode would throw on the base commit and the other runs would pass, but that is my reading, not the writer's evidence.

**Request (substantive):** state the red run of `testgetInt[binary = FORCE]` on `2956b74`.

## Item 7: siblings of the change

None for this defect:
- The sibling bounds `LONG_MAX_FLOAT`, `LONG_MIN_FLOAT` and `LONG_MIN_DOUBLE` take their max/min from the matching `Long` limit. `StrictMath.nextDown(Long.MAX_VALUE)` resolves to the `float` overload, which is correct.
- The `BigInteger` pairs (`BYTEMAX`/`BYTEMIN` through `LONGMAX`/`LONGMIN`) also match.
- A `git grep` across `pgjdbc/src/main` for a MAX constant built from a MIN value, or the reverse, found no other site.
- `readLongValue` has four callers, `getByte`, `getShort`, `getInt` and `getLong` (`PgResultSet.java:2415, 2474, 2501, 2529`). The one-constant fix repairs all four. Only `getInt` is tested, which is covered under Item 3.

A separate issue the change did not cause and does not touch: `LONG_MIN_DOUBLE = nextUp(-2^63)` makes `getLong` reject the `float8` value -2^63, even though it fits a `long` exactly. That is not this defect, so it is not filed here.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `LONG_*_FLOAT/DOUBLE` bounds have no comment saying why `nextDown`/`nextUp` are used | Substantive | `PgResultSet.java:3468-3471` | 1 |
| Only 2.0 via `getInt` is tested: no case at the `LONG_MAX_DOUBLE` edge, no negative value, no out-of-range value, no other accessor | Substantive | `ResultSetTest.java:601-605` | 3 |
| No red run on the base commit is stated for the regression test | Substantive | commit `661f9dd` | 6 |
| The commit title says "LONG_MIN" but the fixed constant is `LONG_MAX_DOUBLE` | Taste | commit `661f9dd` | 2 |
| The case has no name of its own and its comment is an issue number | Taste | `ResultSetTest.java:601` | 5 |

The drift script attributed the field change to the wrong member, so I checked the changed fields by reading the code. I could not confirm the red run because the instructions ruled out running tests.
