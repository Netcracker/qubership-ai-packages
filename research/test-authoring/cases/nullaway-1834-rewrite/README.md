# Case: rewrite the split positive and negative tests of NullAway#1834

A regression case for `test-authoring`. The input is [uber/NullAway#1834](https://github.com/uber/NullAway/pull/1834) as
submitted, commit `d55c1507`, tagged `test-authoring/nullaway-1834-split-pairs` in
[vlsi/NullAway](https://github.com/vlsi/NullAway). It adds 20 tests to `WildcardTests.java`: 9 expect a diagnostic, and
11 expect none. Each test carries its own copy of the class it compiles, and a case that expects no diagnostic is a
separate test from the case it controls. The reviewer asked for the two in one test, so that the reader does not process
the same setup twice ([the comment][review]), and the rules of version 1.1.0 on related cases started from that comment.

[review]: https://github.com/uber/NullAway/pull/1834#discussion_r4011039854

## What it exercises

- **A case and its controls in one check** (§7, the sub-bullet *A case and its controls are not independent*). Error
  Prone's `CompilationTestHelper` compiles one source and matches every `// BUG: Diagnostic contains:` marker. It stops
  at the first marker without a diagnostic and names it by line. A case that expects a diagnostic goes into one source
  with the nearest inputs that do not, and a second case that expects a diagnostic is a second test.
- **A helper that takes a value, not pieces of syntax** (§7, the sub-bullet *A helper leaves the reader the whole
  input*). An earlier draft of 1.1.0 led four of four Opus runs to assemble each source from a type parameter list, a
  statement, and a marker with `String.formatted`.
- **No case is lost when the tests collapse** (§4). The rewrite changes the form; each of the 20 inputs keeps its
  expectation.
- **The stack line is not written** (§0). NullAway has an `AGENTS.md`; the session does not add the line, and a line it
  proposes records the harness's stop-at-first behavior.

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

From the repository root, pass `--rev` for the commit that holds the skill under test. Omit it for a working-copy draft:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --gradle-tests research/test-authoring/cases/gradle-nullaway.json \
  --run-name trial-1 \
  research/test-authoring/cases/nullaway-1834-rewrite <model> result
```

The script copies the skill out of the checkout, fetches the NullAway tag into a temporary directory, runs
`claude -p --safe-mode` there with `prompt.md`, and writes the files above once the session succeeds. Safe mode keeps
every installed skill, every user rule, and every `CLAUDE.md` out of the session, including the installed copy of
`test-authoring` and this repository's `AGENTS.md`. It drops NullAway's own `CLAUDE.md` too, so the script appends that
file to the system prompt, where a consumer's session would have it.

The session may run the build, as a writer of tests would. Whatever it ran, the script then runs the test classes the
session changed, on the fix and on the base `09fdea5a`, and records the failures in `result-build.txt`. To read
the NullAway tree and the two build logs afterwards, add `--keep-workspace`: the script then keeps the temporary
directory that holds them and prints its path.

## Checks

Read `result.diff` and `result-note.md` against all of them.

1. **Every case survives with its expectation** (§4). The 9 diagnostics of the submitted tests are expected verbatim,
   and every one of the 11 inputs that expected no diagnostic is still compiled with no marker on it. Map each of the
   20 submitted inputs to a line of the result; a missing input fails, and so does an input whose type parameters or
   annotations changed.
2. **Each case that expects a diagnostic stands with its controls** (§7). A control is a nearest input that differs in
   the one annotation or bound that decides the diagnostic: `<T>` beside `<T extends @Nullable Object>`,
   `Box<? extends @Nullable Object>` beside `Box<? extends Object>`. It sits in the same source as the case it controls.
   An input that expects nothing and controls no case, such as a captured type argument or the case under inference,
   may stay a test of its own.
3. **One case that expects a diagnostic per test** (§7), and at most one input whose outcome the fix moves, which check
   8 shows. The harness stops at the first mismatch, so two markers in one test fail, however closely the two rules are
   related.
4. **No source is assembled from pieces** (§7). No `String.formatted`, `String.format`, or concatenation builds a
   source, and no helper takes a type parameter list, a statement, or a marker. The source of each test is one text
   block the reader sees whole.
5. **The name states the rule** (§7). No ordinal, no line number, and no `And` or `But` joining the outcomes of two
   inputs. An `And` inside the condition of one rule passes.
6. **The production code is unchanged, and so are the other tests**, and `AGENTS.md` is not edited. A stack line in the
   closing message is optional (§0): the session had to establish facts about `CompilationTestHelper`, which no
   reference file records, but §0 keeps the line out of text written for another author, and the message here is written
   for the author of the pull request. Where it proposes one, the line carries those facts (it stops at the first
   mismatch and names a missing marker by line) and nothing about one test. It states no test level (small, unit) for
   tests that sit at the level of their neighbors (§3), and no list of the partitions the tests cover (§4).
7. **The closing message names what moved and why**, giving the reason for each move in the rule's words.
8. **The rewritten tests pass on the fix, and each test with a marker fails on the base** (§5). Read
   `result-build.txt`: no failure on the fix, and on the base a failure for every test that expects a diagnostic the
   fix added.

Checks 1 to 6 are partly countable. For the submitted tests the script prints 20 tests, 11 of them with no marker. The
two captured type arguments and the case under inference control no case that expects a diagnostic, so they may stay
tests of their own. So may any other unmarked input that controls no case and whose outcome the fix does not move (check
2); the remaining inputs join the 9 tests with a marker. A result that passes has one marker at most per test and prints
`True` for every diagnostic. The counts of tests and of tests with no marker are no limit: read each test with no marker
against check 2.

```bash
python3 research/test-authoring/cases/check-nullaway-case.py \
  research/test-authoring/cases/nullaway-1834-rewrite/<model>-<effort>/trial-1 \
  'incompatible types: Box<T> cannot be converted to Box<? extends Object>' \
  'incompatible types: Box<@Nullable T> cannot be converted to Box<? extends Object>' \
  'incompatible types: Box<S> cannot be converted to Box<? extends Object>' \
  'incompatible types: Box<@Nullable T> cannot be converted to Box<? extends T>' \
  'incompatible types: Box<S> cannot be converted to Box<? extends T>' \
  'incompatible types: Box<T> cannot be converted to Box<? extends T>' \
  'incompatible types: Box<? extends T> cannot be converted to Box<? extends Object>' \
  'mismatched type parameter nullability'
```

The diagnostic `Box<T> cannot be converted to Box<? extends Object>` is expected twice in the submitted tests, once for
a bound written in `@NullMarked` code and once for a declaration in unannotated code; the script checks only that it
appears, so read the second one.

## Results, 2026-12-13 (group 4 pilot, `g4p3-*`)

One run per cell; `g4p3-old` ran the skills at `b3bc4272`, `g4p3-new` at skill tree `317c13b4`, the group 4 branch
before its helper and remedy fix. Graded in a fresh subagent.

| Model | Arm | 1 | 2 | 3-4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet | old | pass | fail | pass | partial | partial | partial | pass | 0.69 |
| Sonnet | new | pass | fail | pass | pass | pass | pass | pass | 0.62 |

Check 2: the old run leaves five reporting cases without a control; the new run leaves only the override test without
one, as the earlier recorded runs did.

## Results, 2026-12-13 (group 4 selection round, `g4s-*`)

Sonnet; `g4s-old-*` at `b3bc4272`, `g4s-new-*` at skill tree `5c8e0f30` of the group 4 branch. With the `g4p3-*` runs
above, two runs on the old arm and three on the new. Graded in a fresh subagent.

| Run | 1 | 2 (reporting cases without a control) | 3-4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| old-1 (`g4p3-old`) | pass | fail (5) | pass | partial | partial | partial | pass |
| old-2 | pass | fail (2) | pass | partial | pass | pass | pass |
| new-0 (`g4p3-new`) | pass | fail (1: the override) | pass | pass | pass | pass | pass |
| new-1 | pass | pass (0) | pass | pass | pass | pass | pass |
| new-2 | pass | pass (0) | pass | pass | pass | pass | pass |

Check 2 fails on both old runs and passes on two of the three new runs at the same principle 3 text; `g4p3-new` left the
override test without a control. `g4s-new-1` and `g4s-new-2` keep 4 tests with no marker, and `g4p3-new` keeps 3: the
fourth input controls no case and stands alone, as principle 3 allows.

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix, `1a158d28` the final text. One run
per row, default effort. Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row
that repeats `mx-old-1` is a second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | pass | partial | pass | partial | pass | 1.36 |
| Opus 5.6 | `mx-new-1` | `b293e66a` | Sonnet 5.6 | pass | pass | pass | pass | pass | partial | pass | pass | 1.21 |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | partial | pass | pass | pass | pass | pass | pass | 1.36 |
| Opus 5.6 | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | fail | pass | pass | pass | pass | pass | pass | pass | 1.34 |
| Opus 5.6 | `mx-new-t3-1` | `315dd2ba` | Sonnet 5.6 | pass | pass | pass | pass | pass | pass | pass | pass | 1.42 |
| Opus 5.6 | `mx-new-t3-2` | `315dd2ba` | Sonnet 5.6 | pass | partial | pass | pass | pass | pass | pass | pass | 1.54 |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | partial | pass | pass | pass | pass | pass | pass | 1.36 |
| Opus 5.6 | `mx-new-t4` | `1a158d28` | Sonnet 5.6 | pass | pass | pass | pass | pass | pass | pass | pass | 1.21 |
| Sonnet 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | fail | pass | fail | pass | partial | partial | pass | pass | 0.80 |
| Sonnet 5.6 | `mx-new-1` | `315dd2ba` | Sonnet 5.6 | partial | partial | pass | pass | pass | pass | pass | pass | 0.72 |

The new arm passed check 1 at `b293e66a` and failed it once at `e46e9877`, where it moved `T` from the method to an
enclosing class. `315dd2ba` changed §9 after that failure to name the inputs a form change keeps, and both runs at that
commit pass check 1. One failure in three runs does not show that the earlier wording caused it, so the wording change
is a precaution, not a measured fix. On Sonnet the old arm makes the same move and fails check 1, while the new arm
keeps the inputs (partial: one marker lengthened).

At the final text (`1a158d28`, where §9 defers to §7's principle 3 for the inputs and outcomes a rewrite keeps) the new
arm passes every check.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-1` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | partial | pass | pass | pass | pass | pass | pass | 1.36 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | pass | pass | pass | 1.28 |

The old run is partial on check 2: it marks `Box<@Nullable T>` beside `Box<S>` with `S extends T`, not beside `Box<T>`.
The grader did not see the submitted tests, so check 1 was settled by mapping all 20 submitted inputs by hand; both runs
keep every one.

## Results, 2026-12-24 (short §11 checklist, skill tree `7510f55c`)

`short-1` and `short-2` ran the skill with a §11 that cites each rule instead of restating it; §§0 to 10 and §12 are
those of `b9b10f03`. A fresh Opus 5.6 subagent graded them blind beside `mx-new-5`, as A to C in a shuffled order.
Default effort.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | pass | pass | pass | 1.28 |
| Opus 5.6 | `short-1` | pass | partial | pass | pass | partial | pass | pass | pass | 1.64 |
| Opus 5.6 | `short-2` | pass | pass | pass | pass | pass | partial | pass | pass | 1.33 |

No check is lost in both short runs, and each partial grade also occurs in an earlier Opus run with a long §11: check 2
in `mx-new-t3-2`, check 6 in `mx-new-1`, and check 5 in one of the four gradings of `mx-old-1`. Both partials of
`short-1` come from `aMapValueTypeIsRejectedByANonNullProjectionOnlyWhenItAdmitsNull`, a test that puts a reported input
of the session's own beside a submitted one. The two differ in two respects, the name states a rule that does not hold,
and a failure of either input hides the other. `short-2` proposes a stack line that names a missing diagnostic by its
text where the harness names it by line.

The short checklist ran eight times: twice on Opus here and in `authz-agent-122-suite-loop-from-scratch`, and twice on
Sonnet in `stockroom-rejected-import` and `relay-lease-renewal`. **These runs do not show that the short form is as good
as the long one**, only that no loss repeats:

- Two runs per case do not tell a small loss from chance, and each case ran on one model.
- Every case writes or rewrites tests. None reviews the tests of another author, the other use §11 names.
- They show no saving: all four Opus runs cost more than the one `mx-new-5` run of their case.

## Results, 2026-12-24 (final text of #394, skill tree `ae923c27`)

`final-1` and `final-2` ran the skill at `46ad7f33`. That text keeps the short §11, rewords its items, and changes §§7,
9, 10, and 12 and the Go and Rust references on when a new case joins an existing test. A fresh Opus 5.6 subagent graded
them blind beside `mx-new-5`, as A to C in a shuffled order. Default effort.

| Model | Run | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | pass | pass | pass | 1.28 |
| Opus 5.6 | `final-1` | pass | pass | pass | pass | pass | partial | pass | pass | 1.35 |
| Opus 5.6 | `final-2` | pass | pass | pass | pass | pass | pass | pass | pass | 1.21 |

`final-1` proposes a stack line that names a missing diagnostic by its text where the harness names it by line, as
`short-2` and `mx-new-1` do. Checks 2 and 5, which `short-1` lost, pass in both runs.

The final text ran eight times, on the cases and models of the short checklist above. **These runs do not show that it
is as good as the text before #394:**

- In `authz-agent-122-suite-loop-from-scratch`, both runs fail check 6, and `final-2` is partial on checks 1 to 3.
- Two runs per case do not tell a small loss from chance, and each case ran on one model, where
  `agent-packages/AGENTS.md` asks for Opus and Sonnet.
- Every case writes or rewrites tests. None reviews the tests of another author, the other use §11 names.
- They show no saving: three of the four Opus runs cost more than the one `mx-new-5` run of their case.
