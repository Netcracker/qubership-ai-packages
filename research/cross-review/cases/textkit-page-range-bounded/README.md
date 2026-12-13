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
