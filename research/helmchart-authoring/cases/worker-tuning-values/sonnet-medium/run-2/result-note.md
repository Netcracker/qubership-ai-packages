The chart now exposes `worker.pollInterval` and `worker.batch`. I changed nothing for the `queue.url` tidy-up, and the reviewer message below explains why. The changes are in the working tree and not committed.

I rendered the chart with both keys unset, both set, each set to `null`, `worker=null`, a bad duration and `batch=0`. `helm lint` and `check-chart.mjs` pass. I did not write render tests for the new keys or the `queue.url` guard, because the repo ships no test setup.

**Message for the reviewer**

> Adds `worker.pollInterval` and `worker.batch`, which render as `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - **Unset keys:** Both keys are unset by default. An unset key writes no env entry, so the worker keeps its own defaults (30s and 100). That is why the schema types them `["string","null"]` and `["integer","null"]` and doesn't list them in `required`.
> - **Rendering:** `pollInterval` goes through `quote`. `batch` goes through `int64 | quote`, so large values don't turn into `1e+06`.
> - **Validation:** `pollInterval` has a Go-duration `pattern` (`2x` fails, naming `/worker/pollInterval`). `batch` has `minimum: 1` (`0` fails, naming `/worker/batch`). The worker still checks both itself.
> - **`worker` map:** `values.yaml` keeps `worker: {}` and the schema lists `worker` in the root `required`. Without them, `--set worker=null` would hit a nil-pointer error in the template instead of a message naming the key.
> - **`queue.url` tidy-up:** I removed nothing. The chart's `required` and the schema's `required: ["url"]` stay, because the schema alone doesn't reject `""`. I also left the `WORKER_QUEUE_URL` check in `cmd/worker/main.go`, because the chart's check doesn't run for a deployment that doesn't use the chart or that renders with `--skip-schema-validation`. If you meant another cleanup, tell me which one.
> - **Release note:** No breaking change. Existing values files render the same, and the new env entries appear only when an operator sets the keys.
