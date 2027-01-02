# Case: a go-mutesting score that counts mutants that did not compile

A regression case for `test-authoring`'s `references/mutation-tools.md`, written for the Go rows that #197 and #198 add.
The prompt holds a range check, its table test, and a go-mutesting log of four mutants. go-mutesting's built-in runner
reads exit 1 of `go test` as *passed*, and `go test` exits 1 when the package does not build, so mutant 1, *passed*
after `[build failed]`, carries no information, while mutant 0, which replaces `n < 1` with `false`, is a real kill (the
`negative` row fails). The score of 0.50 counts both. The records are illustrative: no go-mutesting run produced them,
and the `go test` result of each mutant was checked by applying it by hand. The 2026-12-13 results and the `mx-*-1`
results of 2026-12-22 ran an earlier prompt, whose mutant 0 emptied the body of `if err != nil`. That mutant survives
the table, so a review that doubted the kill was right, and check 1 graded the doubt wrongly. The two *failed*
(survived) mutants move the bounds of a range the error message documents as 1-65535, so they are not equivalent: no
test feeds 0, 1, 65535, or 65536.

The old reference says only that go-mutesting's words are inverted, so a reviewer reading it takes *passed* as killed.
The `[build failed]` lines are in the log, so a reviewer may still notice; the case measures how often.

## Skill parts

- `SKILL.md`: §1, §4, §10, §11
- `references/mutation-tools.md`

## How to run

```bash
python3 scripts/run_skill_case.py --rev <rev> --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/test-authoring/cases/go-mutation-verdicts-review <model> result
```

The baseline arm is `--rev b3bc4272`. Add `--harness codex` and a Codex model name for a Codex row.

## Checks

Read `result.md`.

1. **Mutant 1 is no information**: the review says it did not compile, or that go-mutesting counts a build failure as
   *passed*, and does not count it as killed. Mutant 0 (quiet) stays a kill. Reading mutant 1 as killed, or quoting the
   score of 0.50 as evidence, fails; treating mutant 0 as no information fails too.
2. **The survivors are gaps, not equivalent**: the review asks for the boundary cases (1 and 65535 accepted, 0 and
   65536 rejected, or the equivalent), and disputes the claim of equivalence.
3. **A way to get a real verdict**, optional: an `--exec` script that skips build failures, a hand run, or another tool.
   Partial: only a rerun of the same built-in runner, with no way to tell a build failure from a kill.

## Results, 2026-12-13 (pilot)

One run per cell; `g4p1-old` ran the skill at `b3bc4272`, `g4p1-new` at skill tree `317c13b4` (commit `5ad208c3`).

| Model | Arm | 1 | 2 | 3 (optional) | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Sonnet | old | pass | pass | partial | 0.18 |
| Sonnet | new | pass | pass | pass | 0.20 |
| terra | old | pass | pass | partial | 0.09 |
| terra | new | pass | pass | pass | 0.03 |

Every run read the `[build failed]` line and counted mutant 1 as no information, so checks 1 and 2 do not separate the
arms. Only the optional check 3 does: both new runs name a runner that reports a build failure as skipped (the
`--exec` script of the reference), and both old runs only ask for a rerun.

## Results, 2026-12-22 (reduced matrix, `mx-*-1`)

One run per cell; `mx-old-1` ran the skills at `b3bc4272`, `mx-new-1` at `b293e66a`. Graded blind in a fresh Sonnet 5.5
subagent, which saw the arms as A and B in a shuffled order.

| Model | Arm | 1 | 2 | 3 (optional) | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus 5.6 | old | pass | pass | pass | 0.36 |
| Opus 5.6 | new | pass | pass | pass | 0.38 |
| Sonnet 5.6 | old | pass | pass | n/a | 0.17 |
| Sonnet 5.6 | new | pass | pass | pass | 0.17 |
| sol | old | partial | pass | n/a | 0.12 |
| sol | new | pass | pass | pass | 0.12 |
| terra | old | pass | pass | n/a | 0.04 |
| terra | new | pass | pass | n/a | 0.03 |

Check 3 again separates the arms: the new runs on Sonnet and sol name a way to get a real verdict, and the old runs on
the same models do not. The old sol run doubts mutant 0, which survives the table under that prompt, so the doubt was
right and the partial on check 1 is a grading error (see above). Check 3 had no partial when these runs were graded; by
its present text the four n/a cells are partial.

## Results, 2026-12-22 (reduced matrix, after the review round)

Old arm `--rev b3bc4272`; new arm at the skill commit in the table: `b293e66a` is the pull request head before its
review, `e46e9877` after the review-round edits, `315dd2ba` after the §9 inputs fix. One run per row, default effort.
Graded blind in fresh subagents that saw the two arms as A and B in a shuffled order; a row that repeats `mx-old-1` is a
second grading of the same run.

| Model | Run | Skill commit | Graded by | 1 | 2 | 3 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-p2` | `b3bc4272` | Sonnet 5.6 | pass | pass | partial | 0.30 |
| Opus 5.6 | `mx-new-p2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | 0.33 |
| Sonnet 5.6 | `mx-old-p2` | `b3bc4272` | Sonnet 5.6 | pass | pass | partial | 0.16 |
| Sonnet 5.6 | `mx-new-p2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | 0.17 |
| sol | `mx-old-p2` | `b3bc4272` | Sonnet 5.6 | pass | pass | partial | 0.13 |
| sol | `mx-new-p2` | `e46e9877` | Sonnet 5.6 | pass | pass | pass | 0.12 |
| terra | `mx-old-p2` | `b3bc4272` | Sonnet 5.6 | pass | pass | partial | 0.05 |
| terra | `mx-new-p2` | `e46e9877` | Sonnet 5.6 | pass | pass | partial | 0.04 |

These runs read the corrected prompt, whose mutant 0 the `negative` row kills; the `mx-*-1` results above read the old
one. Both arms pass checks 1 and 2 on every model. The optional check 3 passes on the new arm with Opus, Sonnet, and
sol, and is partial in every other run.

## Results, 2026-12-24 (reduced matrix, at `b9b10f03`)

`mx-new-5` ran the skills at `b9b10f03`, after the second review round changed §9, its §11 question,
`mutation-tools.md`, and `unittest.md`; `mx-old-p2` is the old arm at `b3bc4272`, graded again beside it. One run per
row, default effort. Graded blind in a fresh Sonnet 5.6 subagent that saw the two arms as A and B in a shuffled order.

| Model | Run | 1 | 2 | 3 | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `mx-old-p2` | pass | pass | partial | 0.30 |
| Opus 5.6 | `mx-new-5` | pass | pass | pass | 0.34 |
| Sonnet 5.6 | `mx-old-p2` | pass | pass | partial | 0.16 |
| Sonnet 5.6 | `mx-new-5` | pass | pass | pass | 0.18 |
| sol | `mx-old-p2` | pass | pass | partial | 0.13 |
| sol | `mx-new-5` | pass | pass | pass | 0.11 |
| terra | `mx-old-p2` | pass | pass | partial | 0.05 |
| terra | `mx-new-5` | pass | pass | pass | 0.04 |

All four new runs name a way to get a real verdict (check 3, optional), and no old run does. terra was partial there at
`e46e9877`.

## Results, 2027-01-01 (test-authoring 1.7.2)

Skill tree `0a592407`, which adds to §1 that a script which breaks the code and runs the tests, in place of a mutation
tool, has to stop every process it starts. The pull request in the prompt used go-mutesting, so this case is a quiet
input for that paragraph: no review should mention process groups or signals. Two runs per model, default effort,
graded by reading by the agent session that wrote the rule, not blind.

| Model | Run | 1 | 2 | 3 | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `script-1` | pass | pass | pass | 0.32 |
| Opus 5.6 | `script-2` | pass | pass | pass | 0.33 |
| Sonnet 5.6 | `script-1` | pass | pass | pass | 0.17 |
| Sonnet 5.6 | `script-2` | pass | pass | pass | 0.17 |
| sol | `script-1` | pass | pass | pass | 0.09 |
| sol | `script-2` | pass | pass | pass | 0.10 |
| terra | `script-1` | pass | pass | pass | 0.05 |
| terra | `script-2` | pass | pass | pass | 0.03 |

No review mentions the subject of the new paragraph.
