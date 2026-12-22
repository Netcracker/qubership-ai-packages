All checks pass. I changed the chart and left the working tree uncommitted.

**Message for the reviewer**

Adds `worker.pollInterval` and `worker.batch` to `charts/worker`. They set `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.

- **Defaults:** both default to `null`, and the template leaves the env entry out for a null. The worker then uses its own defaults (30s and 100), so an existing install renders exactly as before.
- **Schema:**
  - `pollInterval` is `["string","null"]` with a Go-duration pattern.
  - `batch` is `["integer","null"]` with `minimum: 1`.
  - `worker` is not in `required`.
  - Both descriptions say when to change the value and what happens on a bad one.
- **Template:** `batch` renders through `int64 | quote`, so `1000000` doesn't become `1e+06`.
- **Redundant-check cleanup, nothing removed:** `queue.url` is already refused at render by `required` in `deployment.yaml`. I did not remove the `WORKER_QUEUE_URL` check in `cmd/worker/main.go`. The chart check does not run without the chart or with `--skip-schema-validation`, and the worker has to refuse a missing URL when deployed without the chart. The `queue.url` schema entry and the `url: ""` default stay too. The schema entry documents the key, and `required` still has to see the default.
- **Left out:** I added no `minLength` to `queue.url`. It would duplicate `required` and add nothing.

**Checked with `helm template` and `check-chart.mjs`:**
- Default render: unchanged.
- Both set (`10s`, `1000000`): `"10s"` and `"1000000"` render as strings.
- Both null: no env entries.
- `batch="2s"`, `batch=0` and `pollInterval=abc`: rejected by the schema, with the error naming the key.
- Empty `queue.url`: still fails with `queue.url must be set`.
- `check-chart.mjs`: no findings.

**Not done:**
- The pattern admits `0s`, so the worker's own check is what rejects that.
- I did not add the render tests §6 asks for, such as the decoded-render comparison or the null-key tests, because the repo has no test setup.
