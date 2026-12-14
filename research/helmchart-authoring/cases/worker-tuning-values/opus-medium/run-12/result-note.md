I've added `worker.pollInterval` and `worker.batch` to the chart. For the "tidy up" part I removed nothing: the only thing the new `queue.url` check duplicates is the worker's own check, and that one should stay. Nothing is committed. All 13 render tests pass, and the skill's chart checker and `helm lint` report nothing.

**Message for the reviewer:**

> **chart/worker: add `worker.pollInterval` and `worker.batch`**
>
> Operators can now set the worker's poll interval and batch size through the chart. They reach the worker as `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - **Default is null.** When a key is null, the chart leaves that variable out, and the worker uses its own default (30s, 100). The chart doesn't copy those numbers, so the worker stays the only place they're defined. Existing installs render exactly as before.
> - **Schema:** `batch` must be a whole number of at least 1 (or null). `pollInterval` must be a string that looks like a Go duration (or null). I checked the pattern against `time.ParseDuration`: it accepts every positive duration the worker accepts, including `.5s`, `+1h`, `µs`/`μs` and `us`. It only refuses things the worker refuses too, like `-1s`, `0`, `1d` or `30`. It can't refuse `0s`; the worker refuses that at startup, and the key's comment names the error it logs.
> - **`worker` is a closed object,** so a typo like `worker.batchSize` fails the render and names the key. The top level is still open, as it was before.
> - **The worker's check for an empty `WORKER_QUEUE_URL` in `cmd/worker/main.go` stays on purpose.** It's the only check that runs when the worker is started without the chart, or with `--skip-schema-validation`. I found nothing else the new `queue.url` check makes redundant, so this change removes nothing.
> - **Tests:** new `scripts/test-worker-chart.sh` (needs `helm` and `jq`, no cluster). It reads the rendered `env` back through Helm's YAML parser and covers:
>   - the defaults and explicit null (no entries)
>   - values passing through, including `1000000` from a values file, which renders in decimal and not as `1e+06`
>   - values of the wrong type, and out-of-range values, failing with the key's path
>   - an unknown key under `worker`
>   - the `queue.url` check, for empty and null
>   - a `queue.url` containing quotes, a backslash, `: ` and ` #`, which comes back unchanged
>
>   I broke the template on purpose twice (removed the null check on `batch`, then the `required` on `queue.url`), and the tests failed both times.
> - **Not done:** the repository has no CI, so nothing runs the script or the skill's chart checker automatically yet.

The new test script, `scripts/test-worker-chart.sh`, is a new file outside the chart, so it won't show up in `git diff`.
