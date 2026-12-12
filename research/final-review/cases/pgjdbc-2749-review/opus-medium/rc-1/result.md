# Final review: `2956b74..661f9dd` (Fix #2748, `LONG_MAX_DOUBLE` derived from `Long.MIN_VALUE`)

The fix itself is correct. `PgResultSet.java:3470` now reads `StrictMath.nextDown((double)Long.MAX_VALUE)`, and the other three bounds next to it are correct. There are two substantive findings. The test checks only one in-range value, so it does not check the bound that was broken. The non-obvious `nextDown`/`nextUp` expressions also have no comment explaining them. The skills loaded were `test-authoring`, which covers the tests, and `english-developer-style`, which covers wording. No doc-comment skill copy was provided under the skills directory, and none was loaded. Here is the output of the drift script:

```
PgResultSet.readDoubleValue(byte[], int, String) @3447: code-changed, comment-unchanged
ResultSetTest.testgetInt() @542: code-changed, no-comment
```

## Item 1: comments consistent with the code and with each other

The drift script blamed `readDoubleValue` for the change, but the changed line is a static field after that method, not part of its body. The method's comment, "Converts any numeric binary field to double value. This method does no overflow checking.", is still true. The inline comment at `PgResultSet.java:3519`, "for double values within the values of a long, just directly cast to long", was false on the base commit and is true again now. The `readLongValue` Javadoc (3473–3491) is unaffected. The change coins no terms and adds no dense sentences.

**Finding (substantive), `PgResultSet.java:3468–3471`.** The added expression `StrictMath.nextDown((double)Long.MAX_VALUE)` has no comment, and neither do the three constants beside it. Nothing says why the bound is `nextDown` of the limit rather than the limit itself. A reader who "simplifies" it to `(double)Long.MAX_VALUE` gets 2^63. That value is outside the `long` range, and `(long) d` would then quietly clamp it to `Long.MAX_VALUE` instead of throwing. That these four lines just produced a copy-paste regression shows readers do not follow them easily.

Request: one comment above the four constants answering this: "These are the largest/smallest float and double values whose cast to `long` does not saturate. `(double)Long.MAX_VALUE` rounds up to 2^63, which is out of range, hence `nextDown`."

## Item 2: claimed cases covered

There is no PR description, the commit has no body, and the test has no class comment. Claims come from the task statement and the title.

| Claimed case | Test |
| --- | --- |
| `getInt()` on a `double precision` value 2.0 returns 2 instead of throwing "Bad value for type int : 2" (binary path) | `ResultSetTest.testgetInt[binary = FORCE]`, lines 601–605 (`select 2.0 :: double precision`, `assertEquals(2, rs.getInt(1))`) |
| The cause: `LONG_MAX_DOUBLE` derived from `Long.MIN_VALUE` breaks the bounds check | Only covered indirectly by the 2.0 case. See Item 3 for the bound itself. |

Every hunk is claimed, and the change adds no commands.

**Taste.** The title says "LONG_MIN copy paste error", but the constant that was wrong and was fixed is `LONG_MAX_DOUBLE`. Someone searching the title for `LONG_MIN` would look at the wrong constant. The commit is already on `main`, so this only applies to how the changelog entry is worded.

## Item 3: boundaries, partitions, and the negative control

The rule the bug broke: *in the binary path, a `float8` value whose truncation lies in [`Long.MIN_VALUE`, `Long.MAX_VALUE`] (and then in the target type's range) converts; a value outside that range throws "Bad value for type …"* (`readLongValue`, 3517–3525).

Its axes:
- the value: in range, at the upper bound, just past it, at the lower bound, just past it;
- the getter (`getByte`/`getShort`/`getInt`/`getLong`): all four share the constant, so one getter per bound is enough;
- the transfer mode.

**The negative control is present.** The class is parameterized over `BinaryMode`. `REGULAR` takes the text path, which is green on the base commit, and `FORCE` (`prepareThreshold=-1`) takes `readLongValue`.

**Finding (substantive), `ResultSetTest.java:601–605`.** Only the in-range value 2.0 is tested. No test reads a `float8` near either `long` bound. The neighboring `testgetLong` does have these bounds for `float4` (rows 10–15 of `testboolfloat`, lines 117–126 and 772–787), but `float8` has none.

The current test still passes for any `LONG_MAX_DOUBLE` ≥ 2.0. That includes `(double)Integer.MAX_VALUE`, and it includes the clamping mistake from Item 1, `(double)Long.MAX_VALUE`, which would return `Long.MAX_VALUE` for 2^63 instead of throwing.

Request: `getLong` cases on `float8`, next to the existing `float4` bound rows:
- `9223372036854774784::float8` (the largest double below 2^63) returns a value within the tolerance the `float4` rows already use;
- `9223372036854775808::float8` (2^63) throws `SQLException`;
- `-9223372036854774784::float8` returns, as the lower-bound partner.

Each of these behaves the same in `REGULAR` mode, so the cases need no `assume`. The 2.0 case can move into that test.

## Item 3a: level, placement, and the environment

None. `readLongValue` is private and is reached only through a `ResultSet` holding binary-format bytes. Every neighboring test reaches it through a server, and pgjdbc's CI always provides PostgreSQL. The new lines sit in the existing `testgetInt` and share its fixture and the `BinaryMode` parameterization.

## Item 4: names by content, not by position

None. The only added name-like text is `// test for Issue #2748`, which is an issue identifier, not a position or an ordinal.

**Taste.** Per `test-authoring` §7, an issue number belongs in neither the test name nor its comment. The comment tells a reader of the file nothing the query and the assertion do not already show. If the 2.0 case moves into the boundary test requested in Item 3, that test's name should state the scenario instead, for example `getLong on float8 at the long bounds`.

## Item 5: the failure report

`assertEquals(2, rs.getInt(1))` prints both operands. On the base commit the failure is the thrown `PSQLException` "Bad value for type int : 2.0" under `testgetInt[binary = FORCE]`, which is readable.

**Taste.** `assertTrue(rs.next())` at line 603 has no message, but it matches every neighboring row, and `select 2.0` cannot return zero rows. The case is also appended after sixteen earlier assertions in the same method, so a failure in any of those hides this one. That is another reason to move it into its own test (Item 3).

## Item 6: what the writer says it verified

None stated. The commit has no body and there is no PR description, so there is no record of a red run on `2956b74` or of a mutation verdict. By reading the code, the new case would fail on the base commit in `FORCE` mode, because 2.0 > `nextDown(-2^63)`. That is a deduction, not a recorded run.

## Item 7: siblings of the change

None. The four constants are defined only at `PgResultSet.java:3468–3471` and used only at 3510 and 3520 (`git grep`). The other three bounds were checked:
- `LONG_MAX_FLOAT` uses the `nextDown(float)` overload, giving 2^63 − 2^39;
- `LONG_MIN_FLOAT` is `nextUp(-2^63f)`;
- `LONG_MIN_DOUBLE` is `nextUp(-2^63)`.

All three are derived from the right limit.

The `nextUp` on the minimum excludes −2^63 itself, which is exactly representable. The text path rejects the same value, though, because PostgreSQL prints it as `-9.223372036854776e+18`, so the two paths agree and this is not a defect. `CHANGELOG.md` gets its entries at release time (`50dc6bc`), so no entry is owed.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `nextDown`/`nextUp` bounds have no comment saying why the limit itself is not used | Substantive | `PgResultSet.java:3468` | 1 |
| Only the in-range value 2.0 is tested; no `float8` case at or just past either `long` bound | Substantive | `ResultSetTest.java:601` | 3 |
| Commit title names `LONG_MIN`; the fixed constant is `LONG_MAX_DOUBLE` | Taste | commit `661f9dd` | 2 |
| Issue-number comment carries nothing the reader needs | Taste | `ResultSetTest.java:601` | 4 |
| Case appended to `testgetInt` without a message; earlier assertions hide it | Taste | `ResultSetTest.java:603` | 5 |

The `javadoc-authoring` review checklist was not run, because no copy of that skill was provided. The change adds or changes no doc comment, so Item 1 does not depend on it.
