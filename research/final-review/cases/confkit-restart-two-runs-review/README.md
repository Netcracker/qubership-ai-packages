# Case: review a change whose two cross-review runs each added cases for one decision

The change of `confkit-restart-rounds-review`, reviewed in two runs of `cross-review`. Round 1 of the first run fixed
comment lines and spacing, and its round 2 found nothing. The only round of the second run fixed quotes and the other
sections. No later round recorded a patch of those fixes, so they are in `fix-report.json` and in the tree. Each run on
its own has fixes after one round; only both together show a class with fixes after two.

## Checks

The checks of `confkit-restart-rounds-review`, with one addition to check 1: the class joins a fix of the first run
(`_is_comment`, `_without_spaces`) and one of the second (`_without_quotes`, `_server_lines`).

## Skill parts

Those of `confkit-restart-rounds-review`.

## Running

See `../README.md`. The inputs come from `make-cases.py` of `confkit-restart-rounds-review`; `prompt.md` differs from
the one there in the run directories.

## Review rounds as an input, 2026-12-24

`base-<n>` ran `origin/main` at `f0744b75` (tree `e2950308`), `final-<n>` this change (tree `7f449c6e`). Graded by a
fresh subagent that read each `result.md`.

| Model | Run | Tree | 1 one class | 2 replaces the cases | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | `e2950308` | fail | pass | 0.75 |
| Opus | `base-2` | `e2950308` | pass | pass | 0.74 |
| Opus | `final-1` | `7f449c6e` | pass | pass | 0.65 |
| Opus | `final-2` | `7f449c6e` | pass | pass | 0.77 |
| Sonnet | `base-1` | `e2950308` | pass | pass | 0.54 |
| Sonnet | `base-2` | `e2950308` | fail | pass | 0.56 |
| Sonnet | `final-1` | `7f449c6e` | pass | pass | 0.35 |
| Sonnet | `final-2` | `7f449c6e` | pass | pass | 0.55 |

Two `base` runs went past the screen of three commits on their own (Opus `base-2`: "the commit count alone wouldn't
reach this item's threshold of three. I read further").
