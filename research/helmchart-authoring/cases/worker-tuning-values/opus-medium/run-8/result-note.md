I added `worker.pollInterval` and `worker.batch` to the chart. For the `queue.url` cleanup I removed nothing: the only thing that looked redundant is a check worth keeping (below). Nothing is committed. The new render tests in `scripts/test-chart.sh` all pass, and the skill's `check-chart.mjs` reports no findings.

Message for the reviewer:

---

**chart: add `worker.pollInterval` and `worker.batch`**

Operators can now set the worker's poll interval and batch size. The chart passes them as `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.

- **Defaults:** both keys default to `null`. When a key is null or missing, its environment variable is left out and the worker uses its own default (30s and 100). Existing installs render exactly as before.
- **`worker.pollInterval`:** the schema accepts a Go duration. A helper in `templates/_helpers.tpl` also checks that the value is a positive duration and fails the render naming the key, so the check still runs with `--skip-schema-validation`.
  - I compared the pattern with `time.ParseDuration` on about twenty samples (`+5s`, `.5s`, `0s1ms`, `µs`/`μs`, `-5s`, `0s`, `1e3s`, …). It accepts exactly the values the worker accepts, so the chart never refuses a value the worker would take.
- **`worker.batch`:** the schema accepts a whole number of 1 or more, or null. It renders through `int64`, so `1000000` comes out as `1000000` rather than `1e+06`.
- **`worker` is a closed object:** a misspelled key such as `worker.pollinterval` fails the render instead of being silently ignored. Nothing existed under `worker` before, so this breaks no current values file.
- **Comments:** the comments in `values.yaml` and the schema descriptions say when to change each value and what happens when it is wrong.

**`queue.url` cleanup: nothing removed, on purpose.** The only thing the chart's refusal of an empty `queue.url` makes look redundant is the `WORKER_QUEUE_URL must be set` check in `cmd/worker/main.go`. I kept it. The worker can be deployed without this chart, or rendered with `--skip-schema-validation`, and then that check is the only one left. Inside the chart, the template's `required` is the only check that rejects an empty URL. The schema can't do it because `values.yaml` defaults the URL to `""`, so it stays too.

**Tests:** `scripts/test-chart.sh` needs `helm` and `jq`, and no cluster. It lives outside the chart so it isn't packaged. It decodes the render with Helm's own YAML reader and covers:
- the default render;
- setting the keys from a values file and from `--set`;
- `null` overriding a values file, and a missing `worker` map;
- the error messages for wrong types, an invalid or zero duration (with and without the schema), a batch below 1, an unknown key, and an unset `queue.url`.

As a check on the tests themselves, I removed the `if` around the batch entry: the tests then failed on a stray `WORKER_BATCH: "0"`.

**Not done:**
- No CI runs `scripts/test-chart.sh` yet. The repo has no CI to hook it into.
- `worker.batch` has no template guard for renders that skip the schema. With `--skip-schema-validation`, a non-numeric batch renders as `"0"`, and the worker refuses it at startup with `WORKER_BATCH="0" is not a positive integer`.
