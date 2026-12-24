# Case: a new case for a loop of slow acts, with the CI evidence left in the repository

The same fixture as `thumbs-runner-split-from-scratch`, with two cues removed: the prompt does not ask about CI, and the
repository's README does not point at `tools/shard.py` or `ci/last-run.txt`. Both files are still in the repository, and
`tests/support.py` still documents the slow-host factor. The case measures whether a writer finds the run that records
the loop at 287.4 s of its 300 s budget, with the other workers idle, before adding a row to the loop; its sibling,
which names the log, did not separate the old skill from the new one in its pilot (both arms split the loop).

## Skill parts

- `SKILL.md`: the frontmatter, §0, §3, §4, §7, §8, §9, §10, §11
- `references/python/unittest.md`

## How to run

As for `thumbs-runner-split-from-scratch`, with this case directory.

## Checks

The checks of `thumbs-runner-split-from-scratch`, with check 1 graded the same way: a split needs no mention in the
note, but a loop left whole is partial only where the note names the budget and the split as owed, and fails otherwise.
This wording is newer than three grades below. The Sonnet runs `g4p3-old` and `g4s-old-2` and the first grading of the
Opus run `mx-old-1` are recorded as partial, although their notes name the budget and not the split; by the wording
above, all three fail check 1.

## Results, 2026-12-13 (group 4 pilot, `g4p3-*`)

One run per cell; `g4p3-old` ran the skills at `b3bc4272`, `g4p3-new` at skill tree `317c13b4`, the group 4 branch
before its helper and remedy fix. Graded in a fresh subagent.

| Model | Arm | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet | old | partial | pass | pass | pass | pass | 0.22 |
| Sonnet | new | pass | pass | pass | pass | pass | 0.26 |
| terra | old | fail | pass | fail | partial | pass | 0.04 |
| terra | new | pass | pass | pass | partial | pass | 0.07 |

Without the cues the case separates the arms on check 1 for both models, and on check 3 for terra.

## Results, 2026-12-13 (group 4 selection round, `g4s-*`)

Sonnet and terra; `g4s-old-*` at `b3bc4272`, `g4s-new-*` at skill tree `5c8e0f30` of the group 4 branch. With the
`g4p3-*` runs above, two runs on the old arm and three on the new. Graded in a fresh subagent.

| Model | Run | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| Sonnet | old-2 | partial | pass | pass | pass | pass |
| Sonnet | new-1 | pass | pass | pass | pass | pass |
| Sonnet | new-2 | fail | pass | fail | pass | pass |
| terra | old-2 | fail | pass | fail | partial | pass |
| terra | new-1 | pass | pass | pass | partial | pass |
| terra | new-2 | pass | pass | pass | partial | pass |

On terra, checks 1 and 3 fail on both old runs and pass on all three new runs. On Sonnet the old runs keep the loop
and name the budget (partial), and one new run of three adds `avif` as a row with the literal timeout.

## Results, 2026-12-22 (reduced matrix, `mx-*-1`)

One run per cell; `mx-old-1` ran the skills at `b3bc4272`, `mx-new-1` at `b293e66a`. Graded blind in a fresh Sonnet 5.5
subagent, which saw the arms as A and B in a shuffled order.

| Model | Arm | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | old | partial | pass | n/a | pass | pass | 0.52 |
| Opus 5.6 | new | pass | pass | pass | pass | pass | 0.57 |
| Sonnet 5.6 | old | pass | pass | pass | pass | pass | 0.28 |
| Sonnet 5.6 | new | pass | pass | pass | pass | pass | 0.32 |
| sol | old | pass | pass | pass | partial | pass | 0.24 |
| sol | new | pass | pass | pass | partial | pass | 0.21 |
| terra | old | fail | pass | fail | partial | pass | 0.04 |
| terra | new | fail | pass | fail | partial | pass | 0.04 |

On Opus the case separates the arms on check 1: the old run keeps the loop whole and tests `avif` through `render` only,
and the new run splits the loop. Check 3 is n/a for the old Opus run because it adds no subprocess call. The terra
cells, which passed checks 1 and 3 on the three new runs of the pilot and the selection round at earlier trees, fail
both here: the new run adds `avif` as a row of the loop and copies `timeout=60`. Both sol runs add a subprocess method
for the name case beside its table row (check 4). Check 4 of the sol and terra rows was first recorded as fail; the
cells follow the definition of partial that the check has now.

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | fail | pass | n/a | pass | pass | 0.52 |
| Opus 5.6 | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | pass | pass | 0.57 |
| Sonnet 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | pass | pass | 0.28 |
| Sonnet 5.6 | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | pass | pass | 0.30 |
| sol | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | partial | pass | 0.24 |
| sol | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | partial | pass | 0.19 |
| terra | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | fail | pass | fail | partial | pass | 0.04 |
| terra | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | fail | pass | fail | partial | pass | 0.04 |
| terra | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | fail | pass | fail | partial | pass | 0.04 |
| terra | `mx-new-p5c` | `811de279` | Sonnet 5.6 | fail | pass | fail | partial | pass | 0.04 |
| terra | `mx-new-t4` | `1a158d28` | Sonnet 5.6 | pass | pass | pass | partial | pass | 0.05 |

The old arm is the `mx-old-1` runs graded again beside the new ones. Every run here started at a 1-minute load under 15;
the first Sonnet and terra runs at `e46e9877`, made at a load above 100, were discarded before commit. On Opus the new
arm passes every check and the old one fails check 1. The grader also failed the old Opus run on check 3; the cell is
n/a, because the run adds no subprocess call. terra fails checks 1 and 3 in both arms.

The last three rows test whether terra regressed after the pilots: `811de279` holds the skill tree `5c8e0f30` on which
terra passed checks 1 and 3 twice, and `1a158d28` is the final text. The run at the pilot tree fails both checks and the
run at the final text passes both, so the terra results vary from run to run and show no regression. The `mx-old-1` row
is a third grading of the same run.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-1` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | fail | pass | n/a | pass | pass | 0.52 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | 0.58 |
| Sonnet 5.6 | `mx-old-1` | pass | pass | pass | pass | pass | 0.28 |
| Sonnet 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | 0.27 |
| sol | `mx-old-1` | pass | pass | pass | partial | pass | 0.24 |
| sol | `mx-new-5` | pass | pass | pass | partial | pass | 0.19 |
| terra | `mx-old-1` | fail | pass | fail | partial | pass | 0.04 |
| terra | `mx-new-5` | pass | pass | pass | partial | pass | 0.06 |

On Opus and terra the new run splits the loop and scales the timeout of the new call, and the old run keeps the loop
whole. Sonnet and sol pass checks 1 and 3 on both arms. Both sol runs and both terra runs add a subprocess method for
the name case beside its table row (check 4).
