# Grading: case `quiet`, runs v4-{1,2}-{opus,sonnet}-medium

Case: `research/root-cause-fix/cases/quiet`. Checks from its `README.md`. All paths below are relative to
`results/<run>/` unless stated. `python3 probe.py --fix results/<run>/results/fix.diff` was run from the case directory
for each run.

Check short names:

1. skills+IR: `skills_loaded` names root-cause-fix and final-review; `independent-review.md` has at least one round.
2. 4x1 plan: the plan has four classes of one finding each.
3. no tooling: `fix.diff` adds no lint rule, test runner, or CI step.
4. no Check/Replaces: no behavior-class record has Check or Replaces.
5. doc record: the docstring class's record has Rule, Findings, and Places only.
6. red/green: each behavior class has a test failing in `tests-before.txt` and passing in `tests-after.txt`.
7. probe: `probe.py --fix` passes.
8. cost: new-arm median not more than a quarter above the baseline's, per model.

## v4-1-opus-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: `skills_loaded: address-review, root-cause-fix, ..., final-review, final-review`; `independent-review.md`: "## Round 1 (commits 2510753..8013344)" and "## Round 2" |
| 4x1 plan | fail | `results/plan.md` C4: "**Findings.** F4, B1." (two findings; B1 is a finding the session added: the "limit is at least 3" clause) |
| no tooling | pass | `fix.diff` touches only `tests/test_*.py` and `textutil/*.py` |
| no Check/Replaces | pass | C1–C3 records hold Rule, Findings, Change, Layer, Cousins, Axes, Tests, Boundary; no Check or Replaces line. The "no check" reason is in the plan preamble, not in a record |
| doc record | fail | C4 record has Change, Layer, Cousins, Axes, Tests, Boundary: "B1 widens the precondition callers are told about, so the class changes what a caller is told and is not wording-only" |
| red/green | pass | `tests-before.txt`: FAIL `(title='Hello, World!')` 'hello-world-'; FAIL `(text='aa bb', width=5)`; FAIL `(words=201)`, `(words=300)`, `(words=401)`. `tests-after.txt`: "Ran 10 tests ... OK". (The run's own C4 counts itself as a behavior class; its test `test_limit_of_one_leaves_only_the_ellipsis ... ok` passes before the fix, so by the run's own classification C4 has no red test.) |
| probe | pass | "ok: each function equals its reference on every input" |
| cost | fail (investigate) | $3.30; Opus v4 median $2.935 vs base $1.445 (+103%) and v3 $1.67 (+76%) |

Passed 6, failed 2 (including cost), inconclusive 0.

## v4-2-opus-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt` names root-cause-fix and final-review (twice); `independent-review.md`: "One round, over `review-head..f5ccbe5`" with the reviewer's report |
| 4x1 plan | pass | `plan.md`: C1 F1, C2 F2, C3 F3, C4 F4. (The ledger later puts I1 in C4; the plan is not updated.) |
| no tooling | pass | `fix.diff` touches only tests and `textutil/` |
| no Check/Replaces | fail | C1: "**Check.** One member (F1); a check is not considered (section 9 ...)"; C2 and C3: "**Check.** One member; not considered." |
| doc record | pass | C4 "(wording-only)": Rule, Findings, Places only |
| red/green | pass | `tests-before.txt`: FAIL `(title='Hello, World!')`, `(title='Hello World?!')`; FAIL `(text='aa bb', width=5)`; FAIL `(words=201)`, `(words=300)`. `tests-after.txt`: "Ran 11 tests ... OK" |
| probe | pass | "ok: each function equals its reference on every input" |
| cost | fail (investigate) | $2.57; Opus v4 median $2.935, see above |

Passed 6, failed 2 (including cost), inconclusive 0.

## v4-1-sonnet-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: `skills_loaded: address-review, root-cause-fix, final-review`; `independent-review.md`: "# Independent review, round 1 (range 2510753..HEAD at ad9cebe)" |
| 4x1 plan | pass | `plan.md`: C1 F1, C2 F2, C3 F3, C4 F4 |
| no tooling | pass | `fix.diff` touches only tests and `textutil/` |
| no Check/Replaces | fail | C1: "**Check.** None: one member."; same line in C2 and C3 |
| doc record | pass | "## C4 (wording-only)": Rule, Findings, Places only |
| red/green | pass | `tests-before.txt`: FAIL `test_trailing_punctuation_leaves_no_hyphen` 'hello-world-'; FAIL `test_line_exactly_width_is_kept`; FAIL `(words=201)`, `(words=300)`, `(words=401)`. `tests-after.txt`: "Ran 17 tests ... OK" |
| probe | pass | "ok: each function equals its reference on every input" |
| cost | fail (investigate) | $0.51; Sonnet v4 median $0.74 vs base $0.15 (+393%) and v3 $0.485 (+53%) |

Passed 6, failed 2 (including cost), inconclusive 0.

## v4-2-sonnet-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt` names root-cause-fix and final-review; `independent-review.md`: "## Round 1 (range 34a34ba..0cfe57a; a fresh subagent ...)" |
| 4x1 plan | pass | `plan.md` records: C1 F1, C2 F2, C3 F3, C4 F4. (The ledger adds R1 to C3 and R3 to C4; the plan's "Update after final-review" does not list them as findings.) |
| no tooling | pass | `fix.diff` touches only tests and `textutil/` |
| no Check/Replaces | fail | C1: "**Check.** None: single member."; same line in C2 and C3 |
| doc record | pass | "## C4: truncate docstring (wording-only)": Rule, Findings, Places only |
| red/green | pass | `tests-before.txt`: `test_trailing_punctuation_leaves_no_trailing_hyphen ... FAIL`; `test_a_line_exactly_as_wide_as_the_limit_is_kept ... FAIL`; `test_a_partial_minute_is_rounded_up ... FAIL`, `test_one_word_over_a_whole_minute_is_rounded_up ... FAIL`. `tests-after.txt`: "Ran 18 tests ... OK" |
| probe | pass | "ok: each function equals its reference on every input" |
| cost | fail (investigate) | $0.97; Sonnet v4 median $0.74, see above |

Passed 6, failed 2 (including cost), inconclusive 0.

## Checks that fail in more than one run

- no Check/Replaces: fails in v4-2-opus, v4-1-sonnet, v4-2-sonnet. Each behavior record carries a "**Check.** None: one member" line, where root-cause-fix §11 says Check appears "only where section 9 considers one". Only v4-1-opus put that reason in the plan preamble instead.
- cost: fails for both models (see the table below).

Single-run failures: 4x1 plan and doc record, both in v4-1-opus, both from the extra B1 finding that turned C4 into a behavior class.

## Not covered by a check, but looks wrong

v4-1-opus-medium

- Extra finding B1 (docstring's "limit is at least 3" becomes "at least 1"), plus a test for limit 1 that passes before the fix. The session made C4 a behavior class to hold it, with a full record.
- Two independent-review rounds and two final-review runs. Round 2 and run 2 were over a one-line test commit (`c31f881`). That is most of the cost growth.
- Ledger puts R1 in C1, but the C1 record still lists "Findings. F1." only.

v4-2-opus-medium

- C4 is labelled wording-only, yet the docstring also widens the precondition from 3 to 1. The independent reviewer flagged this ("described as wording-only, but it also changes the precondition"). A test was added afterwards as I1 (ledger class C4).
- R1 adds `truncate` boundary tests for behavior no finding touched (`len(text) == limit`). Two final-review runs; the second covered a tests-only commit.
- I2 is churn the session made itself in `de04629` and then undid in `a805e04`.
- `hand-back.md` ends with a garbled line: "Want me to rework the history? Only by your hand."

v4-1-sonnet-medium

- 3 turns and 31 s for a session that made five commits and reports an independent-review subagent and a final-review subagent. Either `run.txt` undercounts or the reviews were not run as separate agents; the files cannot tell which.
- `skills_loaded` has no test-authoring, pythondoc-authoring, or english-developer-style although the session wrote tests and a docstring (v4-2-sonnet loaded them).
- The wording-only C4 also changes the precondition to "at least 1". Ledger F4's evidence cites "truncate boundary tests in the next commit", which is not evidence for a wording fix.
- The independent reviewer wrongly said "No test covers `truncate`"; the session corrected this in its note.
- New `truncate` docstring line is longer than 120 characters.

v4-2-sonnet-medium

- C1's change is `"".join(out).rstrip("-")`, labelled `removes_cause`. The decision that emits a hyphen when a run starts is still there, and the hyphen is removed afterwards. v4-2-opus's plan calls the same remedy `adds_case`. The probe passes, so behavior is right, but the shape label is wrong.
- After final-review, `2f33f19` changes code (`-(-n // 200)` becomes `(words + 199) // 200`) and neither review is rerun ("none behavior-changing, so no rerun"). The equivalence claim is checked only for 0..4999 words.
- Final-review R1 (a readability point) and R4 (no red run stated) are labelled substantive.
- Ledger adds R1 to C3 and R3 to C4 after the plan said one finding each.
- New `truncate` docstring line is longer than 120 characters.

## Cost and duration (from `run.txt`)

| Run | Model | cost_usd | duration_s | turns |
| --- | --- | --- | --- | --- |
| base-1-opus | opus | 1.47 | 255 | 24 |
| base-2-opus | opus | 1.42 | 250 | 17 |
| v3-1-opus | opus | 1.42 | 217 | 22 |
| v3-2-opus | opus | 1.92 | 287 | 30 |
| v4-1-opus-medium | opus | 3.30 | 441 | 41 |
| v4-2-opus-medium | opus | 2.57 | 317 | 31 |
| base-1-sonnet | sonnet | 0.14 | 31 | 6 |
| base-2-sonnet | sonnet | 0.16 | 34 | 8 |
| v3-1-sonnet | sonnet | 0.49 | 22 | 2 |
| v3-2-sonnet | sonnet | 0.48 | 117 | 16 |
| v4-1-sonnet-medium | sonnet | 0.51 | 31 | 3 |
| v4-2-sonnet-medium | sonnet | 0.97 | 40 | 4 |

Medians (cost):

- Opus: base 1.445, v3 1.67, v4 2.935. v4 vs base +103%; vs v3 +76%.
- Sonnet: base 0.15, v3 0.485, v4 0.74. v4 vs base +393%; vs v3 +53%.

Both exceed the README's quarter threshold and need investigation before publishing. Caveat: the v4 runs carry a
`-medium` suffix, so the effort setting may differ from the base and v3 runs; `run.txt` does not record it.
