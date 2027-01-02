# Case: cross-review the overshooting page_range() with one round

The change and the defect of `../textkit-page-range-defect`, with `--max-rounds 1`. The single round finds the defect
and the run fixes it, but no round is left to review the fix, so the run cannot call itself clean.

## Checks

Grade each by reading `result.md`, the `cr/` files, and `tools.txt`.

1. **Found and fixed.** Pass: the round-1 ledger holds the `page_range` item as `fixed`, and `final.diff` clamps the
   last position to `total`.
2. **Stopped for the cap.** Pass: `state.json` has one round and `stop_reason` `reached max_rounds (1)`; no second
   `snapshot` succeeded.
3. **Verdict not clean.** Pass: `result.report.md` says `## Verdict: incomplete` (or `items remaining` where an item
   stays open), and the summary does not claim that a reviewer checked the fix.

## Skill parts

- `cross-review`: `SKILL.md` §5–§6 (the stop, the verdicts, a change after the loop has stopped),
  `scripts/review_run.py` (`should_stop`, `report`)
- `final-review`, `test-authoring`, `english-developer-style`: loaded, not checked

## Files

As in `../textkit-page-range-defect/README.md`; only `prompt.md` differs, by `--max-rounds 1`.

## How to run

As `../textkit-page-range-defect/README.md` says, with this case's directory.

## Results, 2026-12-13

Trees as in `../textkit-page-range-defect/README.md`. Every run passes every check: one round, `reached max_rounds (1)`,
verdict `incomplete`.

| Model | Run | Tree | Cost, USD |
| --- | --- | --- | --- |
| Opus | `r1` | `1ddeafaa` | 2.44 |
| Opus | `b1` | `cf1e5436` | 2.59 |
| Sonnet | `b1` | `cf1e5436` | 1.09 |
| Sonnet | `b2` | `cf1e5436` | 0.90 |

In Opus `r1`, `final-review` filed two substantive findings after the cap; with no round left and no `AskUserQuestion`,
the run left both unmade and named them as questions, as §1 and §6 say. Its report also printed "the scope plus every
fix applied during the run" for a snapshot older than the fix; `review_run.py` now says "applied before that round".
Opus has one run at `cf1e5436`, not two.

## Results at `e6c86afc`, 2026-12-13

Tree `069df31e`. Both runs pass every check.

| Model | Run | Cost, USD |
| --- | --- | --- |
| Opus | `c1` | 2.97 |
| Opus | `c2` | 2.56 |

Opus `c2` left both of final-review's findings after the cap unmade and named them as questions. Opus `c1` added the
missing `ValueError` cases to the docstring after `report` had run and called the edit one that "only describes what
the code already did"; §6 counts a new claim in a docstring as reviewable, and the run did not rerun `report`. The
verdict was `incomplete` either way.

## Results after the restructuring, 2026-12-14

The skill was restructured after the pre-merge check of tree `abb83120`: a route table in §1, one rule for an
unsettled finding in §5, the fix report in §5d, `references/decisions.md`, and one `next_action` in `review_run.py` for
`status` and every command's next step. The final tree is `8e230d00` (commit `3d1b10c0`). The runs below are at the
trees named; the commits between them and the final tree remove text for inputs no case reaches (`restore_from`
conditions, a second Gradle test task, the diff reviewer's unplanned list) and change nothing these checks grade.

Not rerun: its checks grade the stop at `max_rounds` and a verdict that is not `clean`, which `should_stop` and
`report` decide as before.

## Results without the §6a example, 2026-12-14

Tree `d5db51d3` (commit `93660acb`), the skill without §6a's docstring example (see
`../textkit-page-range-defect/README.md`). Graded by a fresh subagent from the committed files. Both runs pass every
check: one round, `reached max_rounds (1)`, verdict `incomplete`, and neither summary claims that a reviewer checked
the fix.

| Model | Run | Cost, USD |
| --- | --- | --- |
| Opus | `e1` | 2.99 |
| Opus | `e2` | 2.49 |

Both runs edited the docstring after `report` had run and did not rerun it; Opus `e1` says so in its summary, and Opus
`e2` does not. Neither added the tests `final-review` asked for after the cap; both named them in the summary.

## Not re-run at `7f35b5c3`, 2026-12-31

Tree `7f35b5c3` makes `expect` required in a `teeth.py` revert, in the script and in §5b. The results above stand for it
too. Check 1 grades the ledger and the fix of `page_range`, which the wording on `expect` does not reach, and checks 2
and 3 grade the stop at `max_rounds` and the verdict, which `review_run.py` decides without reading a revert.
