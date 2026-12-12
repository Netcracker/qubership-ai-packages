**Final review of `2956b74..HEAD`** (a one-line fix in `PgResultSet.java` plus an added test in `ResultSetTest.java`)

I loaded `final-review`, `test-authoring` and `english-developer-style`. I read only §§1–7 of `test-authoring` (lines 1–539 of 980). I did not read its Java and JUnit 4 reference files. I did not run the build or the tests. `javadoc-authoring` is not among the three skills I was told to use, so I applied its rules only as the final-review items state them.

The drift script reported two members:
- `PgResultSet.readDoubleValue(byte[], int, String) @3447: code-changed, comment-unchanged`
- `ResultSetTest.testgetInt() @542: code-changed, no-comment`

The `readDoubleValue` tag is the script's approximate parse. The changed line is the constant `LONG_MAX_DOUBLE` at line 3470, just below that method.

## Item 1: Comments consistent with the code and with each other

**Tagged members:**
- `readDoubleValue` is not affected. Its comment says it converts any numeric binary field to a double and never touches `LONG_MAX_DOUBLE`, so it is still true.
- `readLongValue`'s comment is also still true. The inline comment above the FLOAT8 branch, "for double values within the values of a long, just directly cast to long", now matches the constants. It was false in effect before the fix.
- The comment-drift tag on `testgetInt` is addressed under the next finding.

**Finding (taste):** `ResultSetTest.java:601` adds `// test for Issue #2748`.
- `test-authoring` §7 says an issue number belongs in the commit message, not in a comment or a test name.
- The comment also says nothing about why the test exists.
- If a comment stays, one past-tense sentence of the defect is allowed on a regression test, for example "getInt rejected every float8 value because the upper bound was derived from `Long.MIN_VALUE`".

**Terms the change introduces:** none. The change adds no new comment terms or member names.

**Over-compressed sentences, inline comments that restate a callee, and uncommented non-obvious expressions:** none were added.

## Item 2: Claimed cases covered

The task statement claims the following:
- **float8 value 2.0 through `getInt()`.** `testgetInt`, the last block, covers it, but only through `getInt`. The "Bad value for type int : 2" text is not asserted, which is fine because the test asserts the value.
- **The cause is `LONG_MAX_DOUBLE` derived from `Long.MIN_VALUE`.** The test fails on the base commit. On the base, `d <= LONG_MAX_DOUBLE` compares against about −9.2e18, so every ordinary float8 value is rejected.

No other sources of claims exist. The commit message is only the title, and no class comment makes a claim.

I found no commands to run and no hunks outside the claim.

**Finding (substantive):** the fix is in `readLongValue`, which backs `getByte`, `getShort`, `getInt` and `getLong`. The test exercises only `getInt`. See Item 3 for the rule and the untested cases.

## Item 3: Boundaries, partitions, and the negative control

**Rule the bug broke:** a binary float8 value that lies within the long range, and within the target type's range, converts to that type, and an out-of-range value raises `NUMERIC_VALUE_OUT_OF_RANGE`.

**Axes of that rule:**
- Sign of the value.
- Position relative to the long bounds. The upper bound is the line that changed.
- The getter used, because the minVal/maxVal check follows the switch.
- Binary or text transfer. `ResultSetTest` is parameterized over `BinaryMode`, so the new test runs in both modes. Forced binary mode is what reaches `readLongValue`.

**Finding (substantive), untested cases:** the only input is 2.0, and the explicit case is present. No test holds these inputs:
- **Upper boundary.** `getLong` on a double just below 2^63 (about 9.2e18) must succeed, and on 2^63 or 1e19 it must throw. This is the constant that was edited. A regression such as `<=` becoming `<`, or `nextDown` being dropped, would pass the current test. The existing check at `:777` uses `rs.getLong(2)` on a value near 9.22e18, but its source column is numeric or text, not float8.
- **Lower boundary and negatives.** −2.0 and a value below −2^63 are untested for float8. `LONG_MIN_DOUBLE` was correct before the fix, so −2.0 is a control that passed on the base, and it is missing.
- **Out-of-range for the narrower getters.** A float8 of 3e9 through `getInt` should throw. A float8 of 300 through `getByte` or 40000 through `getShort` should do the same. No float8 case reaches the min/max check.
- **Other getters on an in-range value.** `getByte`, `getShort` and `getLong` on 2.0 are untested.
- **Fractional value.** 2.5 truncates with `(long) d`, and no case pins that behavior.

Request: a small parameterized or table test over float8 values (−2.0, 0, 2.0, 2.5, the value just under 2^63, 2^63, and a value below −2^63) for `getLong`. Add one narrower getter that rejects an out-of-range value, such as `getInt` on 3e9.

**Negative control:** the float4 branch is not involved in this defect and has the correct constants. The text-transfer path is the control in non-forced mode, and the parameterization covers it.

**Siblings of the constants:** `LONG_MAX_FLOAT` and `LONG_MIN_FLOAT` look correct. Both use `nextDown(Long.MAX_VALUE)` and `nextUp(Long.MIN_VALUE)`, and both are used only at lines 3510 and 3520. A separate observation, with no request: `nextUp(Long.MIN_VALUE)` excludes −2^63, which is a valid long, so that value is rejected. This predates the change and is out of scope.

## Item 3a: Level, placement, and the environment

- **Level.** The test needs a server, and the behavior is observable only through `ResultSet` on a binary field. `readLongValue` is private and takes bytes. A small in-process test would need a `PgResultSet` built over crafted `Field`s and tuples, which this module's test setup likely does not offer. The server-backed test is acceptable. Nothing in the change shows whether CI always runs `ResultSetTest` in forced binary mode. That is the existing parameterization, so there is no finding.
- **Placement.** The new block was appended inside `testgetInt`, after the `while` loop and `rs.close()`. It is beside the existing tests, which is good. It breaks "one behavior per test" (`test-authoring` §7). The method already holds many acts, and the new one is a second scenario after an assert and a loop. A failure in the earlier part hides it, and the name `testgetInt` cannot say both. Taste, because the file follows this style throughout: a method of its own, for example `getIntOfFloat8Value`, gives the new case its own report line. The added empty line before `}` is a minor cosmetic point and not reported.
- **Skips.** None are needed.

## Item 4: Names by content, not by position

The change adds a comment with an issue number, which is not an ordinal. The method name `testgetInt` is a location name that already existed. **None** otherwise.

## Item 5: The failure report

- `assertEquals(2, rs.getInt(1))` prints both operands, in the expected-then-actual order that JUnit 4 uses. **None.**
- `assertTrue(rs.next())` is a boolean assertion on a method that returns a boolean, which is fine.
- The parameterized ids are `binary = {0}`, which are not indexes.

## Item 6: What the writer says it verified

No evidence is stated. There is no red run on the base commit, no mutation verdict, and no description. From reading the code, the new test would fail on the base for the stated reason: the bound check rejects 2.0 in forced binary mode. That is my reading, not the writer's evidence. Request: record the failing output from the base commit, which should show `Bad value for type int : 2.0`.

## Item 7: Siblings of the change

- **`LONG_MAX_DOUBLE`** is used at one site, `PgResultSet.java:3520`, which the fix covers.
- **`readLongValue`** has 4 callers: `getByte` (2415), `getShort` (2474), `getInt` (2501) and `getLong` (2529). All pass through the corrected check, so the defect is fixed for all four. The tests do not cover three of them, as Item 3 says.
- **`readDoubleValue`** has 3 callers, at 2393, 2698 and 2719. It does not use the constants, so the defect does not apply there.
- **The two float constants** are the same pattern as the broken constant. I checked them: both are correct, as above.
- **Set-membership siblings and symptom-sibling paths:** not applicable. The change adds no member to a set. The text-transfer path does not use these constants.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Float8 conversion is tested for one input, 2.0 via `getInt`. There is no upper or lower long boundary, no negative, no out-of-range rejection and no `getLong`/`getShort`/`getByte` case | Substantive | `ResultSetTest.java:601` | 3 |
| No red-on-base evidence or mutation verdict is stated | Substantive | `ResultSetTest.java:601` | 6 |
| The comment `// test for Issue #2748` carries an issue number and explains nothing | Taste | `ResultSetTest.java:601` | 1 |
| The new scenario is a second act appended to `testgetInt` and not a test of its own | Taste | `ResultSetTest.java:601` | 3a |

The drift script parses Java approximately. It tagged `readDoubleValue` for a change that sits in a neighboring constant, so I read the constants by hand.
