I added `worker.pollInterval` and `worker.batch` to the chart, and removed nothing for the `queue.url` tidy-up: on inspection, nothing it touches is redundant. The new render tests all pass (21 of 21), as do the skill's chart check, `helm lint` and `go vet`. Nothing is committed.

**Why the tidy-up removed nothing.** The only candidate was the worker's own `WORKER_QUEUE_URL must be set` check in `cmd/worker/main.go`. That check still covers anyone who runs the worker without the chart, or renders the chart with `--skip-schema-validation`, so the chart's check doesn't replace it. I also kept the template's `required "queue.url must be set"`. It is what actually refuses an empty URL: the schema only requires the key to be present, and `values.yaml` sets it to `""`, which the schema accepts. The values comment "the render fails without it" is still accurate. If you had something else in mind as redundant, tell me what it is.

Here is the message for the reviewer:

---

**chart(worker): add `worker.pollInterval` and `worker.batch`**

Operators can now set the worker's poll interval and batch size, which reach the worker as `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.

- **Defaults:** both keys default to `null`, and then the chart leaves the variable out entirely. The worker keeps its own defaults of 30s and 100, so an upgrade with existing values files renders exactly as before.
- **`batch`:** the schema type is `["integer", "null"]` with `minimum: 1`. It is rendered with `int64 | quote`, so a value like `1000000` from a values file doesn't come out as `1e+06`.
- **`pollInterval`:** the schema type is `["string", "null"]`. A new helper in `templates/_helpers.tpl` checks the text against Go's duration format and fails with a message naming the key on anything that isn't a positive duration.
- **The duration check against Go:** I compared it with `time.ParseDuration` plus the worker's `d > 0` rule on 32 edge cases. They agree on all but three, and in those the chart accepts something the worker then rejects at startup with its own error: sub-nanosecond values (`0.5ns`) and overflow (`9999999999h`). The chart never refuses a value the worker accepts.
- **Closed `worker` object:** the schema sets `additionalProperties: false` on `worker`, so a typo like `worker.batchSize` fails the render instead of being silently ignored.
- **Docs:** the comments in `values.yaml` and the schema descriptions say what each default does, when to change it, and what goes wrong with a bad value.
- **`queue.url`:** no change; the reason is above.

**Tests:** I added `test/chart-render.sh` (needs `helm` and `jq`, no cluster). It reads the rendered YAML back and covers:
- both keys left at their defaults or set to `null` (no env entry), and set values reaching the env unchanged, including `500µs` and `1000000`;
- the schema rejecting wrong types, a batch of 0, and unknown keys;
- the duration check's messages, with schema validation skipped;
- the existing `queue.url` check, which had no test, plus a URL containing quotes, a backslash, `: ` and ` #` coming through intact.

**Not done:**
- The chart version is still 2.3.0. The change only adds keys, so it fits a minor bump whenever the next release is cut.
- There is no CI in the repo, so nothing runs `test/chart-render.sh` automatically yet.

---

New files:
- `charts/worker/templates/_helpers.tpl`
- `test/chart-render.sh`
