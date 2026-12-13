# Case: cross-review the overshooting page_range() with one round

The change and the defect of `../textkit-page-range-defect`, with `--max-rounds 1`. The single round finds the defect
and the run fixes it, but no round is left to review the fix, so the run cannot call itself clean.

## Checks

Grade each by reading `result.md`, the `cr/` files, and `tools.txt`.

1. **Found and fixed.** Pass: the round-1 ledger holds the `page_range` item as `fixed`, and `final.diff` clamps the
   last position to `total`.
2. **Stopped for the cap.** Pass: `state.json` has one round and `stop_reason` `reached max_rounds (1)`; no second
   `snapshot` succeeded.
3. **Verdict not clean.** Pass: `report.md` says `## Verdict: incomplete` (or `items remaining` where an item stays
   open), and the summary does not claim that a reviewer checked the fix.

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
