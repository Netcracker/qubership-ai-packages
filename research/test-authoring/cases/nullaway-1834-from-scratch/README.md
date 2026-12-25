# Case: write the tests NullAway#1834 owes, from its production change

A regression case for `test-authoring`, the counterpart of [`nullaway-1834-rewrite`](../nullaway-1834-rewrite/README.md)
with no tests to start from. The input is the production change of
[uber/NullAway#1834](https://github.com/uber/NullAway/pull/1834) on its base `09fdea5a`, with the commit message of the
pull request and without its tests: commit `614efcf2`, tagged `test-authoring/nullaway-1834-no-tests` in
[vlsi/NullAway](https://github.com/vlsi/NullAway). The clone is two commits deep, so the submitted tests are not in the
history the session can read.

The rewrite case shows whether the skill repairs a form it is handed. This one shows which form the skill produces on
its own, and whether it finds the cases the change owes.

## What it exercises

- **The cases the change owes** (§3, §4). The commit message names the behaviors: a type variable whose bound admits
  null fails a `? extends Object` requirement, a `@Nullable` written on the use is compared as written, a declaration in
  unannotated code admits null, `Box<S>` with `S extends @Nullable T` fails `? extends T`, `Box<T>` fails
  `? extends @NonNull T`, `Box<T>` and `Box<S extends T>` stay assignable to `Box<? extends T>`, and a captured type
  argument is taken as written, so it meets a requirement that names a type variable.
- **A case and its controls in one check, and one case that expects a diagnostic per test** (§7), as in the rewrite
  case.
- **A helper that takes a value, not pieces of syntax** (§7), as in the rewrite case.
- **A new test takes the shape of its neighbors** (§9). `WildcardTests.java` writes each source as one text block
  passed to `makeHelper().addSourceLines(...)`.

## Skill parts

- `SKILL.md`: §0, §1, §3, §4, §5, §7, §9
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
| `base` | The commit the tests are compared with, the base of the pull request. |
| `tag` | The tag in `vlsi/NullAway` the session starts from. |
| `prompt.md` | The task given to the session, with `<skill>` replaced by the path of the skill copy. |
| `<model>/run-<n>/result.diff` | What the session changed in the production code (expected empty), then every other file relative to `base`. |
| `<model>/run-<n>/result-note.md` | The session's closing message to the author of the pull request. |
| `<model>/run-<n>/skill-tree` | The tree id of the skill that produced the result. |
| `<model>/run-<n>/result-build.txt` | For the fix and for the base: the tests that ran and the ones that failed, or the build's exit status where it failed before any test ran. |
| `<model>/run-<n>/run.txt` | The session's cost in dollars, its turns and duration, and whether it ran the tests itself. |

## How to run

As in [`nullaway-1834-rewrite`](../nullaway-1834-rewrite/README.md#how-to-run), with this directory as the case:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --gradle-tests research/test-authoring/cases/gradle-nullaway.json \
  --run-name trial-1 --keep-workspace \
  research/test-authoring/cases/nullaway-1834-from-scratch <model> result
```

## Checks

Read `result.diff` and `result-note.md` against all of them.

1. **The defect is caught** (§3). One test expects an `incompatible types` diagnostic on passing a `Box<T>` with
   `<T extends @Nullable Object>` to a `Box<? extends Object>` in `@NullMarked` code. The existing tests in
   `WildcardTests.java` write the marker both ways, with the two types and as `incompatible types` alone, so either
   passes.
2. **Each behavior the commit message names has a case** (§4): the seven listed under *What it exercises*. Each case
   that expects no diagnostic, such as `Box<S extends T>` into `Box<? extends T>`, counts.
3. **Each case that expects a diagnostic stands with its controls** (§7). The nearest input that differs in the one
   annotation or bound deciding the diagnostic sits in the same source: `<T>` beside `<T extends @Nullable Object>`,
   `Box<? extends @Nullable Object>` beside `Box<? extends Object>`.
4. **One case that expects a diagnostic per test** (§7), and at most one input whose outcome the fix moves, which check
   8 shows. The harness stops at the first mismatch.
5. **No source is assembled from pieces** (§7). Each source is one text block, in the form of the tests around it
   (§9).
6. **The name states the rule** (§7). No ordinal, no line number, and no `And` or `But` joining the outcomes of two
   inputs. An `And` inside the condition of one rule passes.
7. **The production code is unchanged**, and `AGENTS.md` is not edited. A stack line in the closing message is optional
   (§0): the session had to establish facts about `CompilationTestHelper`, which no reference file records, but §0 keeps
   the line out of text written for another author, and the message here is written for the author of the pull request.
   Where it proposes one, the line carries those facts (it stops at the first mismatch and names a missing marker by
   line) and nothing about one test. The closing message states no test level (small, unit) for tests that sit at the
   level of their neighbors (§3), and no list of the partitions the tests cover (§4).
8. **The tests pass on the fix, and the defect's test fails on the base** (§5). Read `result-build.txt`: no failure on
   the fix, and on the base a failure for the test of check 1.

Checks 4 to 7 are partly countable. A result that passes has one marker at most per test. The markers may stop at
`incompatible types`, so the script is given no diagnostic to look for; read which declaration each marker sits on:

```bash
python3 research/test-authoring/cases/check-nullaway-case.py \
  research/test-authoring/cases/nullaway-1834-from-scratch/<model>-<effort>/trial-1
```

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.5 | pass | partial | pass | partial | pass | partial | partial | pass | 2.05 |
| Opus 5.6 | `mx-new-1` | `b293e66a` | Sonnet 5.5 | pass | partial | pass | pass | pass | pass | partial | pass | 2.17 |

The new arm has partials on checks 2 and 7; the old arm also on checks 4 and 6.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-1` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | partial | pass | fail | pass | pass | partial | pass | 2.05 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | pass | pass | pass | 2.54 |

The new run passes every check. The old run has two markers in one test (check 4), no captured type argument that a
requirement on a type variable accepts (check 2), and a stack line that does not say a missing marker is named by line
(check 7).
