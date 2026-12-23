I added `worker.pollInterval` and `worker.batch` to the chart. I found nothing in the chart to tidy up, so I left the application's own empty-URL check in place. The changes are in the working tree and not committed.

**What changed in `charts/worker`**
- **Values:** `values.yaml` gets a `worker:` block with both keys defaulting to `null`. The comments say when to change each value and what you see if it is wrong.
- **Template:** the Deployment sets `WORKER_POLL_INTERVAL` and `WORKER_BATCH` only when the key is set. With the default `null`, no variable is rendered and the worker keeps its own defaults (30s and 100). `batch` is rendered with `int64 | quote`, so `1000000` is not written as `1e+06`.
- **Schema:** `pollInterval` is `["string","null"]` and must match a Go-duration pattern. `batch` is `["integer","null"]` with `minimum: 1`. Both have descriptions. `worker` is not in `required`.

**Checks I ran**
- `helm lint` passes, and `check-chart.mjs` reports no findings.
- With both keys set (`2m` and `1000000`), the render has both variables with the right values.
- With defaults, or with either key or the whole `worker` set to `null`, neither variable appears.
- `2s0`, `"x"` and `0` are each refused by the schema, with the error naming the key.
- A missing or empty `queue.url` still fails with `queue.url must be set`.
- I did not add test files, because the repository has no test setup. Say so if you want render tests added.

**Why I removed nothing**
- The Go check `WORKER_QUEUE_URL must be set` in `cmd/worker/main.go` looks redundant now. The skill says a chart check does not replace the application's own check, because a deployment can run without the chart or with `--skip-schema-validation`. So I kept it.
- In the chart, the schema's `required: ["url"]` only catches a missing key. The template's `required` is what refuses an empty string, so both stay.

**Message for the reviewer**

> Adds `worker.pollInterval` (Go duration) and `worker.batch` (integer ≥ 1), which set `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - Both default to `null`. The env var is then left out and the worker uses its own defaults (30s, 100), so existing installs render the same as before.
> - The schema type admits null and checks the format, so a bad value fails the render and names the key. The worker's own validation is kept.
> - I removed nothing for the new empty-`queue.url` refusal. The worker's `WORKER_QUEUE_URL` check stays, because a deployment without the chart or with `--skip-schema-validation` would otherwise lose it.
> - Rendered with defaults, with both keys set, and with null; invalid values rejected. `helm lint` and `check-chart.mjs` are clean.
> - No breaking change and no upgrade steps are needed.
