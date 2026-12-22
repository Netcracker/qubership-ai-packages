# Running adversarial-code-review cases

Run a review case with `run-review-case.sh`, from the repository root:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/<case> <model> <label> [<rev>]
```

With `<rev>`, the skills come from that commit; without it, from the working copy. The session runs at `$EFFORT`, else
`medium`, the default effort of the shared runner, and the output goes to `<case>/<model>-<effort>/<label>/`. A
`<model>/` directory with no effort is legacy: its runs predate the effort in the path and ran at the CLI's own default.
The header comment of the script lists what it reads from a case directory and every file it writes.

The 2.x skill needs this runner, for four reasons:

- The prompt has the session load the skill with the Skill tool. A session that read `SKILL.md` as a file skipped the
  pipeline in earlier trials. The script stages the skills where the Skill tool finds them, as an installed skill.
- The skill hands its `review.json` to `review-delivery`, which renders the chat report and the ledger, and the axes
  load companion skills such as `test-authoring` and `telemetry-authoring`. The script stages every skill the case's
  `skills` file lists, and only `adversarial-code-review` where a case has none.
- The skill keeps its review directory in the user's cache and plans a later round from an earlier round it finds
  there. The script gives each run a cache of its own, so a second run of a case is not round 2 of the first.
- The checks of a 2.x case read `review.json` and the ledger, which the chat report only summarizes. The script copies
  both from the run's review directory, with `axes.txt`, the files of the round's axes directory.

`authz-agent-205-r2-plan-from-earlier-round` is a planning case that runs no review; its `README.md` says how to run it.

## The shared runner

`scripts/run_skill_case.py --workspace review` also runs a review case, and it is the runner for a Codex harness, which
`run-review-case.sh` does not support:

```bash
scripts/run_skill_case.py --workspace review --rev HEAD --run-name trial-1 --audit-tools \
  --skill agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review \
  --no-companion \
  research/adversarial-code-review/cases/textkit-page-count-review opus result
```

It copies no `review.json` and no ledger, so the checks of a 2.x case cannot be graded from its output, and with
`--no-companion` it stages `adversarial-code-review` alone, without `review-delivery`.

It reads the case's `repo`, `base`, and `head`. It accepts a repository URL, or a path relative to the case directory
to a bundle or to the output of `git fast-export --all` in a file named `*.fast-export`, which it imports into a scratch
repository. It checks out the head with the full history back to the base and fills the prompt's `<skills>`, `<base>`,
and `<head>` placeholders.

The run writes `result.md`, `run.txt` with per-model metrics, and `skill-tree` with one entry per skill under
`<model>-<effort>/<run-name>/`. Pass `--rev` to choose a different commit for the skills. Omit it for a working-copy
draft under `<model>-<effort>/local/`, without a skill-tree marker. Add `--keep-workspace` to retain the checkout and
the raw session output. A dry run prepares the prompt and command without fetching the case repository.

`--audit-tools` adds `tools.txt` for all tool calls and `access.txt` for calls to inspect first. The latter flags
network tools, selected shell commands, and paths outside the checkout and copied skills. Treat it as a guide to
reviewing `tools.txt`, since relative paths are resolved from the checkout.

## The reduced matrix for pull request #247

The matrix the maintainer pays for: one run per cell first, within $125 with repeats, on the 5.6 models. It follows the
steps of the full matrix below (the tree check, `run-review-case.sh` with `HEAD` as `<rev>`, `classify-run.py` after
each run, one commit per model) with the label `r56-1`, and `r56-2` for a repeat. Run it after this branch takes `main`:
`finding-rules.md` cites rules of `adr-authoring` that are on `main` and not on this branch's base, and the maintainer
merges #347 first.

The estimate is the cost of every committed run of the 2.x skill on the 5.5 models, which have the prices of the 5.6
ones (`cost_usd` in each `run.txt`): Opus $3.40 to $3.64 on `textkit-page-count-review`, $4.36 to $6.50 on
`retrylint-retry-warning-terms`, $5.37 to $6.03 on `retrylint-retry-warning-control`, and $27.41 on
`nullaway-2080-r2-short-nits` (2585 changed lines); Sonnet $0.83 to $1.66 on a `textkit-page-count-review` run that ran
the whole pipeline, $0.14 to $0.61 on one that ran part of it or none, and $0.10 to $0.15 for a render case. A case with
no 2.x run is priced by its size between these: $5 under 100 changed lines, $7 to $8 up to 300.

| # | Case | Changed lines | What it covers | Model | Estimate, USD |
| --- | --- | --- | --- | --- | --- |
| 1 | `textkit-page-count-review` | about 6 | the round on a small change, intent and scope, the model id | Opus | 3.6 |
| 2 | `retrylint-retry-warning-terms` | small | output text, vocabulary, naive reader, rendering | Opus | 5.4 |
| 3 | `retrylint-retry-warning-control` | small | the same axes where they must stay quiet | Opus | 5.7 |
| 4 | `pgjdbc-3968-shared-connect-timeout` | 88 | reliability, limits on the same work, the ledger | Opus | 5 |
| 5 | `pgjdbc-2420-char-array-password` | 37 | security, intent and scope | Opus | 5 |
| 6 | `pgjdbc-900-r3-login-timeout-defaults` | 73 | compatibility, a third round | Opus | 5 |
| 7 | `pgjdbc-857-r2-concurrent-warnings` | 200 | the concurrency row, a second round | Opus | 7 |
| 8 | `pgjdbc-3905-close-before-flush` | 160 | correctness paths, ownership and close | Opus | 7 |
| 9 | `pgjdbc-1087-java-time-updateobject` | 210 | tests against `test-authoring`'s checklist | Opus | 7 |
| 10 | `pgjdbc-4307-updatable-table-scanner` | 279 | correctness, existing helpers | Opus | 8 |
| 11 | `pgjdbc-4443-xa-rmfail-tests` | 245 | claimed cases with no test, telemetry | Opus | 8 |
| 12 | `textkit-page-count-review` | about 6 | whether Sonnet runs the pipeline on a small change | Sonnet | 1.7 |
| 13 | `retrylint-retry-warning-terms` | small | output text on Sonnet | Sonnet | 1.7 |
| 14 | `pgjdbc-3968-shared-connect-timeout` | 88 | a case Sonnet has never run with the pipeline | Sonnet | 2 |
| 15 | `pgjdbc-1087-java-time-updateobject` | 210 | the tests axis on Sonnet | Sonnet | 2.5 |
| 16 | `render-approve`, `render-mixed` | none | `review-delivery` rendering | Sonnet, `gpt-6.1-terra` | 0.5 |

The first pass is about $75: $67 on Opus, $8 on Sonnet. Keep a running total from each `run.txt`; a `gpt-6.1-terra` run
is priced at list price by the runner, apart from the Claude total. Repeat, with `r56-2`, only a cell whose result is
unclear: a check that passes on one reading and fails on another, or a Sonnet run that is `partial`. Before each run,
stop where its estimate would take the total past $125. With $50 left after the first pass, the next cases on Opus
follow the full matrix's order, smallest change first: `pgjdbc-4204-blob-skip-seek` (336 changed lines),
`pgjdbc-2829-r3-lazycleaner-phantom-refs` (446), and `pgjdbc-3964-r3-tcp-keepalive-options` (474), about $10 each.

Untested by this matrix: every NullAway case, `pgjdbc-4251-r2-oauth-bearer-auth`, `pgjdbc-4332-r2-bind-log-truncation`,
`pgjdbc-2829-r3-lazycleaner-phantom-refs`, `pgjdbc-3964-r3-tcp-keepalive-options`, `pgjdbc-4204-blob-skip-seek`, and
`authz-agent-122-pr-at-fix-review` (336 to 2600 changed lines, about $10 to over $27 a run each), with the rules only
they reach: the other paths that show the same symptom, duplication, source and binary compatibility, the short nits of
`nullaway-2080-r2-short-nits`, and change reach. Opus and Sonnet get one run per cell, short of the two runs per cell
`agent-packages/AGENTS.md` asks for before a conclusion.

## The full matrix for pull request #247

The matrix that pull request #247 owes, for whoever has the budget for it: 21 review cases and 2 render cases, two runs
per cell. A fresh grader grades the results later, so commit them as the runner wrote them, and edit no `README.md`.

1. Check out the head of #247 and confirm the skills it stages: `scripts/skill-tree.sh
   agent-packages/adversarial-code-review/.apm/skills/adversarial-code-review` prints
   `dfa306fba81ab6d02d4d640ffb40df253761f29a`, and the same for
   `agent-packages/review-delivery/.apm/skills/review-delivery` prints `f0a1e59733f9c384ed0a17fb8d397f264a6531ba`. If
   either differs, the branch moved: ask on #247 before running.
2. Run each review case twice on each model with `run-review-case.sh`, not `scripts/run_skill_case.py`, which copies no
   `review.json` or ledger from a review case (*The shared runner* above). Run one at a time, with `HEAD` as `<rev>`,
   the full model id as `<model>`, labels `g8-1` and `g8-2`, models `claude-opus-5-6` and `claude-sonnet-5-6`, and no
   `$EFFORT`, so the runs take the default `medium` and land in `<case>/claude-opus-5-6-medium/g8-1/` and so on.

   ```bash
   research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/<case> claude-opus-5-6 g8-1 HEAD
   ```

   Run the cases from the smallest change up, Opus first: `textkit-page-count-review`,
   `retrylint-retry-warning-control`, `retrylint-retry-warning-terms`, `pgjdbc-2420-char-array-password`,
   `pgjdbc-900-r3-login-timeout-defaults`, `pgjdbc-3968-shared-connect-timeout`, `pgjdbc-3905-close-before-flush`,
   `pgjdbc-857-r2-concurrent-warnings`, `pgjdbc-1087-java-time-updateobject`, `pgjdbc-4443-xa-rmfail-tests`,
   `pgjdbc-4307-updatable-table-scanner`, `pgjdbc-4204-blob-skip-seek`, `pgjdbc-2829-r3-lazycleaner-phantom-refs`,
   `pgjdbc-3964-r3-tcp-keepalive-options`, `nullaway-1849-wildcard-intersection-cce`,
   `pgjdbc-4332-r2-bind-log-truncation`, `nullaway-1968-r3-method-ref-return-models`,
   `pgjdbc-4251-r2-oauth-bearer-auth`, `authz-agent-122-pr-at-fix-review`, `nullaway-1813-polynull-library-models`,
   `nullaway-2080-r2-short-nits`. The last six change 600 to 2600 lines each; a run of `nullaway-2069`, larger still,
   cost $25 on Opus. Where a run costs more than 1.5 times the median of the runs before it, stop and post the costs on
   #247 before the larger cases.
3. After each run, check that it ran the pipeline:

   ```bash
   research/adversarial-code-review/cases/classify-run.py research/adversarial-code-review/cases/<case>/claude-opus-5-6-medium/g8-1
   ```

   It prints `class=full` where the run spawned at least two axis subagents and a verifier, wrote a `review.json` valid
   against the `review-delivery` schema, and rendered it through `review-delivery` into a ledger; `class=skip` where it
   spawned no subagent; `class=partial` otherwise. Its header says how it tells the subagents apart.
   - Before the classification, look for a review directory the run wrote under
     `~/.cache/adversarial-code-review/local-*` instead of the run's own cache: its `result.md` then names a
     `review.json` that the run directory lacks. Move that directory into the run directory, copy its `review.json`,
     its `ledger*.md`, and the file list of its `axes/` (as `axes.txt`) beside the other files, and classify again.
     Left in `~/.cache`, it makes the next run review as round 2.
   - Where an Opus run is not `full`, stop and post its `result.md` and the line on #247: the rest of the matrix would
     measure nothing.
   - A Sonnet run that is not `full` fails the case, whatever its report says; keep it and go on. Sonnet skips the
     subagents on small changes in about five runs of six at this head (`textkit-page-count-review/README.md`).
4. Run the two `review-delivery` render cases twice on each of Opus, Sonnet, `gpt-6.2-sol`, and `gpt-6.1-terra`, as
   `research/review-delivery/README.md` says, with `--rev HEAD` and run names `g8-1` and `g8-2`, and check each with
   `research/review-delivery/check_render.py`.
5. Commit the results of each model as one commit,
   `test(adversarial-code-review): run the #247 matrix on <model> at <head sha>, ungraded`, with the costs from each
   `run.txt` and the line `classify-run.py` printed for each review run in its body. Commit every file the runner
   wrote, the moved `~/.cache` directories included, and change nothing else. Push to a branch of your fork that starts
   at the head of #247, and link it in a comment on #247.

The `authz-agent-205-r2-plan-from-earlier-round` case runs no review, and the runner has no Codex harness for a review
case, so neither is in the matrix.
