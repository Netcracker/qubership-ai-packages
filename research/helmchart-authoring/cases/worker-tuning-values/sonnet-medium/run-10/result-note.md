I added `worker.pollInterval` and `worker.batch` to the chart. I left the Go check on `WORKER_QUEUE_URL` in place, because removing it would break deployments that don't use the chart. Nothing is committed.

I rendered the chart with `helm template` for each of these cases:
- **Unset:** with both values at their `null` defaults, neither variable appears in the render.
- **Set:** with `10s` and `1000000`, they render as `"10s"` and `"1000000"`, and `1000000` does not turn into `1e+06`.
- **Null:** with both set to `null`, or with `worker=null`, neither variable appears.
- **Bad values:** a string batch, a batch of `0`, and `2x` for the interval are each rejected by the schema, with a message naming the key.
- **Empty URL:** the render fails with `queue.url must be set`.

`check-chart.mjs` finds nothing, and `go vet` is clean. I did not add a render test or a CI job, since the repository has none.

**Message for the reviewer**

> Add `worker.pollInterval` and `worker.batch` to the worker chart. They set `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - **Defaults:** both default to `null`. An unset value leaves the variable out of the Deployment, so the worker keeps its built-in defaults of 30s and 100. Upgrading changes nothing for existing installs.
> - **Schema:** `pollInterval` is a Go-duration string and `batch` is an integer of at least 1. Both accept `null`, so an operator can reset a value with `null` in a later values file. An invalid value fails the render and names the key.
> - **Zero duration:** a zero duration such as `0s` passes the schema pattern, and the worker then refuses to start. The key's comment and schema description say so.
> - **Rendering:** `batch` goes through `int64 | quote`, so large numbers don't print in exponent form. The lookups use `(.Values.worker).x`, so `worker: null` renders without a nil-pointer error.
>
> I deliberately did not remove the `WORKER_QUEUE_URL` empty check in `cmd/worker/main.go`. The chart's `required` and the schema only guard installs that use the chart. A deployment without the chart, or one that renders with `--skip-schema-validation`, depends on the application check. The chart can reject an empty `queue.url` earlier, but the application should still refuse to start without it.
>
> The only other thing the new `queue.url` check might make redundant is the chart's schema `required: ["url"]` on `queue`. I kept it because it catches a missing key, while the template's `required` catches an empty string.
