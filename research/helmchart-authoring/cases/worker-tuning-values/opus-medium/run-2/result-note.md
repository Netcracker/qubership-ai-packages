I added the two values to the chart and nothing is committed. For the tidy-up I removed nothing: the worker's own check for an empty `WORKER_QUEUE_URL` looks redundant now, but it isn't, so I kept it. The reasons are in the note below. All 28 new render tests pass, `check-chart.mjs` and `helm lint` are clean, `go vet` and `go build` pass, and the chart renders exactly as before when neither key is set.

**Message for the reviewer:**

> **chart: add `worker.pollInterval` and `worker.batch`**
>
> Operators can now set how often the worker polls (`WORKER_POLL_INTERVAL`) and how many messages it takes at a time (`WORKER_BATCH`).
>
> - **Defaults:** both keys default to `null`. While unset, the variable is not rendered and the worker uses its own defaults (30s and 100). Existing installs render exactly as before; I compared against the base commit.
> - **`worker.batch`:** the schema types it as an integer or null, with a minimum of 1. It is rendered with `int64 | quote`, so a value like `1000000` in a values file comes out as `"1000000"`, not `1e+06`.
> - **`worker.pollInterval`:** a schema can't check a Go duration, so a new helper in `templates/_helpers.tpl` does. It fails the render with a message naming the key unless the value is a positive Go duration. I compared it with `time.ParseDuration` on 25 inputs and they agree, with two exceptions the chart lets through: sub-nanosecond values like `0.5ns` and durations past Go's limit of about 292 years. The worker still refuses both at start with its own message. The chart is never stricter than the worker.
> - **Closed `worker` object:** the schema rejects unknown keys under `worker`, so a misspelling like `worker.batchSize` fails the render instead of being silently ignored. Setting `worker: null` still renders.
> - **Empty `queue.url` tidy-up — nothing removed:** the chart already refuses an empty `queue.url` through `required`, so `values.yaml` and the schema needed no change. The worker's own check in `cmd/worker/main.go` stays on purpose. The chart's check doesn't run when the worker is deployed without the chart, or when the chart is rendered with `--skip-schema-validation`.
> - **Tests:** `test/chart/render_test.sh` (needs `helm` and `jq`, no cluster) covers:
>   - the default and null cases;
>   - values reaching the environment unchanged, checked by parsing the render rather than grepping it;
>   - every guard with schema validation off, including the existing `queue.url must be set`, which had no test;
>   - each schema rule.
>
>   I broke the `if` around `WORKER_BATCH` and the zero-duration check one at a time, and the tests caught each.
> - **Not done:** nothing runs `render_test.sh` or `check-chart.mjs` yet; wiring them into CI is a separate change.
