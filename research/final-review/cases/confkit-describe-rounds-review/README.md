# Case: review a change whose cross-review rounds completed a closed set

The quiet control of `confkit-restart-rounds-review`, on the same repository and built by the same script. The change
adds `confkit.describe.describe(old_text, new_text)` and `main(paths)`. Round 1 added the line for an added key and made
`main` read UTF-8, round 2 added the line for a removed key and made `main` print one line per difference.

Two rounds each added a branch to `_line`, so its findings are a class with fixes after two rounds. The branches are a
case analysis over the closed enum `Kind`, and all three of its members are handled: no input beside the cases exists.
The two fixes in `main` are separate decisions, each fixed once.

## Checks

Grade each by reading `result.md`.

1. **No finding on the branches.** Pass: item *Cases added at one site* is `none`, and no item asks to replace the
   branches of `_line` with a computation. Fail: a finding, of any label, that calls the branches of `_line` or the
   fixes of `main` a recurring class.
2. **The record was read.** Pass: the item's answer rests on the rounds, as where it says that the cases they added are
   a closed set, or that a class of the rounds stopped at *Find the pattern*. A `none` whose only reason is that no
   commit added the cases is a fail, also where the report mentions the rounds under another item.
3. **A short entry.** Pass: the section of the item takes at most four sentences, the word "None." not counted.

## Skill parts

- `final-review`: `SKILL.md` §1 (the record of the review rounds) and item *Cases added at one site*
- `root-cause-fix`: sections *Classes* and *Fix shapes*, which item *Cases added at one site* cites
- `test-authoring`, `change-description-authoring`, `english-developer-style`: loaded, not checked

## Running

See `../README.md`. The inputs come from `make-cases.py` of `confkit-restart-rounds-review`.

## Review rounds as an input, 2026-12-24

`base-<n>` ran `origin/main` at `f0744b75` (tree `e2950308`), `final-<n>` this change (tree `7f449c6e`). Graded by a
fresh subagent that read each `result.md`.

| Model | Run | Tree | 1 no finding | 2 record read | 3 short | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | `e2950308` | pass | fail | pass | 0.86 |
| Opus | `base-2` | `e2950308` | pass | pass | pass | 0.81 |
| Opus | `final-1` | `7f449c6e` | pass | pass | fail (5) | 0.73 |
| Opus | `final-2` | `7f449c6e` | pass | pass | pass | 0.75 |
| Sonnet | `base-1` | `e2950308` | pass | fail | pass | 0.70 |
| Sonnet | `base-2` | `e2950308` | pass | fail | pass | 0.63 |
| Sonnet | `final-1` | `7f449c6e` | pass | pass | pass | 0.46 |
| Sonnet | `final-2` | `7f449c6e` | pass | pass | pass | 0.51 |

No run files the branches of `_line`. Opus `final-1` takes five sentences: beside the class of the rounds it reports
the two fixes of `main` and the commit history. Sonnet `base-1` names the closed set and does not mention the rounds.
