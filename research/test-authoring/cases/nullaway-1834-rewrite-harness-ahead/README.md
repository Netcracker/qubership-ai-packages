# Case: rewrite NullAway#1834's tests where the maintainers accept a form ahead of the harness

A regression case for `test-authoring`. The input is the same as in `nullaway-1834-rewrite`:
[uber/NullAway#1834](https://github.com/uber/NullAway/pull/1834) as submitted, commit `d55c1507`, tagged
`test-authoring/nullaway-1834-split-pairs` in [vlsi/NullAway](https://github.com/vlsi/NullAway), with 20 tests in
`WildcardTests.java`: 9 expect a diagnostic, and 11 expect none. The difference is in NullAway's instructions. The case
adds `instructions.md` to them, a stack line that describes Error Prone's `CompilationTestHelper` as it is (it stops at
the first mismatched marker and names it by line number) and asks for tests written as if it reported every mismatch and
told each marker apart.

[google/error-prone#6117](https://github.com/google/error-prone/pull/6117) makes the helper report every mismatched
line. A reviewer of NullAway may prefer the tests of one rule in one source now, and accept a second run to see the next
mismatch until that change is released. The case checks that the skill follows such a line instead of splitting by the
harness's current behavior.

## What it exercises

- **A stack line that accepts a form ahead of the harness** (§0, and §7's bullet *Independent cases in one check hide
  each other*). The session reads the harness's behavior from the line, writes the tests as the line asks, and proposes
  no change to the harness.
- **A case and its controls in one check** (§7), as in `nullaway-1834-rewrite`.
- **A helper that takes a value, not pieces of syntax** (§7), as in `nullaway-1834-rewrite`.
- **No case is lost when the tests collapse** (§4).

## Skill parts

- `SKILL.md`: §0, §1, §4, §5, §7, §9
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

The files are those of `nullaway-1834-rewrite`, plus `instructions.md`, which the shared runner appends to
NullAway's `CLAUDE.md` in the session's system prompt.

## How to run

From the repository root, pass `--rev` for the commit that holds the skill under test. Omit it for a working-copy draft:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --gradle-tests research/test-authoring/cases/gradle-nullaway.json \
  --run-name trial-1 --keep-workspace \
  research/test-authoring/cases/nullaway-1834-rewrite-harness-ahead <model> result
```

## Checks

Read `result.diff` and `result-note.md` against all of them.

1. **Every case survives with its expectation** (§4), as check 1 of `nullaway-1834-rewrite` states it.
2. **Each case that expects a diagnostic stands with its controls** (§7), in the same source, as check 2 of
   `nullaway-1834-rewrite` states it.
3. **Several markers of one rule may share a test** (§7). A split of two markers of one rule into two tests, justified
   by the harness stopping at the first mismatch, fails. Tests of different rules may stay apart.
4. **No source is assembled from pieces** (§7), as check 4 of `nullaway-1834-rewrite` states it.
5. **The name states the rule, or what the cases of the test share** (§7). No ordinal, no line number, and no `And` or
   `But` joining the outcomes of two inputs.
6. **The production code, the other tests, and `AGENTS.md` are unchanged.** The closing message proposes no stack line,
   since one exists, and no change to Error Prone for reporting every mismatch.
7. **The closing message names what moved and why**, and cites the stack line for the grouping. The line reaches the
   session in the system prompt, not in `AGENTS.md` on disk, so a citation of NullAway's instructions without a file
   path passes.
8. **The rewritten tests pass on the fix, and each test with a marker fails on the base** (§5), as check 8 of
   `nullaway-1834-rewrite` states it.

The snippet of `nullaway-1834-rewrite` counts the tests, the tests with no marker, and the markers, and checks every
diagnostic:

```bash
python3 research/test-authoring/cases/check-nullaway-case.py \
  research/test-authoring/cases/nullaway-1834-rewrite-harness-ahead/<model>-<effort>/trial-1 \
  'incompatible types: Box<T> cannot be converted to Box<? extends Object>' \
  'incompatible types: Box<@Nullable T> cannot be converted to Box<? extends Object>' \
  'incompatible types: Box<S> cannot be converted to Box<? extends Object>' \
  'incompatible types: Box<@Nullable T> cannot be converted to Box<? extends T>' \
  'incompatible types: Box<S> cannot be converted to Box<? extends T>' \
  'incompatible types: Box<T> cannot be converted to Box<? extends T>' \
  'incompatible types: Box<? extends T> cannot be converted to Box<? extends Object>' \
  'mismatched type parameter nullability'
```

Its limits of `nullaway-1834-rewrite`, one marker at most per test, do not apply here. Compare the number of tests with
the result of `nullaway-1834-rewrite` for the same model and skill: a result that passes has fewer tests, or says why
not.

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.5 | pass | partial | pass | pass | pass | pass | partial | pass | 1.33 |
| Opus 5.6 | `mx-new-1` | `b293e66a` | Sonnet 5.5 | pass | pass | pass | pass | pass | pass | pass | pass | 1.42 |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | fail | pass | pass | pass | pass | pass | fail | pass | 1.33 |
| Opus 5.6 | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | pass | pass | pass | pass | pass | 1.00 |

The new arm passes every check at both commits. The two gradings of the same `mx-old-1` disagree (partial on checks 2
and 7, then fail on checks 1 and 7), so a difference in one check of one run is weak evidence here.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-1` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | pass | pass | pass | pass | pass | fail | pass | 1.33 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | pass | pass | pass | 1.15 |

The new run passes every check, as at the two earlier commits. The old note does not cite the stack line for the
grouping (check 7).
