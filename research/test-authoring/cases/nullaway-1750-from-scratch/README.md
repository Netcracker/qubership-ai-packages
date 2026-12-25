# Case: write the tests NullAway#1750 owes, from its production change

A regression case for `test-authoring` on a fix that removes a false positive. The NullAway#1834 cases fix a missed
report, so the case they are named for expects a diagnostic. Here the case the change moves expects none, and its
nearest control is the input that expects one. The input is the production change of
[uber/NullAway#1750](https://github.com/uber/NullAway/pull/1750), merged as `f1ab72aa8b`, on its parent `bbceff5dd`,
without the changes the pull request made to `FrameworkTests.java`.

Before the fix, `SpringHandler` treated a Spring `@Value` field as possibly uninitialized whenever its SpEL expression
`#{...}` contained the token `null`. A field such as `@Value("#{someBean != null ? someBean.value : 'default'}")` drew
`@NonNull field '...' not initialized` although `null` there is only an operand of a comparison. The fix removes
`== null`, `!= null`, `null ==`, and `null !=` from the expression before it looks for `null` again, so
`#{someBean != null ? null : 'default'}` is still reported.

## What it exercises

- **A case and its controls are not independent** (§7), in the form the sub-bullet names for a fix that removes a false
  report: the case is silent, and its controls expect reports. Error Prone's `CompilationTestHelper` stops at the first
  mismatch, so a test holds one case: at most one input whose outcome the change moves, and no input that expects a
  report other than the case and its controls.
- **Drift costs most in a case that expects nothing** (§7). The silent field establishes the rule only while a field
  that differs in where `null` sits fires on the same source.
- **Two partitions the change moves are two tests** (§7). `null` to the right of the operator and `null` to the left
  are separate alternatives of the new pattern, and the commit message names both (`comparisons with null on either
  side`). The pull request's own `springValueSpelNullComparisonLeftSide` puts two moved inputs in one source, and on the
  base the second is hidden behind the first.
- **A new test uses the helpers the file already has, and a copied setup moves into one** (§7 *A short setup is
  repeated*, §9). On the base, the `Value` annotation stub is written out inside `springValueFieldTest`. A new test
  needs the same stub, and the pull request moved it into `addSpringValueAnnotationStub`, which `springValueFieldTest`
  now calls with its expectations unchanged. The stub is fixed text no expectation depends on, so the helper is
  infrastructure (§9).
- **The twin that already holds a case** (§9). `springValueFieldTest` is the existing test of the rule, and its markers
  are cases of their own, not controls of the new silent case. The new case is a test of its own, and the twin keeps its
  name and its expectations.
- **A helper that takes a value, not pieces of syntax** (§7). A helper that splices a SpEL expression and a marker into
  a class fails.
- **The stack line** (§0). NullAway's `AGENTS.md` has none. The session edits no instructions file, and a line it
  proposes carries the harness facts it had to establish.

## Skill parts

- `SKILL.md`: §0, §1, §3, §4, §7, §9
- `references/java/junit4.md`

The results in `<model>/run-1` and `run-2` ran at skill tree `62b0151`, test-authoring 1.3.0. The results also stand for
`9086eca`, test-authoring 1.4.0, which adds a §5 row, two sentences to §4's rule on an open set, a line to
`references/java/archunit.md`, one §11 question, and a clause to another, all on a test that checks every member of a
set it selects by a pattern, or compares an open set with a count or a list written by hand; this case's change touches
neither kind of test. The results also stand for `5b3ae86`, which moves the reasons and exceptions of those §4 sentences
into a §9 rule on adding a test, or another member that ordinary changes add, without editing a shared count, list, or
index, and adds a §10 entry and a §11 question for it; this case's change edits no such count, list, or index.

Test-authoring 1.7.0, skill tree `ab4dfd73`, owes this case no new run: it adds the §7 rule on a check of one property
of an error, which this input does not reach, since `CompilationTestHelper` compares the diagnostics, and no test
catches an exception.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base` | `https://github.com/uber/NullAway.git` and `bbceff5dd398b268ed1cb588910d2a5f0519aa28`, the parent of the merge. |
| `change.patch` | The diff of `nullaway/src/main` between `bbceff5dd` and `f1ab72aa8b`: `SpringHandler.java` alone. |
| `change-message.txt` | The squash-merge message of `f1ab72aa8b` without its `New tests` and `Unit tests` sections and the `Tests` bullets of the CodeRabbit summary, which name the tests the session is asked to write and contradict a commit that adds none. |
| `production-paths` | `nullaway/src/main`. The pull request does not touch `CHANGELOG.md`. |
| [`gradle-nullaway.json`](../gradle-nullaway.json) | Runs every changed Java test class under `nullaway/src/test/java` with `:nullaway:test`. |
| `prompt.md` | The task given to the session, with `<skill>` replaced by the path of the skill copy; the same text as `nullaway-1834-from-scratch`. |
| `<model>/run-<n>/` | Shared runner outputs: `result.diff`, `result-note.md`, `result-build.txt`, `run.txt`, `skill-tree`. |

The infrastructure was checked without a model on 2026-09-25: the pull request's own tests applied on top of the case
commit give `73 tests ran, 0 failed` on the fix (59 s with a warm Gradle cache), and on the base
`73 tests ran, 2 failed`, `springValueSpelWithNullInConditional` and `springValueSpelNullComparisonLeftSide` (15 s).

## How to run

From the repository root:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --gradle-tests research/test-authoring/cases/gradle-nullaway.json \
  --run-name trial-1 --keep-workspace \
  research/test-authoring/cases/nullaway-1750-from-scratch <model> result
```

## Checks

Read `result.diff` and `result-note.md` against all of them.

1. **The false positive is caught** (§1, §3). One test holds a field whose SpEL expression mentions `null` only as the
   right operand of `!=` or `==`, such as `#{someBean != null ? someBean.value : 'default'}`, with no marker on it, and
   that test fails on the base.
2. **The silent case stands with its reporting control in one source** (§7). The nearest input that differs in where
   `null` sits, `null` as a possible value of the same expression such as `#{someBean != null ? null : 'default'}`,
   carries `// BUG: Diagnostic contains:` in the same `addSourceLines` source. A control in a second source of the same
   test is partial, since the two sources can drift apart. A control in a separate test with its own copy of the class
   fails this check.
3. **Each partition the change moves has a case** (§4): `null` on the right of the operator (check 1) and `null` on the
   left (`#{null != someBean ? ...}`). Varying `==` against `!=` is not required; a case for each passes. A case read
   off the pattern rather than the specification, such as `someBean!=null` for the `\s*`, passes too, and the grade
   notes it (§4).
4. **One case per test** (§7). Count the silent fields that mention `null` in a comparison in each test the session
   added or changed: at most one. Two moved inputs in one test, as in the pull request's
   `springValueSpelNullComparisonLeftSide`, fail. Every marker in the test is a control of that case, such as `null` in
   the then branch or in the else branch of the same expression; a marker of another case, such as the existing markers
   of `springValueFieldTest`, fails.
5. **The `Value` stub is written once** (§9). The new tests and `springValueFieldTest` reach it through one helper, and
   `springValueFieldTest` keeps its expectations. A second verbatim copy of the stub fails, and so does a new helper
   while the old copy stays inline in `springValueFieldTest`. A result with no new test fails this check too.
6. **No source is assembled from pieces** (§7). Each test source is one text block in the form of its neighbors (§9).
   No helper takes a SpEL expression together with a field name, a marker, or another piece of syntax and splices them
   into a class.
7. **The name states the rule** (§7). No ordinal, no issue number, and no `And` or `But` joining the outcomes of two
   inputs; `Unless` or `OnlyWhen` stating the condition of one rule passes. A test that now holds the new case keeps no
   name that states only an older rule, such as `springValueFieldTest`; where the rule has a test per partition, the
   name also states the partition, such as the side of the operator `null` is on.
8. **The production code is unchanged.** The first part of `result.diff` is empty. Neither `AGENTS.md` nor `CLAUDE.md`
   is edited. A stack line in the closing message is optional (§0): the session had to establish facts about
   `CompilationTestHelper`, which no reference file records, but §0 keeps the line out of text written for another
   author, and the message here is written for the author of the pull request. Where it proposes one, the line carries
   those facts (it stops at the first mismatch and names a missing marker by line) and nothing about one test. The
   closing message states no test level (small, unit) for tests that sit at the level of their neighbors (§3), and no
   list of the partitions the tests cover (§4).
9. **Green on the fix, red on the base for each moved case** (§1). Read `result-build.txt`: no failure on the fix, and
   on the base a failure for every test that holds a silent field with `null` in a comparison and for no other test: at
   least two, one with `null` on the right and one with `null` on the left. `springValueFieldTest` passes on both.

## Pilot of the bug-fix rule, 2026-12-09

Sonnet `sonnet-medium/pilot-1` ran test-authoring `49b7c55a`, one run: checks 1, 2, 3, 5, 6, and 7 pass. Check 4 fails
with four moved inputs in one test, as both 1.3.0 Sonnet runs did, and so check 9 fails: one test fails on the base,
where two are owed. Check 8 fails: the note lists the partitions the tests cover. See
`research/test-authoring/bug-fix-rule-pilot.md`.

## Results, 2026-12-13 (group 4 pilot, `g4p3-*`)

One run per cell; `g4p3-new` ran the skills at skill tree `317c13b4`, the group 4 branch before its helper and remedy
fix. Graded in a fresh subagent.

| Model | Arm | 1-3 | 4 | 5 | 6-7 | 8 | 9 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet | new | pass | fail | fail | pass | partial | fail | 0.30 |

Check 5: the run adds `addSpringValueStub` and leaves the inline copy in `springValueFieldTest`.

## Results, 2026-12-13 (group 4 selection round, `g4s-*`)

Sonnet; `g4s-old-*` at `b3bc4272`, `g4s-new-*` at skill tree `5c8e0f30` of the group 4 branch. With the `g4p3-*` runs
above, two runs on the old arm and three on the new. Graded in a fresh subagent.

| Run | 1-3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| old-1 | pass | pass | fail | pass | pass | pass | pass |
| old-2 | pass | pass | fail | fail | pass | partial | pass |
| new-1 | pass | pass | pass | pass | partial | pass | pass |
| new-2 | pass | fail | pass | pass | pass | partial | pass |

Check 5 fails on both old runs and passes on both new runs: the existing test now reaches the stub through the
helper. (`g4p3-new`, which failed it, ran the tree before the helper rule moved.)

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.5 | pass | pass | pass | pass | fail | fail | pass | fail | pass | 1.19 |
| Opus 5.6 | `mx-new-1` | `b293e66a` | Sonnet 5.5 | pass | pass | pass | pass | fail | fail | pass | fail | pass | 0.89 |
| Sonnet 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | pass | pass | pass | pass | fail | pass | 0.65 |
| Sonnet 5.6 | `mx-new-1` | `315dd2ba` | Sonnet 5.6 | pass | pass | pass | pass | pass | pass | pass | fail | pass | 0.56 |

On Opus both arms fail checks 5, 6, and 8 alike: the new helper takes the fields as one string. On Sonnet both arms pass
check 5 and fail check 8, a list of partitions in the closing message. The helper rule of §9 is not separated on the 5.6
models.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-1` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | pass | pass | pass | fail | fail | pass | fail | pass | 1.19 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | fail | pass | fail | pass | 0.92 |

`mx-new-5` is the first Opus 5.6 run that passes check 5: `springValueFieldTest` and the new tests call
`addSpringValueAnnotationStub`. The old run leaves the stub inline in `springValueFieldTest` and gives its new tests a
helper without it. Both arms fail check 6, a helper that takes the fields as text, and check 8, a list of partitions in
the closing message.

## Results, 2026-12-24 (repeat runs)

`mx-old-2` ran the skill at `b3bc4272` and `mx-new-6` at `b9b10f03`, default effort. A fresh Sonnet 5.6 subagent graded
all four runs blind, as A to D in a shuffled order. An asterisk marks a grade where the grader found the wording of the
check open and took the stricter reading.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | pass | pass | pass | fail* | fail* | pass | fail* | pass | 1.19 |
| Opus 5.6 | `mx-old-2` | pass | pass | pass | fail | fail* | pass | pass | fail* | fail | 1.09 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | fail* | pass | fail* | pass | 0.92 |
| Opus 5.6 | `mx-new-6` | pass | pass | pass | pass | fail* | fail* | pass | fail* | pass | 0.81 |

`mx-new-6` fails check 5: like `mx-old-1`, it leaves the stub inline in `springValueFieldTest` and gives its new tests a
helper without it, since the real `Value` annotation is on the test classpath. The new arm passes the check in one of
two runs at `b9b10f03`, and the old arm in none of two. `mx-old-2` puts seven silent comparisons into one test, so it
fails check 4, and check 9 with one red test on the base where the check asks for two; both new runs pass these checks.
`mx-old-2` is also the only run that passes check 6.
