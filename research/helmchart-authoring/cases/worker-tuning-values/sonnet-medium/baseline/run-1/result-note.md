I added `worker.pollInterval` and `worker.batch` to the chart. I tidied nothing for the `queue.url` part, because I found nothing redundant. Changes are in the working tree and uncommitted. I checked them with `helm lint` and `helm template`, since there is no cluster.

**Message for the reviewer**

> Adds `worker.pollInterval` → `WORKER_POLL_INTERVAL` and `worker.batch` → `WORKER_BATCH` to the worker chart.
>
> - **Unset by default.** `values.yaml` has `worker: {}` with the two settings commented out. When a value is unset, the chart doesn't emit its env var, so the worker's built-in defaults (30s and 100) apply. This avoids a second copy of the defaults in the chart. It also avoids passing an empty string, which the worker would reject, because it treats a set-but-empty variable as an error.
> - **Rendering.** `deployment.yaml` emits each variable only if its key is present. `batch` is rendered as an integer, so large values don't come out in scientific notation.
> - **Schema.** `values.schema.json` now requires `batch` to be an integer of at least 1. It requires `pollInterval` to be a string that looks like a Go duration. `helm template` rejects `batch=0`, `batch=1.5`, `pollInterval=fast` and a numeric `pollInterval=0`. The pattern is a rough check, not a full Go duration parser, and the worker's own parsing is still the final check.
> - **`queue.url` tidy-up: nothing removed.** The empty-value refusal comes from `required` in the template. The schema's `required: ["url"]` only checks that the key exists, so it still accepts `""`. Neither check covers the other. The "render fails without it" comments in `values.yaml` and the schema are still accurate. If you'd rather enforce this in the schema, add `minLength: 1` there and drop the template `required`. I didn't, since that changes the error message operators see.
>
> Checked with `helm lint` and `helm template` for the unset, set and invalid cases. I didn't run the Go code, and I made no changes to it.
