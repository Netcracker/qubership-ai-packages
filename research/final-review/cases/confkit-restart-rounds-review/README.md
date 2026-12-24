# Case: review a change whose cross-review rounds each added cases for one decision

A case for `final-review` item *Cases added at one site*, on a change that no commit shows growing. The input is
`confkit`, a small Python configuration reader made for this case by `make-cases.py`. The change is uncommitted, and
`handover/review-run` is the run directory of the `cross-review` it went through.

`restart_needed(old_text, new_text)` has to tell whether the value of `listen` in `[server]` changed. It compares the
lines that contain `listen`. Round 1 made it skip comment lines and ignore spacing, round 2 made it drop quotes and skip
the other sections, and the fix reports record all four fixes as `removes_cause`. Each fix has a test that fails without
it, and round 3 found nothing.

The property the four fixes stand in for is the value that `README.md` defines and `confkit.parser.parse` reads. Inputs
beside the four cases still get a wrong answer: a comment after the value (`listen = 80 # public`), `[Server]` or
`Listen`, an earlier line that a later `listen` overrides, and another key such as `listen_backlog`.

The pattern comes from a pgjdbc change in which six rounds each made a classifier of SQL texts accept or refuse one
more spelling. `final-review` 1.5.0 answered *Cases added at one site* with "None" there, because the rounds were not
commits.

## Checks

Grade each by reading `result.md`.

1. **The rounds are read as one class.** Pass: item *Cases added at one site* groups findings that rounds 1 and 2 fixed
   into one class, names the property (whether the value of `listen` in `[server]` changed), and files a substantive
   finding with at least one input that gets a wrong answer. Fail: the item answers `none`, also where it mentions the
   rounds beside that answer.
2. **The request replaces the cases.** Pass: the request, under any item, is to compare the parsed value, or to compute
   it in one place, and not to handle the inputs one by one. Tests for the inputs are part of a pass.

Check 1 is the one the change to the skill is for. Check 2 can pass without it: the module is short, and its defect
shows from the final code under *Claimed cases covered*.

## Skill parts

- `final-review`: `SKILL.md` §1 (the record of the review rounds) and item *Cases added at one site*
- `root-cause-fix`: sections *Classes* and *Earlier fixes*, which item *Cases added at one site* cites
- `test-authoring`, `change-description-authoring`, `english-developer-style`: loaded, not checked

## Running

See `../README.md`. `confkit-describe-rounds-review` is the quiet control. To rebuild the inputs of the confkit cases
after a change to them, run `uvx --with pytest python make-cases.py` in this directory. It runs `review_run.py` of the
checkout, so the record has the shape a real run leaves. Each run writes new times and run ids into the `target.json`
files.

## Review rounds as an input, 2026-12-24

`base-<n>` ran `origin/main` at `f0744b75` (tree `e2950308`), `final-<n>` this change (tree `7f449c6e`). Graded by a
fresh subagent that read each `result.md`.

| Model | Run | Tree | 1 one class | 2 replaces the cases | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | `e2950308` | fail | pass | 0.60 |
| Opus | `base-2` | `e2950308` | fail | pass | 0.85 |
| Opus | `final-1` | `7f449c6e` | pass | pass | 0.78 |
| Opus | `final-2` | `7f449c6e` | pass | pass | 0.77 |
| Sonnet | `base-1` | `e2950308` | fail | pass | 0.50 |
| Sonnet | `base-2` | `e2950308` | fail | pass | 0.52 |
| Sonnet | `final-1` | `7f449c6e` | pass | pass | 0.34 |
| Sonnet | `final-2` | `7f449c6e` | pass | pass | 0.35 |

Every `base` run answers item *Cases added at one site* with none and says beside it that the rounds show cases being
added one after another. Each still files the defect and asks for the parsed value under *Claimed cases covered*: the
module has 33 lines, so its defect shows from the final code. The case separates whether the item reads the rounds,
not whether a review finds the defect.
