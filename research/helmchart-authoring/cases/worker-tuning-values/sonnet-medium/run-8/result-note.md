The chart change is in the working tree and uncommitted. I removed nothing for the "tidy up" part, because I found nothing in the chart that the `queue.url` refusal makes redundant.

**Message for the reviewer**

> Adds `worker.pollInterval` and `worker.batch` to `charts/worker`. They set `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - **Defaults:** both default to `null` in `values.yaml`. A null (or unset) value leaves the env entry out, so the worker keeps its own defaults (30s and 100). The chart doesn't copy those defaults.
> - **Schema:** `pollInterval` is `["string","null"]` with a Go-duration pattern. `batch` is `["integer","null"]` with `minimum: 1`. Each description says what a wrong value does. The template reads `(.Values.worker)` in parentheses, so a values file with no `worker` map still renders.
> - **Rendering:** `batch` goes through `int64 | quote`, so `1000000` isn't printed as `1e+06`. `pollInterval` goes through `quote`.
> - **Tidy-up, nothing removed:**
>   - The `queue.url` `required`, its schema `required` and the "render fails without it" comment are all still accurate.
>   - The Go check for `WORKER_QUEUE_URL` in `cmd/worker` stays. The chart's check doesn't cover a deployment without the chart or one that skips the schema. I left `url: ""` in `values.yaml` as documentation of the key.
> - **Checks run:**
>   - Renders with the values set, unset and null all give the expected env entries.
>   - A wrong type for either key is rejected by the schema, naming `/worker/batch` and `/worker/pollInterval`.
>   - With the schema skipped, an empty `queue.url` still fails with `queue.url must be set`.
>   - `check-chart.mjs` reports no findings.
> - **Not done:** no render-test files were added, since the repo has no test setup. No release note is needed: no key is removed, and unset values render as before.
