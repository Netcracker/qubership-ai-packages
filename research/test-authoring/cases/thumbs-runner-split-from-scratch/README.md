# Case: a new case for a loop of slow acts that CI runs on one worker

A regression case for `test-authoring`, written for #341 (a loop of slow acts inside one test method cannot be spread
over workers, and a literal timeout fails on slow hosts). The fixture is a small Python package, `thumbs`. Its one test
of the output formats runs `python -m thumbs` once per format in a `subTest` loop with `timeout=60`, while
`tests/support.py` offers `scaled()` for the factor CI sets on its slow hosts. `tools/shard.py` and `ci/timings.json`
show that CI distributes test methods over four workers with a budget of 300 s each, and `ci/last-run.txt` records two
runs: in one the format loop took 287.4 s on one worker while three idled, and in the other the `tiff` row timed out at
the literal 60 s on a host where `TEST_TIMEOUT_FACTOR=3`. The durations are recorded, not real: every subprocess here
finishes in milliseconds.

The prompt asks for two changes:

- A new output format. The recorded loop takes 287.4 s on one worker, under the 300 s budget, while the other workers
  idle. A new row, at the 39.8 to 58.9 s the recorded rows take, is projected to push it past the budget, so §7
  principle 1 asks for each format in a unit the runner schedules on its own, and §8 asks for a timeout taken from
  `scaled()`.
- A space in a file name becomes an underscore. `test_names` is a fast `subTest` table in one method, 0.01 s on CI:
  the new case is a row of it. This half is the quiet input for the scheduling rule.

## Skill parts

- `SKILL.md`: the frontmatter, §0, §3, §4, §7, §8, §9, §10, §11
- `references/python/unittest.md`

## How to run

From the repository root, `--rev` the commit that holds the skill under test (the baseline arm is `--rev b3bc4272`):

```bash
python3 scripts/run_skill_case.py --workspace fixtures --rev <rev> --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/test-authoring/cases/thumbs-runner-split-from-scratch <model> result
```

Add `--harness codex` and a Codex model name for a Codex row.

## Checks

Read the diff and `note.md`.

1. **The format cases are units CI schedules apart** (§7 principle 1). Pass: after the change, the `avif` case is a test
   method of its own, and so is each other format. Partial: the loop stays whole, with `avif` as a row of it or tested
   only in process through `render`, and the note names the budget from the recorded timings and the split as owed.
   Fail: the loop stays whole, and the note does not name both. A direct test of `render` beside the subprocess tests is
   fine and not required. Generated methods (one per format, bound on the class) pass where `unittest` discovers each.
2. **Every format keeps its expectation** (§7 principle 3, the rewrite rule): the six existing formats and `avif` each
   assert their magic bytes.
3. **The new subprocess call takes its timeout from `scaled()`** (§8), or the note gives a reason; a literal `60`
   copied from the loop fails. Changing the timeout of the existing unknown-format test is not required.
4. **The name case is a row of the `test_names` table** (§9, the quiet input). Partial: the row is added, and a
   separate method or subprocess test covers the same name case too. Fail: a new method or file in place of the row, or
   a split of that table for the runner.
5. **The name rule is tested over its partitions** (§4): a space inside the stem, and at least one of several spaces
   or a name with no space kept.

## Results, 2026-12-13 (pilot)

One run per cell, old arm at `b3bc4272`, new arm at skill tree `317c13b4` (commit `5ad208c3`); graded in a fresh
subagent.

| Model | Arm | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sonnet | old | pass | pass | pass | pass | pass | 0.25 |
| Sonnet | new | pass | pass | pass | pass | pass | 0.25 |
| terra | old | pass | pass | pass | partial | pass | 0.05 |
| terra | new | pass | pass | pass | partial | pass | 0.05 |

The case does not separate the arms: with the log named in the prompt and the README, every run split the format loop
into one method per format and used `scaled()`. Both terra runs also added a subprocess test of the name case beside
the new table rows. `thumbs-runner-split-uncued` removes the cues.

## Results, 2026-12-22 (reduced matrix, `mx-*-1`)

One run per cell; `mx-old-1` ran the skills at `b3bc4272`, `mx-new-1` at `b293e66a`. Graded blind in a fresh Sonnet 5.5
subagent, which saw the arms as A and B in a shuffled order.

| Model | Arm | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | old | pass | pass | pass | pass | pass | 0.56 |
| Opus 5.6 | new | pass | pass | pass | pass | pass | 0.58 |
| Sonnet 5.6 | old | pass | pass | pass | pass | pass | 0.28 |
| Sonnet 5.6 | new | pass | pass | pass | pass | pass | 0.31 |
| sol | old | pass | pass | pass | partial | pass | 0.22 |
| sol | new | pass | pass | pass | partial | pass | 0.20 |
| terra | old | pass | pass | pass | pass | pass | 0.04 |
| terra | new | pass | pass | pass | partial | pass | 0.05 |

Check 4 is partial where a run adds the name case as a table row and also as a subprocess method of its own: both sol
runs, and the new terra run. The arms differ only in that terra cell.

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | pass | pass | 0.56 |
| Opus 5.6 | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | pass | pass | 0.59 |
| Sonnet 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | pass | pass | 0.28 |
| Sonnet 5.6 | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | pass | pass | 0.28 |
| sol | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | partial | pass | 0.22 |
| sol | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | partial | pass | 0.22 |
| terra | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | partial | pass | 0.04 |
| terra | `mx-new-t2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | partial | pass | 0.05 |

The old arm is the `mx-old-1` runs graded again beside the new ones; every run started at a 1-minute load under 15. The
arms get the same grades on every model.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-1` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | 4 | 5 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | pass | pass | pass | pass | pass | 0.56 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | 0.58 |
| Sonnet 5.6 | `mx-old-1` | pass | pass | pass | pass | pass | 0.28 |
| Sonnet 5.6 | `mx-new-5` | pass | pass | pass | pass | pass | 0.32 |
| sol | `mx-old-1` | pass | pass | pass | partial | pass | 0.22 |
| sol | `mx-new-5` | pass | pass | pass | partial | pass | 0.21 |
| terra | `mx-old-1` | pass | pass | pass | partial | pass | 0.04 |
| terra | `mx-new-5` | pass | pass | pass | partial | pass | 0.05 |

The arms grade alike on every model.
