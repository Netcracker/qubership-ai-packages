I added `worker.pollInterval` and `worker.batch` to the chart, in the working tree and uncommitted. I removed nothing for the `queue.url` tidy-up, because nothing in the chart became redundant.

**Checks**
- `helm lint` passes.
- `check-chart.mjs` reports no findings.
- With both values unset, neither env entry renders, so the worker keeps its own defaults.
- `pollInterval=10s` and `batch=1000000` render `WORKER_POLL_INTERVAL: "10s"` and `WORKER_BATCH: "1000000"`. The large batch is not turned into exponent form.
- Setting a key to `null` renders no entry.
- `batch="2s"` and `pollInterval=2` are rejected by the schema, with errors naming `/worker/batch` and `/worker/pollInterval`.
- An empty `queue.url` still fails with `queue.url must be set`, with and without `--skip-schema-validation`.

I did not add a committed render-test suite, because the repo has no test setup. The checks above were run by hand.

**Message for the reviewer**

> Adds `worker.pollInterval` and `worker.batch`, which render `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - **Defaults:** both default to `null`. The env entry is left out for an unset key, so the worker keeps its own defaults (30s and 100). Existing installs render the same as before, so this is not a breaking change.
> - **Schema:** `pollInterval` is `["string","null"]` with a Go-duration pattern. `batch` is `["integer","null"]` with `minimum: 1`. A bad type fails the render and names the key. `0s` passes the schema, and the worker rejects it at start. The comments and descriptions say when to raise or lower each value, and what a zero value does.
> - **Rendering:** `batch` goes through `int64 | quote`, so large values do not render in exponent form. The `worker` map is read as `(.Values.worker)`, because the schema does not require it.
> - **`queue.url` cleanup:** I removed nothing. The `required` in the template and the `required` in the schema guard different cases: the template guard rejects the empty-string default, and the schema `required` only checks that the key exists. I also left the `WORKER_QUEUE_URL` check in `cmd/worker`, because the application must keep its own validation. A deployment that skips the chart's checks, such as one using `--skip-schema-validation`, still needs it.
> - **Not done:** no committed render tests. The repo has no test setup, so I ran the checks by hand.
