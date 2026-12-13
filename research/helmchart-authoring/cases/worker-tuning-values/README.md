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

- `SKILL.md`: §1 (`required` over a nested key and the parent map in `values.yaml`; the table row for an integer that
  only reaches a program with its own default; numbers in a values file and exponent form; a value the schema cannot
  type is checked in a helper), §5 (A check in the chart does not replace one in the application), §6 (a key whose
  schema type stands in for a guard has a render test that sets it to null)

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

None yet.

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
