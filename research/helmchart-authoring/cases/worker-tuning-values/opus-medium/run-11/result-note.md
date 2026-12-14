I added `worker.pollInterval` and `worker.batch` to the chart. On the `queue.url` tidy-up I removed nothing, because nothing turned out to be redundant; the reasoning is in the message below. The changes are in the working tree only, nothing is committed. All 21 cases in the new render test pass, and `helm lint` and the skill's `check-chart.mjs` report no findings.

---

**Message for the reviewer**

**chart: add `worker.pollInterval` and `worker.batch` (WORKER_POLL_INTERVAL, WORKER_BATCH)**

Operators can now set how often the worker polls and how many messages it takes at a time.

- **`values.yaml`**: the new `worker` map has both keys, and both default to `null`. When a key is null, the chart writes no env entry for it, so the worker uses its own defaults (30s and 100). Installs that don't set the keys render the same manifest as 2.3.0. The comments say when to change each value and what goes wrong with a bad batch size: messages get redelivered and processed twice.
- **`values.schema.json`**:
  - `pollInterval` must be a string or null and must look like a positive Go duration. The pattern was checked against `time.ParseDuration` on 22 samples; it accepts the leading `+` that Go accepts and rejects `0s`.
  - `batch` must be an integer of at least 1, or null.
  - `worker` rejects unknown keys, so a typo like `worker.batchSize` fails the render.
- **`templates/deployment.yaml`**: each entry is written only when the key is set. `batch` goes through `int64 | quote`, so a batch of 1000000 in a values file renders as `"1000000"` instead of `1e+06`. Both keys are read as `(.Values.worker).x`, so an upgrade with `--reuse-values` from 2.3.0, whose values have no `worker` map, still renders.
- **`test/chart-render.sh`** (new; needs helm and jq, no cluster): it checks that:
  - null or missing keys produce no env entry;
  - set values reach the manifest unchanged;
  - wrong values fail with the schema error at the right key;
  - an unknown key under `worker` fails;
  - the existing `queue.url must be set` guard fires with `--skip-schema-validation` (it had no test before).

**Why nothing was removed for the `queue.url` change:**
- **The worker's own `WORKER_QUEUE_URL` check stays.** Deployments that don't use the chart, or that render with `--skip-schema-validation`, rely on it.
- **The `required` in the template stays.** It is what actually rejects an empty URL: the schema's `required: ["url"]` is satisfied by the `""` default in `values.yaml`.

**Not addressed:**
- A duration larger than Go can hold (about 292 years, e.g. `9999999999h`) passes the schema. The worker then exits at start with a clear error.
- This is an addition with no breaking change: no release-note action is needed for existing installs.
