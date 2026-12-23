I added `worker.pollInterval` and `worker.batch` to the chart, and its render tests pass. For the "tidy up" part I removed nothing: the worker's own check for an empty `WORKER_QUEUE_URL` is the only thing the chart's check overlaps with, and it should stay. Nothing is committed.

**Message for the reviewer:**

---

**chart/worker: add `worker.pollInterval` and `worker.batch`**

Operators can now set how often the worker polls the queue and how many messages it takes at a time:

```yaml
worker:
  pollInterval: 1m30s   # → WORKER_POLL_INTERVAL
  batch: 250            # → WORKER_BATCH
```

- **Both keys default to `null`.** While a key is unset, the chart adds no environment variable for it and the worker uses its own defaults (30s, 100). Existing installs render exactly as before, so this is not a breaking change.
- **`pollInterval`:** the schema types it as a string or null. A check in `templates/_helpers.tpl` fails the render with an error naming the key unless the value is a positive Go duration. I compared that check with `time.ParseDuration` plus the worker's `d > 0` rule on 32 inputs. The chart never refuses a value the worker accepts. It does let through a few the worker rejects at start: sub-nanosecond values like `0.5ns`, and values too large for a duration like `9999999999h`.
- **`batch`:** the schema types it as an integer or null, at least 1, and it is written into the environment variable as a decimal string. A value of `1000000` in a values file renders as `1000000`, not `1e+06`.
- **The `worker` object rejects unknown keys**, so a typo such as `pollinterval` fails the render instead of being silently ignored.

**What I deliberately left alone:** the request said the chart now refuses an empty `queue.url` and to tidy up what that makes redundant. The only overlap is the worker's own `WORKER_QUEUE_URL must be set` check in `cmd/worker/main.go`. I kept it: anyone who runs the worker without this chart, or renders it with `--skip-schema-validation`, gets none of the chart's checks. Inside the chart nothing became redundant either; `url: ""` stays in `values.yaml` because it documents the key.

**Tests:** I added `scripts/test-chart.sh`, which needs `helm` and `jq` but no cluster. It parses each render with Helm's own YAML reader and checks:
- each new key is left out when unset, `null`, or when `worker` itself is `null`;
- set values arrive unchanged, including `+1.5h`, `.5s` and `100µs`;
- the `queue.url` check fails when the URL is unset or empty, and a URL containing awkward characters (`a'b"c\d: #e`) arrives intact;
- wrong types and out-of-range values are refused by the schema, and also by the duration check alone when the schema is skipped.

All of these pass. `helm lint`, the skill's `check-chart.mjs` (clean before and after the change), and `go vet` / `go build` also pass. The script isn't wired into CI because the repository has no CI yet.

Untested: no install on a real cluster, since none was available.

---

Files changed:
- Modified: `charts/worker/templates/deployment.yaml`, `charts/worker/values.yaml`, `charts/worker/values.schema.json`
- New: `charts/worker/templates/_helpers.tpl`, `scripts/test-chart.sh`
