I've added `worker.pollInterval` and `worker.batch` to the chart, but I didn't remove anything for the `queue.url` cleanup: nothing I found is actually redundant (reasons below). Nothing is committed. I rendered the chart with `helm template` and ran `helm lint`, but with no cluster I couldn't deploy it.

**Message for the reviewer:**

> **chart: add `worker.pollInterval` and `worker.batch`**
>
> Operators can now set how often the worker polls and how many messages it takes per poll, through `worker.pollInterval` → `WORKER_POLL_INTERVAL` and `worker.batch` → `WORKER_BATCH`.
>
> - **Default is unset.** `pollInterval: ""` and `batch: null` leave the env var out entirely, so the worker uses its own defaults (30s, 100). The chart doesn't repeat those numbers, so it can't drift if the image changes them. Setting the var to an empty string instead would crash the worker, because it treats any set `WORKER_BATCH` as something to parse.
> - **Schema checks.** `pollInterval` must look like a Go duration (`10s`, `1h30m`, `1.5s`). `batch` must be an integer ≥ 1 or null. Bad input such as `batch=0`, `pollInterval=10` or `--set-string batch=5` now fails at `helm template`/`install` instead of crash-looping the pod. One gap: `0s` passes the pattern, but the worker still rejects it at startup with a clear message.
> - **Large batch values** go through `int64` in the template, so a batch from a values file like `2000000` renders as `"2000000"`, not `"2e+06"`.
> - **Checked by rendering:** default (no new vars), `pollInterval=10s` with `batch=50`, `1h30m`, `batch=1000000` via `--set`, a values file with `batch: 2000000, pollInterval: 1.5s`, and the three rejections above. An empty `queue.url` still fails with "queue.url must be set". `helm lint` passes.
>
> **Empty `queue.url` cleanup: no change, on purpose.** The `required` call in the template is what rejects an empty URL. I looked at the other two places that check it:
> - **`WORKER_QUEUE_URL must be set` in `cmd/worker/main.go`:** kept. The binary runs outside this chart too (locally, other manifests), and that check is its only protection there.
> - **`"required": ["url"]` in `values.schema.json`:** kept. It does nothing in practice, because `values.yaml` always provides `url: ""` and the schema doesn't reject empty strings, but removing it changes no behaviour. If we'd rather have the schema enforce this, the right change is adding `minLength: 1` and keeping `required` in the template for its clearer error message. I didn't do that here.

While testing, one of my shell commands accidentally created an empty `/tmp/x.yaml`; I deleted it. Nothing else outside the repo changed.
