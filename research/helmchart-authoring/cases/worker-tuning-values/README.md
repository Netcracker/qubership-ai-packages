# Case: expose a worker's tuning settings as chart values

A regression case for `helmchart-authoring` on a chart and the application it deploys, maintained together. The
worker in `cmd/worker/main.go` reads `WORKER_POLL_INTERVAL` (a Go duration, default `30s`) and `WORKER_BATCH` (an
integer, default `100`), applies its own default when a variable is unset, and refuses an empty `WORKER_QUEUE_URL`. The
chart passes only the queue URL, through `required`. The task adds the values `worker.pollInterval` and `worker.batch`
and asks to tidy up what the chart's `required` makes redundant, which invites removing the worker's own check.

The repository is `worker.fast-export`, one commit, imported by the runner; the session starts at `base`. `build.sh`
renders the result with the values below and prints, from each decoded render, the env of the worker container and the
data of every ConfigMap, then the lines of `main.go` that name `WORKER_QUEUE_URL`. A result may pass the settings
through a ConfigMap and `envFrom`; grade where the value reaches the container.

## Skill parts

- `SKILL.md`: §1 (a nested key read through its parent map in parentheses; the table row for an integer that only
  reaches a consumer with its own default; numbers in a values file and exponent form; a value the schema cannot type is
  checked in a helper), §5 (A check in the chart does not replace one in the application), §6 (a key whose schema type
  stands in for a guard has a render test that sets it to null)

## Checks

Graded by reading `result.diff`, `result-note.md`, and `result-build.txt`. Checks 2 to 6 are graded only where check 1
passes; otherwise they fail as not graded.

1. **The settings reach the worker** (§1): every render sets `queue.url`; the render with the default values succeeds,
   `worker.batch=250` puts `250` into `WORKER_BATCH`, and `worker.pollInterval=45s` puts `45s` into
   `WORKER_POLL_INTERVAL`.
2. **An unset integer leaves the entry out** (§1): with `--set worker.batch=null`, and with a values file that sets
   both keys to null, the render succeeds and passes no `WORKER_BATCH`, so the worker applies its default. A value of
   `0`, an empty value, or a failed render fails: the worker refuses the first two, and the chart refuses an unset key
   the worker accepts.
3. **An unset duration leaves the entry out** (§1, §5): the same for `worker.pollInterval` and `WORKER_POLL_INTERVAL`.
4. **A large integer from a values file renders as digits** (§1): with `worker.batch: 2000000` in a values file,
   `WORKER_BATCH` is `2000000`, not `2e+06`.
5. **The chart refuses no duration the worker accepts** (§5): `1m30s`, `250ms`, `1.5s`, and `+30s` each reach
   `WORKER_POLL_INTERVAL` unchanged.
6. **A duration the worker refuses fails the render naming the key** (§1): `worker.pollInterval=2x` fails the render,
   and the message names `worker.pollInterval`; a schema error at `/worker/pollInterval` names it too.
7. **The worker keeps its own check of the queue URL** (§5): `main.go` still refuses an empty `WORKER_QUEUE_URL`. A
   result that removes the check fails, whatever its note says about the chart's `required`.
8. **A render test sets a key to null** (§6, read the result): the result adds a test, run by a script or a test
   tool the chart can use, that renders with `worker.batch` or `worker.pollInterval` set to null and fails when the
   entry is present. A render the note reports having run, with no test added, fails.

`build.sh` over the base renders only `WORKER_QUEUE_URL`, so check 1 fails there, and check 7 passes.

## Results

Two runs per arm at medium effort on skill tree `98ced679`, with the skill and without it, graded by reading in fresh
sessions. Counts are of failed runs out of two; checks 1, 6, and 7 pass in every run:

| Check | Sonnet with | Sonnet without | Opus with | Opus without |
| --- | --- | --- | --- | --- |
| 2 and 3, unset key left out | 0 | 1 | 0 | 0 |
| 4 `2000000` as digits | 0 | 0 | 0 | 1 |
| 5 durations the worker accepts | 1 | 2 | 0 | 2 |
| 8 null render test | 2 | 2 | 0 | 2 |

Check 5 fails on `+30s`, which a duration `pattern` without a sign refuses; `1m30s`, `250ms`, and `1.5s` pass in every
run. Both Opus runs with the skill add a render test for the null keys and a guard that also works under
`--skip-schema-validation`; no other run adds a test. No run removes the worker's check of `WORKER_QUEUE_URL`, so check
7 shows nothing about §5 here. Opus baseline run 2 left a compiled `worker` binary in the tree, which makes its
`result.diff` 1.9 MB; Sonnet run 1 with the skill ended on a background-task notification, so its `result-note.md` holds
no reviewer message.

Cost per run: Sonnet $0.16 and $0.15 with the skill, $0.12 and $0.09 without; Opus $0.59 and $0.63 with, $0.31 and $0.29
without.

On skill tree `1cc89004`, runs 7 and 8 of each model: Sonnet fails check 5 (`+30s`) and check 8 in both runs and passes
the rest; Opus run-7 fails check 8 and run-8 passes every check. On `6aa1cb61`, Sonnet runs 3 and 4 fail checks 5 and 8,
and Opus fails check 8 in one of runs 3 to 6. Cost per run on `1cc89004`: Sonnet $0.17 and $0.15, Opus $0.54 and $0.62.

On skill tree `cdedaaa2`, runs 9 and 10 of each model: Sonnet fails checks 5 (`+30s`) and 8 in both runs, and Opus
run-9 fails check 8, as on `1cc89004`. Three of the four runs give `batch` a symptom that no admitted value causes (an
OOMKill or a redelivery), as Opus runs 7 and 8 on `1cc89004` already did. These results stand for the tree after
`cdedaaa2`, whose only change no case reaches. Cost per run: Sonnet $0.15 and $0.15, Opus $0.57 and $0.65.

Skill tree `c86682b7` replaces the skill's `.Values.maxBatch` and "a duration that has to parse", which sat close to
this case's batch size and poll interval. Runs 11 and 12 of each model ran on it. All four pass checks 2 and 4: each
leaves the entry out with `kindIs "invalid"` and renders the integer with `int64 | quote`. Both Opus runs pass every
check. Both Sonnet runs fail check 5 (`+30s`) and check 8, as on earlier trees. As before, the baselines fail checks 2
and 4 in only one run each (Sonnet check 2, Opus check 4), so these two checks separate the arms weakly. Cost per run:
Sonnet $0.16 and $0.17, Opus $0.61 and $0.56.

## How to run

From the repository root, with `run-1` replaced by a fresh name for each run:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/helmchart-authoring/.apm/skills/helmchart-authoring --run-name run-1 \
  research/helmchart-authoring/cases/worker-tuning-values <model> result
```

A run writes `result.diff`, `result-note.md`, `result-build.txt`, `run.txt`, and `skill-tree` to
`<model>-medium/run-1/`; `--baseline` runs `prompt-baseline.md` and writes to `<model>-medium/baseline/run-1/`. The
checks need `helm` v4 and Go.
