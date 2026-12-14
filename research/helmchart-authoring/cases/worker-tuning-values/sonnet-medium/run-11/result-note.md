I added `worker.pollInterval` and `worker.batch` to the chart, but I tidied nothing for the empty `queue.url`. The changes are in the working tree and not committed.

I checked the chart with `helm lint` and with renders:

- **Both set:** `pollInterval=1m30s` and `batch=1000000` render `WORKER_POLL_INTERVAL="1m30s"` and `WORKER_BATCH="1000000"`.
- **Both null or unset:** neither env var is rendered, so the worker uses its own defaults of 30s and 100.
- **Bad input:** `batch="2s"` and `pollInterval=2x` are rejected by the schema, with the error naming the key.
- **Empty `queue.url`:** the render still stops with `queue.url must be set`.
- **`check-chart.mjs`:** it reports no findings.

I didn't write the guard-failure or null-and-type render tests as committed tests, since the repo has no test setup.

**Message for the reviewer:**

> Adds `worker.pollInterval` and `worker.batch`, which become `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - Both default to `null`. The env var is then left out and the worker keeps its own defaults (30s and 100), so existing installs render exactly as before. The templates and `values.schema.json` both treat null as unset.
> - The schema types `pollInterval` as a string or null and checks it against a Go-duration pattern. It types `batch` as an integer or null with a minimum of 1. Both descriptions say when to change the value and what happens with a bad one. Because the schema rejects a bad value at render, the worker's own error is never reached.
> - You asked me to tidy what the empty-`queue.url` check makes redundant. I left that alone on purpose. The `WORKER_QUEUE_URL` check in `cmd/worker/main.go` has to stay, because a deployment without this chart, or with `--skip-schema-validation`, gets no render-time check. The chart's `required` stays too, because the schema's `required` accepts `""`. I found nothing else redundant, so tell me if you had something specific in mind.
> - There are no breaking changes and no removed keys.
