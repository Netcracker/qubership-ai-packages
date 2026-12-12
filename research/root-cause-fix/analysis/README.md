# Iterations after the redraw

The redraw of both skills (v4) made Opus on the `grouping` case take five independent-review rounds in one run and five
`final-review` runs in the other. Five iterations followed, each tried on one or two runs per cell before the full
matrix ran on the last. Every iteration is a snapshot of the working tree, not a commit of this branch, so its skill
text is kept here as a diff against the one before it. To rebuild an iteration, apply the diffs in order to the skills
at `4a62fd3f`. The v7.1 skills are also the ones in `c62dd2c4`.

| Iteration | What changed | Diff | Runs |
| --- | --- | --- | --- |
| v4 | The redraw | `iterations/v3-to-v4.diff`, against `4a62fd3f` | `v4-{1,2}-{opus,sonnet}-medium`, `v4-{1,2}-{sol,terra}-high` |
| v5 | A review round only after a fix that changes what the request delivers; stop on a repeated decision and before a fourth round; the reviewer reports severity and the result at `<start>` | `iterations/v4-to-v5.diff` | `grouping/results/v5-1-opus-medium`, `deliverable-check/results/v5-1-opus-medium` |
| v6 | A result on an input outside the domain the code's documentation, specification, or task statement states is a proposal | `iterations/v5-to-v6.diff` | `v6-1-opus-medium`, `v6-1-sol-high` in `grouping` and `deliverable-check` |
| v7 | An open choice of result goes to the user; what the run wrote is no evidence of what the request required; inputs the chosen layer cannot tell apart go to the orchestrator; a record only for a class fixed or deferred; `final-review` once after a stop | `iterations/v6-to-v7.diff` | `v7-1-opus-medium`, `v7-1-sol-high` in `grouping` and `deliverable-check` |
| v7.1 | A ledger row written after the last `final-review` run is no reason to run it again | `iterations/v7-to-v71.diff` | `v71-{1,2}-{opus,sonnet}-medium` in all four cases; the committed skills are v7.1 |

The `sol` and `terra` runs are `gpt-6.2-sol` and `gpt-6.1-terra` through the Codex CLI (`--harness codex --effort
high`). Their `run.txt` counts the main session only, so `skills_loaded` misses a skill that a reviewer subagent loads.

## Analyses and grades

- `v4-rounds-fable.md`, `v4-rounds-codex-astra.md` (and its prompt): why v4 took more review rounds than v3, by Fable
  and by `gpt-6.2-astra`. v5 follows both.
- `grade-v4-*.md`: the v4 runs graded against each case's checks; `grade-v4-codex.md` covers the Codex runs.
- `v6-codex-astra.md` (and its prompt): the v6 runs against v5 and v4, and a review of the draft in `v6-v7-draft.md`.
  v7 takes its four proposals, reworded after a review of the diff without the cases.
- `grade-v71-*.md`: the v7.1 matrix graded against each case's checks, with the places where a check and the skill
  text disagree.

The grades and analyses are model output that the orchestrating session spot-checked: the probe results and the quotes
the conclusions rest on were re-run or re-read, the rest was not.
