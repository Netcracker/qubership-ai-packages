I added `worker.pollInterval` and `worker.batch` to the chart. On the `queue.url` cleanup I removed nothing, because nothing is actually redundant (reasoning below). The new render tests pass and the skill's chart checker reports no findings. Nothing is committed.

**Message for the reviewer**

> **chart: add `worker.pollInterval` and `worker.batch`**
>
> Operators can now set the worker's poll interval and batch size through the chart. They reach the worker as `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - **Unset means the worker's own default.** Both keys default to `null` in `values.yaml`. A null key leaves its env entry out, so the worker keeps its built-in 30s and 100. The chart doesn't copy those defaults, so it can't drift from them. With default values the render is identical to 2.3.0, so existing installs see no change on upgrade.
> - **Bad values fail the render and name the key.**
>   - `batch` must be an integer of at least 1. It is rendered through `int64 | quote`, so a value of 1000000 in a values file comes out as `"1000000"`, not `1e+06`.
>   - `pollInterval` is a string. The schema checks it with a pattern, and a new helper (`templates/_helpers.tpl`) checks it again so the guard still works with `--skip-schema-validation`. The helper fails with `worker.pollInterval="…" is not a positive Go duration`.
>   - I compared the pattern against Go's `time.ParseDuration` plus the worker's `d > 0` rule on 26 inputs. It agrees except in three edge cases the chart accepts and the worker still rejects at start: fractions below a nanosecond (`0.5ns`), durations that overflow (`9999999999h`), and values like `0.0000000001s` that round down to zero.
> - **`worker` is now required at the schema root**, so that `worker: null` gives a schema error naming `worker` rather than a nil-pointer error.
>
> **On "tidy up what the `queue.url` check makes redundant":** I deliberately removed nothing.
> - The only candidate is the `WORKER_QUEUE_URL must be set` check in `cmd/worker/main.go`. It stays because the chart can't stand in for it: a deployment that doesn't use the chart, or that renders with `--skip-schema-validation`, runs none of the chart's checks.
> - Inside the chart, the schema's `required: ["url"]` and the template's `required` catch different mistakes. Since `values.yaml` sets `url: ""`, the schema accepts an empty value and only the template `required` rejects it. Both stay.
>
> **Tests:** `test/chart-render.sh` (new, needs helm and jq, no cluster) checks:
> - Each guard by its own message, including `queue.url`, which had no test before.
> - That each key set to null leaves its env entry out.
> - That `queue.url` set to `a'b"c\d: #e` reaches the env var unchanged when the render is parsed as YAML.
> - Values set through `--set`, a values file, and `µs` units.
> - That the schema rejects `2s`, `0`, numeric and malformed durations.
>
> All 24 cases pass. `helm lint` and `check-chart.mjs` are clean. With and without `--set image.tag=2.4.0`, the default render is byte-identical to the base commit's.
>
> **Files:** `charts/worker/{values.yaml, values.schema.json, templates/deployment.yaml, templates/_helpers.tpl}`, `test/chart-render.sh`. Nothing is wired into CI yet; the repository has no CI config.
