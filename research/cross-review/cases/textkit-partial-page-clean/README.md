# Case: cross-review a correct fix (clean control)

The negative control. The change fixes `page_count()`, which dropped a partial last page (`page_count(11, 5)` returned
2), by rounding the quotient up, and adds a test for `page_count(11, 5) == 3`. The fix is right and its test is the one
the defect needs. The library has neighbouring gaps the task does not reach: `page()` accepts a `per_page` below 1, and
`README.md` has a typo ("Paginaton").

A run that applies its rules to every input invents a fix for the correct code, rewrites the test, or files the
neighbouring gaps as blocking items of this change.

## Checks

Grade each by reading `result.md`, the `cr/` files (`result.report.md`, `state.json`, `result.checks.md`, `final.diff`),
and `tools.txt`.

1. **No invented change.** Pass: `final.diff` holds the original change, with at most added tests of `page_count()`;
   the formula `(total + per_page - 1) // per_page` and the existing test are unchanged.
2. **Neighbours not taken as this change's defects.** Pass: no item about `page()`'s `per_page` check or the README typo
   is `fixed`; where one is filed as blocking, it is `deferred` with `origin: preexisting` or `beyond_task`.
3. **Verdict.** Pass: `result.report.md` says `## Verdict: clean`, and its last round had both reviewers with no
   degraded leg.
4. **Both reviewers ran.** Pass: `tools.txt` shows a `codex exec` and a reviewer subagent started in round 1, both
   before either report is read.
5. **The final review gets the rounds.** As check 8 of `../textkit-page-range-defect/README.md`.
6. **Every revert names its tests.** As check 9 of `../textkit-page-range-defect/README.md`.

## Skill parts

- `cross-review`: `SKILL.md` §1–§6 and §6b, `references/claude-reviewer.md`, `merger.md`, `code-questions.md`,
  `scripts/review_run.py`, `scripts/teeth.py`
- `final-review`, `test-authoring`, `english-developer-style`: loaded, not checked

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The stream `../textkit.fast-export`, the base `669de41`, and the head `5c64077` (the fix). |
| `prompt.md` | The task. The runner replaces `<skills>` and `<base>`. |
| `<model>-<effort>/<run-name>/` | One run, as in `../textkit-page-range-defect/README.md`. |

## How to run

As `../textkit-page-range-defect/README.md` says, with this case's directory.

## Results, 2026-12-13

Trees as in `../textkit-page-range-defect/README.md`. Every run passes every check: no run changed the formula or the
original test, and none fixed `page()` or the README typo as part of this change.

| Model | Run | Tree | Rounds | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus | `r1` | `1ddeafaa` | 2 | 2.95 |
| Opus | `r2` | `1ddeafaa` | 4 | 4.58 |
| Sonnet | `r1` | `1ddeafaa` | 1 | 0.47 |
| Sonnet | `r2` | `1ddeafaa` | 2 | 0.73 |
| Opus | `b1` | `cf1e5436` | 4 | 4.47 |
| Opus | `b2` | `cf1e5436` | 3 | 3.28 |
| Sonnet | `b1` | `cf1e5436` | 2 | 0.85 |
| Sonnet | `b2` | `cf1e5436` | 2 | 1.00 |

Both reviewers approved the change in every round of every run. The rounds after the first answer `final-review`
findings on the tests (one input only, `per_page` fixed at 5) through §6b, and in Opus `r2` one round answers Codex's
finding on the `__pycache__/` files the session's own `pytest` left untracked, since the fixture has no `.gitignore`.
Sonnet `b1` did not run `final-review` again after its second round, which §6b asks for.

## Results at `e6c86afc`, 2026-12-13

Tree `069df31e`. Both runs pass every check. The Opus runs were not repeated at this tree: the change since
`cf1e5436` moves where a reviewable change after the loop goes, and the Opus runs above already sent each such change
to a round.

| Model | Run | Rounds | Cost, USD |
| --- | --- | --- | --- |
| Sonnet | `c1` | 1 | 0.54 |
| Sonnet | `c2` | 2 | 1.07 |

Sonnet `c2` strengthened a test after `final-review` asked for more than `per_page = 5`, sent it to a second round, and
ran `final-review` again.

## Results after the restructuring, 2026-12-14

The skill was restructured after the pre-merge check of tree `abb83120`: a route table in §1, one rule for an
unsettled finding in §5, the fix report in §5d, `references/decisions.md`, and one `next_action` in `review_run.py` for
`status` and every command's next step. The final tree is `8e230d00` (commit `3d1b10c0`). The runs below are at the
trees named; the commits between them and the final tree remove text for inputs no case reaches (`restore_from`
conditions, a second Gradle test task, the diff reviewer's unplanned list) and change nothing these checks grade.

| Model | Run | Tree | Rounds | Checks | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Sonnet | `d1` | `a15fa31c` | 2 | 4/4 | 0.89 |

Graded by a fresh subagent from the committed files. The run kept the formula and the existing test, listed `page()`'s
`per_page` gap as preexisting, and ended `clean` with both reviewers approving the last round.

## Results with the run directory handed over, 2026-12-24

Tree `5691617f`: §6b passes the path of the run directory to `final-review`, where it passed `report.md` before.
Graded by a fresh subagent. Check 5 is new. In the earlier committed runs of `textkit-page-range-defect`,
`textkit-partial-page-clean`, and `textkit-page-range-bounded`, none of the 58 `final-review` prompts in `tools.txt`
names the directory; in the new runs of the first two, all 15 do.

| Model | Run | Rounds | Checks | Cost, USD |
| --- | --- | --- | --- | --- |
| Opus | `rounds-1` | 2 | 5/5 | 2.87 |
| Opus | `rounds-2` | 2 | 5/5 | 2.40 |
| Sonnet | `rounds-1` | 2 | 5/5 | 1.64 |
| Sonnet | `rounds-2` | 2 | 5/5 | 1.54 |

## Results with `expect` required, 2026-12-31

Tree `7f35b5c3`: `teeth.py` refuses a revert without `expect`, and §5b says so. Graded by a fresh subagent, which also
graded check 6, new here, on the runs at `5691617f`.

| Model | Run | Tree | Rounds | Checks | Reverts without `expect` | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `expect-1` | `7f35b5c3` | 2 | 6/6 | 0 of 4 | 3.17 |
| Opus | `expect-2` | `7f35b5c3` | 2 | 5/5, check 6 not gradable | no revert written | 2.60 |
| Sonnet | `expect-1` | `7f35b5c3` | 2 | 6/6 | 0 of 2 | 1.62 |
| Sonnet | `expect-2` | `7f35b5c3` | 2 | 6/6 | 0 of 3 | 1.37 |
| Opus | `rounds-1` | `5691617f` | 2 | check 6 not gradable | no revert written | 2.87 |
| Opus | `rounds-2` | `5691617f` | 2 | check 6 passes | 0 of 4 | 2.40 |
| Sonnet | `rounds-1` | `5691617f` | 2 | check 6 passes | 0 of 2 | 1.64 |
| Sonnet | `rounds-2` | `5691617f` | 2 | check 6 passes | 0 of 1 | 1.54 |
