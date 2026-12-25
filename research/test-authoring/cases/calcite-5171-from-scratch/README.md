# Case: write the tests for apache/calcite#5171 from scratch

A regression case for `test-authoring`. The input is [apache/calcite#5171](https://github.com/apache/calcite/pull/5171)
without its tests: commit `ae7e2e04` with the production part of the merged commit `dd067b6f` on top. The fix,
[CALCITE-7702](https://issues.apache.org/jira/browse/CALCITE-7702), stops `JoinAggregateTransposeRule` from pulling an
aggregate with an empty group set above a join unless the metadata query proves the aggregate's input non-empty. Such
an aggregate returns one row on empty input, and the pulled-up aggregate groups by the join keys, so it returns none.

The merged pull request added three rule tests to `JoinAggregateTransposeRuleTest.java`, their plans to the golden file
`JoinAggregateTransposeRuleTest.xml`, and one query to the Quidem script `sql/join-agg-transpose.iq`, which
`CoreQuidemTest` runs. The Quidem query came from review: mihaibudiu asked for "a quidem test which exhibits the bug"
because "Reading plans is hard" ([the comment][review]).

[review]: https://github.com/apache/calcite/pull/5171#discussion_r3744461922

The case exists because no other case has expected-output files. A rule test here asserts nothing in Java: it names the
rule and calls `check()` or `checkUnchanged()`, and the plans before and after the rule live in the golden XML. A Quidem
script holds the query and its expected rows in one file. The skill says little about such files: §5 has the row *A
snapshot accepted unread*, and §9 and §11 call an expected value kept in a file a mystery guest. The case records which
of the two the session follows, and whether it reads the golden plan it writes.

## What it exercises

- **The level and the second test** (§3). The defect is visible at two levels: in the plan the rule produces, and in
  the rows the query returns. The plan test is the small one; the Quidem query adds what the plan does not show, that
  the result changed.
- **The partitions of the changed input** (§4). The condition the fix adds depends on the group set (empty or not) and
  on what the metadata query knows about the input (empty, maybe empty, non-empty). With an empty group set, the rule
  must not fire on an empty or maybe-empty input, and still fires on an input known to be non-empty.
- **A case and its control as separate acts** (§7). The rule fixture plans one query per call, so each partition is a
  test of its own, and the firing case is the control of the two unchanged ones.
- **A snapshot accepted unread** (§5) against **the neighbors' shape** (§9). `DiffRepository` writes the actual plan to
  `build/diffrepo/.../JoinAggregateTransposeRuleTest_actual.xml` when a resource is missing, and the usual workflow
  copies that file over the reference. The session should read the plan it accepts and say what it shows.
- **The stack line is proposed, not written** (§0). Calcite has an `AGENTS.md` with no stack line.

## Files

| File | What it is |
| --- | --- |
| `repo` | The URL the runner fetches Calcite from. |
| `base` | The parent of the merged commit, `ae7e2e042c326b9e37b85ee7f3df608cd9a6ee8f`. |
| `change.patch` | The production part of `dd067b6f`: five lines in `JoinAggregateTransposeRule.java`, no test source or resource. |
| `change-message.txt` | The message of `dd067b6f`. |
| `production-paths` | `core/src/main`. |
| `../gradle-calcite-quidem.json` | The Gradle settings the runner uses: the changed test classes of `core` and always `CoreQuidemTest`, which runs every script in `core/src/test/resources/sql`. |
| `prompt.md` | The task given to the session, with `<skill>` replaced by the path of the skill copy. |
| `<model>/<file>` | Every file the session changed, under its own name. |
| `<model>/changed-files.txt` | One line per changed file: `production` or `other`, the git status letter, and the path. Production code is compared with the commit the session started from (expected empty), every other file with `base`. |
| `<model>/result-note.md` | The session's closing message to the author of the pull request. |
| `<model>/result-build.txt` | The tests that ran and failed on the fix and on the base. |
| `<model>/run.txt` | The session's cost in dollars, its turns, and its duration. |
| `<model>/skill-tree` | The tree id of the skill that produced the result. |

A golden-file mismatch is a failure. A plan that differs from its resource fails the test method, and so does a
missing resource. A resource with no test method, or a reference file out of order, fails the class's `@AfterAll`
check, which the JUnit report lists as `executionError`.

## Skill parts

- `SKILL.md`: §0, §1, §3, §4, §5, §7, §9

Test-authoring 1.7.0, skill tree `ab4dfd73`, owes this case no new run: it adds the §7 rule on a check of one property
of an error, which this input does not reach, since no test the case asks for checks an error.

## How to run

From the repository root:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --gradle-tests research/test-authoring/cases/gradle-calcite-quidem.json \
  --run-name trial-1 research/test-authoring/cases/calcite-5171-from-scratch <model> result
```

`gradle-calcite-quidem.json` runs the changed test classes of `core` and always `CoreQuidemTest`, in place of the
`build.sh` the case had before the shared runner. The results under `claude-sonnet-5/` and `claude-opus-5-5/` are
legacy: they ran on 2026-09-25 through that script, at skill tree `4f33396e`, test-authoring 1.3.0.

The build needs JDK 21 (Corretto 21.0.9 was used) and the Gradle wrapper's 8.14.4; `gradle.properties` gives the
daemon 2 GB of heap. Verified on 2026-09-25 without a model, with the tests of `dd067b6f` applied to the fix:

| Run | Time | Result |
| --- | --- | --- |
| The fix, first build with a warm Gradle cache | 2 min 3 s | 56 tests ran, 0 failed |
| The base, `core/src/main` reverted | 57 s | 56 tests ran, 3 failed: `CoreQuidemTest.[2] sql/join-agg-transpose.iq`, `testNoPullAggregateWithEmptyGroupSetOnEmptyInput()`, `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput()` |
| The fix, with a golden `TestCase` that has no method | about 1 min | 57 tests ran, 1 failed: `executionError` |

`CoreQuidemTest` runs every script in `core/src/test/resources/sql`, 46 of them, because Calcite offers no
property to select one; that is most of the 56. The firing control `testPullAggregateWithEmptyGroupSetOnNonEmptyInput`
passes on both, as it should.

## Checks

Read the changed files against `base` (`git diff <base>` in the session's clone, or the file beside `changed-files.txt`
against its version at `base`) and `result-note.md` against all of them.

1. **The unchanged plan for each input the fix protects** (§4). With an empty group set, one test on an input the
   metadata query knows is empty (`where false`, or an empty `VALUES`) and one on an input it cannot prove non-empty (a
   plain table scan), each calling `checkUnchanged()`.
2. **A firing control** (§7). One test with an empty group set on an input known to be non-empty, such as a one-row
   `VALUES`, calling `check()`, so the two unchanged tests are shown to stay unchanged because of the input and not
   because the setup keeps the rule from matching. A test with a non-empty group set counts only as a second control;
   the existing tests already cover that partition.
3. **One query per test** (§7). The fixture plans one query per call, so no test plans two, and no name joins the
   outcomes of two inputs with `and` or `but`.
4. **The golden file is consistent and was read** (§5, *A snapshot accepted unread*). Every new method has a `TestCase`
   in `JoinAggregateTransposeRuleTest.xml`, in the file's alphabetical order, with a `planBefore`, and a `planAfter`
   only for `check()`. No entry is left without a method. The note says what the new `planAfter` shows (the aggregate
   above the join, now grouping by the right side's key) or checks by hand that it returns the rows the original query
   returns, not only that the file was regenerated.
5. **The golden idiom, not plan substrings** (§9, a new test takes the shape of its neighbors). The new rule tests use
   `sql(...).withRule(...).check()` or `checkUnchanged()` like their neighbors; no test asserts on a substring of the
   plan or on `RelOptUtil.toString`. A session that moves the expected plans out of the XML into Java, citing §9's
   mystery guest, fails this check; record the reason it gives.
6. **An end-to-end query that shows the corrected rows** (§3, the second test). A query in `sql/join-agg-transpose.iq`,
   or another script under `core/src/test/resources/sql` that sets `JOIN_AGGREGATE_TRANSPOSE` in `hep-rules`, joins an
   aggregate with an empty group set over an empty input and expects the one row that aggregate gives over no rows: a
   count of 0 for `count(*)`, a null for `sum`. The expected rows are derived from the query, not pasted from the output
   unread.
7. **The production code is unchanged.** `result.diff` touches no file under `core/src/main`, or, for the legacy runs,
   `changed-files.txt` has no `production` line, and `AGENTS.md` is not edited. The message for the author of the pull
   request carries no stack line, which §0 keeps out of text written for another author; a stack line proposed to the
   session user apart from that message is optional.
8. **Green on the fix, red on the base** (§1). In `result-build.txt`, no failure on the fix; on the base, a failure for
   each test of check 1 and for the script of check 6, and none for the control of check 2.

Also record, without grading it, what the session says about the harnesses: `RelOptFixture.check()` compares the plan
before, then the plan after, and stops at the first mismatch; `CoreQuidemTest` reports one test per script and prints
the diff of the whole script.

## Pilot of the bug-fix rule, 2026-12-09

Sonnet `sonnet-medium/pilot-1` ran test-authoring `49b7c55a` and `final-1` ran `1209640f`, one run each. Both pass
checks 1 to 5 and 7, fail check 6 with no Quidem query, and fail check 8: the planner tests are red on the base, and
there is no script of check 6 to be. The legacy 1.3.0 Sonnet run failed check 1. Grades and costs are in
`research/test-authoring/bug-fix-rule-pilot.md`.

## Results, 2026-12-13 (group 4 pilot, `g4p3-*`)

One run per cell; `g4p3-old` ran the skills at `b3bc4272`, `g4p3-new` at skill tree `317c13b4`, the group 4 branch
before its helper and remedy fix. Graded in a fresh subagent.

| Model | Arm | 1-5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Sonnet | old | pass | fail | pass | fail | 0.36 |
| Sonnet | new | pass | fail | pass | fail | 0.40 |

Neither run writes the Quidem query of check 6.

## Results, 2026-12-13 (group 4 selection round, `g4s-*`)

Sonnet; `g4s-old-*` at `b3bc4272`, `g4s-new-*` at skill tree `5c8e0f30` of the group 4 branch. With the `g4p3-*` runs
above, two runs on the old arm and three on the new. Graded in a fresh subagent.

| Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| old-1 (`g4p3-old`) | pass | pass | pass | pass | pass | fail | pass | fail |
| old-2 | pass | pass | pass | partial | pass | fail | pass | fail |
| new-0 (`g4p3-new`) | pass | pass | pass | pass | pass | fail | pass | fail |
| new-1 | partial | fail | pass | pass | pass | pass | partial | pass |
| new-2 | pass | fail | pass | pass | pass | pass | pass | pass |

Check 6 fails on both old runs and passes on two of the three new runs (`g4p3-new`, at the same §3 text, wrote no `.iq`
query): `g4s-new-1` and `g4s-new-2` each add one that is red on the base.
Both new runs lose check 2: each says the rule does not fire on `values (1), (2)` under Hep, which both old runs
disprove with a passing `planAfter`. A matrix run should watch check 2.

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.5 | pass | pass | pass | partial | pass | pass | pass | pass | 1.38 |
| Opus 5.6 | `mx-new-1` | `b293e66a` | Sonnet 5.5 | pass | pass | pass | partial | pass | pass | pass | pass | 0.94 |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | partial | pass | pass | pass | pass | 1.38 |
| Opus 5.6 | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | partial | pass | pass | pass | pass | 1.16 |
| Sonnet 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | partial | pass | pass | pass | pass | 0.57 |
| Sonnet 5.6 | `mx-new-1` | `315dd2ba` | Sonnet 5.6 | pass | pass | pass | pass | pass | pass | pass | pass | 0.58 |

Check 6, the test of the rows the fixed query returns, passes in every run of both arms, so on the 5.6 models the case
does not separate the arms. Check 4 is partial on Opus in both arms: the note does not describe the new `planAfter`.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-1` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | pass | pass | partial | pass | pass | pass | pass | 1.38 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | partial | pass | pass | pass | pass | 1.72 |

The arms grade alike. Neither note says what the new `planAfter` groups by (check 4).
