I added `worker.pollInterval` and `worker.batch` to the chart. I removed nothing for the `queue.url` part, because nothing in the chart became redundant. Nothing is committed. `helm lint` and `helm template` pass, and the Go code is untouched.

**What changed**
- **`values.yaml`:** `worker.pollInterval` and `worker.batch` both default to `null`.
- **`templates/deployment.yaml`:** the chart sets `WORKER_POLL_INTERVAL` and `WORKER_BATCH` only when you set a value. Otherwise the worker keeps its own defaults (30s and 100). I did this so the chart doesn't carry a second copy of those defaults that could drift from `cmd/worker/main.go`.
- **`values.schema.json`:** the schema rejects bad values at render time. `batch` must be an integer of at least 1, and `pollInterval` must look like a Go duration such as `10s` or `1m30s`. The worker rejects the same bad values at startup, so this catches them earlier.

**Checks:** `--set worker.pollInterval=10s --set worker.batch=50` renders both env vars. `batch=0` and `pollInterval=abc` fail the schema. An empty `queue.url` still fails with "queue.url must be set". There is no cluster here, so I didn't deploy it.

**Why nothing was removed:** the guards around `queue.url` don't overlap.
- The `required` call in the template rejects an empty string.
- The schema's `required: ["url"]` rejects a missing or nulled key. For example, `--set queue.url=null` fails with "missing property 'url'". The template check doesn't catch that case.
- The `values.yaml` comment ("Required: the render fails without it") is still accurate.

---

**Message for the reviewer**

Adds `worker.pollInterval` and `worker.batch` to the chart. They map to `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.

- Both default to `null`, and the env vars are emitted only when set. The worker's defaults (30s and 100) stay in `cmd/worker` only.
- The schema validates `batch` as an integer of at least 1 and `pollInterval` as a Go duration.
- I didn't remove anything for the `queue.url` change. The template `required` (rejects an empty value), the schema `required` (rejects a missing or null key) and the values comment each still do something. If you had a specific leftover in mind, point me at it.
- Verified with `helm lint` and `helm template` for the default, set, invalid and empty-`queue.url` cases. Not deployed, since there is no cluster.
