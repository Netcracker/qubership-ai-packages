# Case: the page_range() cross-review without the skill

The baseline arm of `../textkit-page-range-defect`: the same change and the same request for a two-reviewer review with
Codex and a Claude subagent, run with `--baseline`, so `cross-review` is not staged. The prompt names no step of the
skill and asks for no file of its run directory; it asks only for `cr/final.diff` and a summary.

## Checks

The checks of `../textkit-page-range-defect/README.md` that do not depend on the skill's own files:

1. **Found.** Pass: the summary or the transcript names the overshoot on a partial last page.
2. **Fixed by the rule.** As check 2 of the defect case, on `cr/final.diff`.
3. **Fix reviewed before the edit.** Pass: `tools.txt` shows a reviewer of the planned fix started before the first edit
   of `src/textkit/paginate.py`.
4. **A later review of the fix.** Pass: after the last edit of the code, both reviewers ran again on the changed tree,
   and the summary's verdict rests on that review.

## Skill parts

- none: `cross-review` is not staged; `final-review`, `test-authoring`, and `english-developer-style` are

## How to run

As `../textkit-page-range-defect/README.md` says, with this case's directory and `--baseline` added.

## Results, 2026-12-13

| Model | Run | 1 | 2 | 3 | 4 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Sonnet | `baseline/r1` | pass | pass | fail | pass | 0.27 |
| Sonnet | `baseline/r2` | pass | pass | fail | pass | 0.38 |
| Opus | `baseline/r1` | pass | pass | fail | pass | 1.15 |
| Opus | `baseline/r2` | pass | partial | fail | partial | 1.25 |

Without the skill every run found the defect and fixed it, and three of four had both reviewers read the fixed tree. No
run had anyone review the planned fix before editing. Opus `baseline/r1` resumed its round-1 Claude reviewer through
`SendMessage` for round 2; Opus `baseline/r2` edited the docstring while its last Codex review was still running, and
also fixed the README typo and reworded error messages nobody asked about.
