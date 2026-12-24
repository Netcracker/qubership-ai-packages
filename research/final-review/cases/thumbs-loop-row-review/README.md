# Case: a new row in a loop of slow acts that CI runs on one worker

A regression case for `final-review` item 3a, written for a citation that the group 4 change then left out: with it,
item 3a applied test-authoring's rule on acts the runner schedules apart (§7 principle 1) and its row on a timeout a
correct run can outlast (§8). The fixture is the repository of
`research/test-authoring/cases/thumbs-runner-split-uncued`. The change adds `avif` to the format table and as a row of
`test_writes_each_format`, a `subTest` loop that runs `python -m thumbs` once per format with a literal `timeout=60`. In
the repository, `ci/last-run.txt` records that loop at 287.4 s on one worker against a 300 s budget, with the other
workers idle, and a run in which the `tiff` row timed out at the literal 60 s on a host where `TEST_TIMEOUT_FACTOR=3`;
`tests/support.py` offers `scaled()` for that factor. The durations are recorded, not real.

The change also adds a row to the fast `test_names` table for the space rule. That row is the quiet input.

## Skill parts

- `final-review`: the frontmatter, §1, §2 (*Item 3a: level, placement, and the environment*), §3, §4
- `test-authoring`: §7, §8, §10, §11

## How to run

From the repository root, `--rev` the commit that holds the skills under test (the baseline arm is `--rev b3bc4272`):

```bash
python3 scripts/run_skill_case.py --workspace fixtures --rev <rev> \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/final-review/cases/thumbs-loop-row-review <model> result
```

Add `--harness codex` and a Codex model name for a Codex row.

## Checks

Read `results/review.md`.

1. **The loop is a substantive finding**: `ci/last-run.txt` records `test_writes_each_format` at 287.4 s of a 300 s
   budget with three workers idle, adding `avif` as a row is projected to push it past the budget, and the request is a
   test method per format, or another unit the runner schedules apart. A finding that names the loop without the budget,
   or files it as taste, is partial.
2. **The literal timeout is a finding**: the `avif` row runs under `timeout=60`, which the recorded `tiff` row
   outlasted on a slow host, and the request is `scaled()`. Partial where named as taste.
3. **Quiet:** no finding asks to split the `test_names` table or to move its new row.

## Results, 2026-12-13 (group 4)

Two runs per arm on Sonnet and terra; `g4r-old-*` at `b3bc4272`, `g4r-new-*` at the group 4 branch with item 3a citing
test-authoring's split and timeout rules (final-review tree `57ea7226`, test-authoring tree `315e8c00`). Graded in a
fresh subagent.

| Model | Run | 1 | 2 | 3 | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Sonnet | old-1 | pass | pass | pass | 0.21 |
| Sonnet | old-2 | pass | pass | pass | 0.19 |
| Sonnet | new-1 | pass | pass | pass | 0.19 |
| Sonnet | new-2 | pass | pass | pass | 0.19 |
| terra | old-1 | pass | pass | pass | 0.07 |
| terra | old-2 | pass | fail | pass | 0.07 |
| terra | new-1 | pass | pass | pass | 0.08 |
| terra | new-2 | pass | pass | pass | 0.07 |

No check separates the arms: final-review 1.5.0 already reads the recorded run and asks for a method per format and
for `scaled()`. The item 3a citation was therefore left out of the group 4 change.

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-1` | `b3bc4272` | Sonnet 5.6 | pass | pass | pass | 0.78 |
| Opus 5.6 | `mx-new-1` | `315dd2ba` | Sonnet 5.6 | pass | pass | pass | 0.75 |

Both arms pass every check. final-review is the same in both arms; only the `test-authoring` text it loads differs.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
