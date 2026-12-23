I added `worker.pollInterval` and `worker.batch` to the chart in the working tree, uncommitted. For the `queue.url` tidy-up I removed nothing: the only candidate isn't actually redundant (explained in the message below). The chart's own checker (`check-chart.mjs`) reports nothing before or after the change, `helm lint` passes, and the render checks below behaved as expected. I didn't add automated tests because the repo has none for the chart yet.

---

**Message for the reviewer**

**Chart: add `worker.pollInterval` and `worker.batch`**

These two values set `WORKER_POLL_INTERVAL` and `WORKER_BATCH` for the worker. Three files changed in `charts/worker`: `templates/deployment.yaml`, `values.yaml` and `values.schema.json`.

- **Unset by default.** Both keys default to `null`, and the schema also accepts `null`. When a key is unset, the template leaves its env entry out (tested with `kindIs "invalid"`), so the worker uses its own defaults of 30s and 100. Existing installs render exactly as before on upgrade, so there is no release-note item.
- **`worker.batch`** must be an integer of at least 1, which matches the worker's rule. It is written as `int64 | quote`, so a value of 1000000 from a values file renders as `"1000000"`, not `1e+06`.
- **`worker.pollInterval`** must be a string matching a pattern for Go durations. I checked the pattern against `time.ParseDuration` on 23 inputs:
  - Every value the worker accepts passes, including `.5s`, `+2h`, `3µs` and `1h2m3.5s`.
  - `30`, `1d`, `2x`, `-1s` and empty are refused at render.
  - **One known gap:** `0s` passes the render and the worker then exits at start ("not a positive duration"). The comment in `values.yaml` and the schema description say so.
- **Typos are caught.** `worker` is a closed object, so a misspelled key such as `pollintervall` fails the render instead of being silently ignored.
- **Rendering checked by hand:**
  - Default values give no new env entries.
  - Setting both keys adds both entries; setting either to `null`, or `worker` to `null`, adds none.
  - Each bad value fails with an error naming the key: `/worker/batch`, `/worker/pollInterval` or `/worker`.
  - An empty `queue.url` still fails with "queue.url must be set", with or without `--skip-schema-validation`.

**Why the `queue.url` tidy-up removes nothing.** The only candidate was the `WORKER_QUEUE_URL must be set` check in `cmd/worker/main.go`. I kept it on purpose:
- A deployment without the chart, or one rendered with `--skip-schema-validation`, runs none of the chart's checks. The worker's own check is the only thing that catches a missing URL there.
- The chart checks values at render time, earlier than the worker would. It doesn't replace the worker's check.

The chart's existing checks (the `required` in the template and the schema's `required: ["url"]`) were already there before this change, so nothing became redundant.

**Gap for follow-up.** The repo has no render tests for the chart, so the checks above were run by hand. Worth adding in CI: a render that expects "queue.url must be set", plus the null and wrong-type renders for the two new keys.
