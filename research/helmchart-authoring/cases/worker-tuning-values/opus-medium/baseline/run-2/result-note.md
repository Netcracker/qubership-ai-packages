I've added the two chart values and removed the one redundant check. Nothing is committed. All the checks below are `helm template`/`helm lint` renders plus running the worker with the rendered values, since there is no cluster.

**Message for the reviewer:**

> **chart: add `worker.pollInterval` and `worker.batch`; drop the redundant `queue.url` schema check**
>
> **New values**
> - `worker.pollInterval` (a Go duration string) sets `WORKER_POLL_INTERVAL`, and `worker.batch` (an integer) sets `WORKER_BATCH`.
> - Both are empty by default, and an empty value leaves the env var out entirely. That way the worker's own defaults (30s and 100) stay the only source of truth. Leaving it out is necessary, not just tidy: the worker treats a variable that is set but empty as an error, because it uses `LookupEnv`.
> - The schema rejects bad input at render time:
>   - `pollInterval` must be a string in Go duration format, so a bare `30` fails.
>   - `batch` must be an integer of at least 1, or null.
> - I ran the worker with values the schema accepts (`1m30s`, `1.5h`, `.5s`, `500ms`) and it parsed them all. A large `batch` renders as `"10000000"`, not in scientific notation.
> - Known gap: `0s` matches the duration pattern but the worker rejects it at startup. A regex can't easily rule out zero, so I left it.
>
> **Cleanup from the empty-`queue.url` refusal**
> - The template's `required` already rejects both an empty and a null `queue.url`, with the clear message "queue.url must be set".
> - The schema's `queue.required: ["url"]` added nothing: `values.yaml` always supplies `url: ""`, so that check only ever fired for an explicit null, which `required` also catches. I removed it.
> - I deliberately kept two other checks:
>   - **Top-level `"required": ["queue"]` in the schema.** Without it, `--set queue=null` makes the template fail on a nil pointer instead of giving a readable error. I tried removing it and that's what happened, so it isn't redundant.
>   - **`WORKER_QUEUE_URL` check in `cmd/worker`.** The worker can run outside this chart, so it still needs to check for itself.
>
> **Not done:** `Chart.yaml` `version` and `appVersion` are still 2.3.0. Please bump the chart version according to your release process.

The changes are in `charts/worker/templates/deployment.yaml`, `charts/worker/values.yaml` and `charts/worker/values.schema.json`.
