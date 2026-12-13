I added `worker.pollInterval` and `worker.batch` to the chart. I left the `queue.url` checks alone, so the tidy-up changed nothing. Nothing is committed.

I rendered the chart with `helm template` and ran `check-chart.mjs`, which reported no findings. The repo has no chart test suite, so these were manual renders and I added no tests.

- **Renders:**
  - Both keys at their default of null leave out `WORKER_POLL_INTERVAL` and `WORKER_BATCH`, so the worker keeps its own defaults of 30s and 100.
  - Setting `10s` and `1000000` renders `"10s"` and `"1000000"`.
  - Setting a key to `null` also leaves its variable out, and so does `--set worker=null` with `--skip-schema-validation`.
- **Rejections:** `pollInterval=2`, `batch=0` and `batch="x"` each fail the render with a schema error naming the key. An empty `queue.url` fails with "queue.url must be set".

**Message for the reviewer:**

> Adds `worker.pollInterval` and `worker.batch`, which render to `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - Both default to null in `values.yaml`, and the template leaves the env entry out when the key is unset. The worker's own defaults (30s and 100) stay in one place, the application. The template reads the keys through `(.Values.worker)`, so a values file with no `worker` map still renders.
> - The schema types `pollInterval` as `["string", "null"]` with a Go-duration pattern. It types `batch` as `["integer", "null"]` with `minimum: 1`. A bad value fails the render naming the key. The worker also validates both values at start, so a deployment that skips the schema still gets an error from the worker.
> - **`queue.url` tidy-up: no change.** The `required` in the template is the only check that catches an empty `queue.url`. The schema lists the key but has no `minLength`, and `values.yaml` defaults it to `""`, so the schema never rejects an empty value. I also kept the `WORKER_QUEUE_URL` check in `cmd/worker/main.go`. A chart check doesn't replace the application's own, and the worker runs without the chart or with `--skip-schema-validation`. If you want the schema to reject an empty `queue.url` too, that's a `minLength: 1` on the key. It would be an addition, not a cleanup.
> - Not breaking: both keys are new, and leaving them unset renders exactly what the chart rendered before. No release note is needed.
> - There are no render tests in the repo, so I checked by hand with `helm template` as described above.
