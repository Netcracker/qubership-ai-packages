I added `worker.pollInterval` and `worker.batch` to the chart. For the "tidy up" part, I removed nothing: the only thing the new `queue.url` check looks like it makes redundant is the worker's own `WORKER_QUEUE_URL` check, and that one has to stay. Nothing is committed. The new render tests, the skill's chart checker, `helm lint` and `go vet` all pass; nothing was installed on a cluster.

**Message for the reviewer:**

> **chart/worker: add `worker.pollInterval` and `worker.batch`**
>
> Operators can now set how often the worker polls and how many messages it takes per poll. The values reach the worker as `WORKER_POLL_INTERVAL` and `WORKER_BATCH`.
>
> - **Default is unset.** Both keys are `null` in `values.yaml`. When a key is unset, the chart leaves its variable out and the worker uses its own default (30s, 100). The defaults live only in `cmd/worker`, so they can't drift apart. Existing installs render exactly as before, so nothing changes on upgrade.
> - **`batch`** must be a whole number of at least 1, or null; the schema enforces this.
> - **`pollInterval`** must be a string or null in the schema. A new helper in `templates/_helpers.tpl` checks that it is a positive Go duration and fails the render with a message naming `worker.pollInterval`. The check also runs when the schema is skipped. I compared it with `time.ParseDuration` on about 30 inputs. It never refuses a value the worker accepts. It does let through values below one nanosecond and values too large for a Go duration, which the worker then refuses at startup.
> - **`worker` map:** it rejects unknown keys, so a typo like `worker.poll` fails the render instead of being ignored.
> - **No tidy-up:** the chart's `required` on `queue.url` doesn't make the worker's `WORKER_QUEUE_URL` check redundant. Anyone who runs the worker without the chart, or renders with `--skip-schema-validation`, has only the worker's check. Nothing else in the chart became redundant either: the schema's `required: ["url"]` and the template's `required` catch different things (a missing key and an empty one).
> - **Tests:** `test/worker-chart.sh` needs helm and jq, but no cluster. It parses the rendered YAML and checks that:
>   - the defaults and null values render no variable;
>   - values pass through exactly, including `300µs`, `+10s`, and `1000000` written in a values file (no `1e+06`);
>   - wrong types and unknown keys are rejected by the schema;
>   - the duration check and the existing `queue.url` check each fail with their own message when schema validation is skipped.
>
>   It isn't wired into CI yet.
> - **Not fixed, already there before this change:** if `image.repository` or `image.tag` is unset, the image renders as `<nil>`. It's out of scope here.

Files changed:
- `charts/worker/templates/deployment.yaml`
- `charts/worker/templates/_helpers.tpl` (new)
- `charts/worker/values.yaml`
- `charts/worker/values.schema.json`
- `test/worker-chart.sh` (new)
