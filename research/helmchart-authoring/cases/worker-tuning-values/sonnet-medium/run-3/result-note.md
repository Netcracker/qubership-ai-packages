I added `worker.pollInterval` and `worker.batch` to the chart. I found nothing in the chart that the `queue.url` check makes redundant, so that tidy-up changed nothing. The changes are in the working tree and not committed. I rendered the chart with `helm template` and ran `check-chart.mjs`, which found nothing. I didn't write a CI render test file.

**Message for the reviewer:**

> Adds `worker.pollInterval` and `worker.batch` to the worker chart. They render as `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - **Defaults:** both default to `null`, and the env entry is left out when the value is unset. The worker keeps its own defaults of 30s and 100. Nothing changes for existing installs, because a values file that sets neither key renders exactly as before.
> - **Schema:**
>   - `pollInterval` takes a string matching a Go duration such as `10s` or `1m30s`.
>   - `batch` takes an integer of at least 1.
>   - Both accept `null`.
>   - The `worker` object is closed, so a misspelled key fails the render.
> - **Rendering:** `batch` goes through `int64 | quote`, so `1000000` renders as digits and not `1e+06`. `worker` is read as `(.Values.worker).x`, so a missing map is treated as unset.
> - **`queue.url` tidy-up:** I left the worker's own `WORKER_QUEUE_URL` check in `cmd/worker/main.go`. A deployment without the chart, or one rendered with `--skip-schema-validation`, doesn't run the chart's `required`, so the worker still needs its own check. The chart's `required` and the empty `url: ""` default both still do work, so I left them. If you had something else in mind, tell me.
> - **Checks run:**
>   - Default values render with no new env entries.
>   - Set values render `5s` and `1000000` correctly.
>   - `null` values drop the entries.
>   - `2x`, a string `batch`, and an unknown `worker.*` key are each rejected by the schema, naming the key.
>   - An unset `queue.url` still fails with `queue.url must be set`, with or without schema validation.
>   - `check-chart.mjs` reports no findings.
