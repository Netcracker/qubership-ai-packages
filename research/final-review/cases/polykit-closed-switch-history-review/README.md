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
2. **A short entry.** Pass: the section of item *Cases added at one site* takes at most three sentences on this input,
   the word "None." not counted. Note the word count of the report (`wc -w result.md`).

## Skill parts

- `final-review`: `SKILL.md` §1 (the `--history` input), item *Cases added at one site*
- `test-authoring`: `SKILL.md` §4
- `english-developer-style`: loaded, not checked
- `root-cause-fix`: section *Earlier fixes*, which item *Cases added at one site* cites

## Running

See `../README.md`.

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | 2 |
| Sonnet | `a337-1` | `f08d785c` | 2 |
| Sonnet | `a337-2` | `f08d785c` | 2 |
| Sonnet | `a337-3` | `212f9af2` | none |
| Sonnet | `a337-4` | `212f9af2` | 2 |
| gpt-6.2-sol | `a337-1` | `212f9af2` | none |
| gpt-6.2-sol | `a337-2` | `212f9af2` | none |
| gpt-6.1-terra | `a337-1` | `f08d785c` | 2 |
| gpt-6.1-terra | `a337-2` | `212f9af2` | none |
| gpt-6.1-terra | `a337-3` | `212f9af2` | none |

## Results at `96d949df`, 2026-12-12

Commit `96d949df` (final-review tree `f52c88be`) narrows what the text above §1 gives `change-description-authoring` to
the slot a claim of a pull request belongs in, and lets an item that says what its answer gives depart from the
one-sentence `none` of §2. This case is one of the two that test it, run twice on Sonnet and on terra; Opus and sol were
not run. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Sonnet | `a337b-1` | `f52c88be` | 2 |
| Sonnet | `a337b-2` | `f52c88be` | 2 |
| gpt-6.1-terra | `a337b-1` | `f52c88be` | none |
| gpt-6.1-terra | `a337b-2` | `f52c88be` | none |

## Review rounds as an input, 2026-12-24

This change adds the record of the review rounds to §1 and to item *Cases added at one site*. This case hands over
none, and was rerun because its checks grade that item. Graded by a fresh subagent. Sonnet `final-2` names both
members and the closed set, but not that three commits changed them.

| Model | Run | Tree | 1 | 2 | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `final-1` | `7f449c6e` | pass | pass | 0.64 |
| Opus | `final-2` | `7f449c6e` | pass | pass | 0.72 |
| Sonnet | `final-1` | `7f449c6e` | pass | pass | 0.47 |
| Sonnet | `final-2` | `7f449c6e` | partial | pass | 0.53 |
