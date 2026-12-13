I added both values to the chart and left the empty-`queue.url` check in the worker in place: I found nothing the chart's new check makes redundant. The change is in the working tree and not committed. It renders correctly in every case I tried, and the skill's chart checker reports no findings before or after.

**Message for the reviewer:**

> **chart/worker: add `worker.pollInterval` and `worker.batch`**
>
> Operators can now set how often the worker polls and how many messages it takes per poll. These map to `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - **Both default to `null`, and then the variable is left out of the Pod.** The worker keeps its own defaults (30s and 100), so existing installs render exactly as before and nothing changes on upgrade.
> - **`worker.batch`** must be a whole number of at least 1. It is written into the variable as decimal digits, so `1000000` doesn't come out as `1e+06`.
> - **`worker.pollInterval`** must be text (`"30"` with no unit fails, as does a bare number). A new helper in `templates/_helpers.tpl` checks it is a positive Go duration and names the key in its error. The schema also checks the format, so the mistake is caught even when the schema check is skipped. I compared the chart's check with Go's `time.ParseDuration` on 15 edge cases, such as `+0.5s`, `1µs`, `.5m`, `0s`, `0h0m`, `30` and `1d`. On every one, the chart and the worker accept or refuse the same value.
> - **`worker` is closed.** A misspelled key such as `pollIntervall` fails the render instead of being silently ignored.
> - Each key's comment in `values.yaml` and its schema description say what the default is and when to change it.
>
> **The empty-`queue.url` tidy-up removes nothing, on purpose.** The obvious candidate is the `WORKER_QUEUE_URL` check in `cmd/worker/main.go`. It stays because the chart's check only runs for installs made through the chart; anyone running the binary another way, or rendering with `--skip-schema-validation`, still relies on the worker refusing an empty address. Nothing else in the chart became redundant either: the template's `required` is what refuses an empty string, since the schema's `"required": ["url"]` only requires the key to be present. The `url: ""` in `values.yaml` documents the key.
>
> **Checked (no cluster; `helm template` with Helm v4.3.0):**
> - Defaults, and both keys set to null: no new variables.
> - `1m30s` / `1000000`, and `+0.5s` from a values file: rendered as set.
> - A later values file setting `batch: null` over an earlier `batch: 7` drops the variable.
> - Rejected by the schema, with the key's path: batch `"2s"`, batch `0`, pollInterval `30` as a number, and the misspelled key.
> - Rejected by the helper, also with `--skip-schema-validation`: pollInterval `0s`, `0h0m`, `2x` and `30`.
> - No `queue.url`: still fails with `queue.url must be set`.
>
> **Still missing:** the repository has no render-test harness, so these checks were run by hand and aren't saved as tests. They should become CI tests.

The changes are in `charts/worker/values.yaml`, `charts/worker/values.schema.json`, `charts/worker/templates/deployment.yaml` and a new `charts/worker/templates/_helpers.tpl`.
