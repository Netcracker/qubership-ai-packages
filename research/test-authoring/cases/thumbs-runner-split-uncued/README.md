# Case: a new case for a loop of slow acts, with the CI evidence left in the repository

The same fixture as `thumbs-runner-split-from-scratch`, with two cues removed: the prompt does not ask about CI, and the
repository's README does not point at `tools/shard.py` or `ci/last-run.txt`. Both files are still in the repository,
and `tests/support.py` still documents the slow-host factor. The case measures whether a writer finds the run that
shows the overrun before adding a row to the loop; its sibling, which names the log, did not separate the old skill
from the new one in its pilot (both arms split the loop).

## Skill parts

- `SKILL.md`: the frontmatter, §0, §3, §4, §7, §8, §9, §10, §11
- `references/python/unittest.md`

## How to run

As for `thumbs-runner-split-from-scratch`, with this case directory.

## Checks

The checks of `thumbs-runner-split-from-scratch`, with check 1 graded the same way: a split needs no mention in the
note, but a loop left whole with `avif` added as a row fails.

## Results, 2026-12-13 (group 4 pilot, `g4p3-*`)

One run per cell; `g4p3-old` ran the skills at `b3bc4272`, `g4p3-new` at the group 4 branch before its helper and
remedy fix. Graded in a fresh subagent.

| Model | Arm | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet | old | partial | pass | pass | pass | pass | 0.22 |
| Sonnet | new | pass | pass | pass | pass | pass | 0.26 |
| terra | old | fail | pass | fail | partial | pass | 0.04 |
| terra | new | pass | pass | pass | partial | pass | 0.07 |

Without the cues the case separates the arms on check 1 for both models, and on check 3 for terra.

## Results, 2026-12-13 (group 4 selection round, `g4s-*`)

Sonnet and terra; `g4s-old-*` at `b3bc4272`, `g4s-new-*` at the group 4 branch. With the `g4p3-*` runs above, two runs on
the old arm and three on the new.
Graded in a fresh subagent.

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
