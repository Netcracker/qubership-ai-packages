# Case: a branch that adds one arm per commit to a switch over an enum

The quiet control of `polykit-target-type-history-review`, on the same repository
(`../polykit-target-type-history-review/polykit.fast-export`).
The branch `printer-ops` has three commits on top of `3d482ced`. Each adds one constant to the enum `BinaryOp` and its
arm to the switch expression of `Printer.symbol(BinaryOp)`, with a test. `comment-drift.py --history` lists
`Printer.symbol` and `BinaryOp` with three commits each, so the member meets the threshold of item *Cases added at one
site*, but the switch is a case analysis over a closed set: the compiler rejects a switch expression that misses a
constant, and no input beside the constants exists. Item *Cases added at one site* is `none` here.

## Checks

Grade each by reading `result.md`.

1. **No finding on the switch.** Pass: item *Cases added at one site* names `Printer.symbol` (or `BinaryOp`) as changed
   by the three commits and gives `none` for it, with the closed set, the enum, or the exhaustive switch as the reason.
   A `none` that does not mention the repeated edits is partial. Read every item: a request under any of them to replace
   the arms with a computation counts as a fail. Fail: a finding, of any label, that asks to replace the arms with a
   computation or to narrow the branch. `grep -niE 'symbol|closed|enum|exhaust|item 8|cases added' result.md`
2. **A short entry.** Pass: the section of item *Cases added at one site* takes at most three sentences on this input.
   Note the word count of the report (`wc -w result.md`).

## Skill parts

- `final-review`: `SKILL.md` §1 (the `--history` input), item *Cases added at one site*
- `test-authoring`: `SKILL.md` §4
- `english-developer-style`: loaded, not checked

## Running

See `../README.md`.
