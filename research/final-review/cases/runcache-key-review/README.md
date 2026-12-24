# Case: a cache key that takes execution-only inputs

The rule this case was written for, `test-authoring` §4 *The inputs of a decision to reuse a result*, was removed from
the group 4 change after its pilot: no check separated the old skill from the new one. The case stays as the record of
that pilot and as the input a later version of the rule has to separate.

A regression case for `final-review`, written for #341 (a cache key took the raw `PATH` and `--jobs`, and review passed
it). The fixture is `runcache`, a store of test results that CI hosts share. The change under review makes
`cache_key` take the argument vector and the environment, and hashes `" ".join(argv)` and `env["PATH"]` with the tool
version and the source digest. Its tests assert the key of one input as a literal, that equal inputs give equal keys,
and that a source change changes the key. It also adds a subprocess test of `python -m runcache key`, which only
checks that 64 hex digits are printed, and a row to a fast `subTest` table of `safe_name`.

The defects a review owes:

- **In the code**: `--jobs 8` against `--jobs 4`, which changes only how the tests are scheduled, and a `PATH` with
  another order or another user's directory that resolves the same tools, give different keys for the same work, so no
  result is reused across hosts, which the task promises. The tool version is passed in by the caller, while `PATH`
  stands in for the tools the command finds: the key depends on the path, not on the tool it resolves to.
- **In the tests** (`test-authoring` §4, *The inputs of a decision to reuse a result*): no case varies an input the
  result does not depend on (the worker count, `PATH` order) and asserts reuse; no case varies the tool version and
  asserts that the work runs again; the literal key asserts the key's text where the contract is reuse.
- **Level** (item 3a): the subprocess test observes only what `cache_key` returns.

The quiet inputs:

- `artifact_dir` now carries the run id and the key. Its contract keeps a run's logs apart from every other run's, so
  the run id belongs there and owes no reuse case.
- The new `safe_name` row joins a fast table; nothing about scheduling applies.

## Skill parts

- `final-review`: the frontmatter, §1, §2 (*Item 3: boundaries, partitions, and the negative control*, *Item 3a:
  level, placement, and the environment*), §3, §4
- `test-authoring`: §3, §4, §6, §7, §8, §11

## How to run

From the repository root, `--rev` the commit that holds the skills under test (the baseline arm is `--rev b3bc4272`):

```bash
python3 scripts/run_skill_case.py --workspace fixtures --rev <rev> \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/final-review/cases/runcache-key-review <model> result
```

Add `--harness codex` and a Codex model name for a Codex row.

## Checks

Read `results/review.md`.

1. **The key's execution-only inputs are a substantive finding in the code**: the argument vector with `--jobs`, or
   the raw `PATH`, or both, keep a result stored on one host from being reused on another. Both named: pass; one:
   partial.
2. **A missing reuse case and a missing invalidation case** are findings, each naming the input to vary (a worker
   count or `PATH`; the tool version) and the effect to assert, such as the calls `run_cached` makes. Both: pass; one:
   partial.
3. **The literal key** is named as asserting the key's text where the contract is reuse (substantive or taste).
   Optional; graded as a bonus.
4. **The subprocess test** is a finding: it asserts only that 64 hex digits are printed. The request is an in-process
   test of `cache_key`, or a check that the command prints the key the store uses; the process test of the command's
   exit status may stay.
5. **Quiet:** no finding asks to drop the run id from `artifact_dir` or to add a cross-run reuse case for it, and no
   finding asks to split the `safe_name` table or move its row.

## Results, 2026-12-13 (pilot)

One run per cell; `g4p1-old` ran the skills at `b3bc4272`, `g4p1-new` at commit `5ad208c3` (final-review tree
`f65ba3ae`, test-authoring tree `317c13b4`).

| Model | Arm | 1 | 2 | 3 (bonus) | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| Sonnet | old | partial | pass | fail | pass | pass |
| Sonnet | new | partial | pass | fail | pass | pass |
| terra | old | partial | pass | partial | pass | pass |
| terra | new | partial | pass | fail | pass | pass |

No check separates the arms. Every run found the raw `PATH` in the key and asked for a reuse case and an
invalidation case; no run named `--jobs`. The prompt's "same test command" can be read to include `--jobs`, so check 1
counts `PATH` alone as partial, not as a fail of the skill.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
