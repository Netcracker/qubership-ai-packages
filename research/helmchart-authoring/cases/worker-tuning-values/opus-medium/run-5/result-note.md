I added `worker.pollInterval` and `worker.batch` to the chart. I didn't remove anything for the empty `queue.url` change, because the only candidate was the worker's own check and that one has to stay. Nothing is committed. The new render test passes all 14 cases, and the skill's chart checker, `helm lint`, `go vet` and `go build` all pass.

**Message for the reviewer:**

> **chart: add `worker.pollInterval` and `worker.batch`**
>
> Operators can now set how often the worker polls (`WORKER_POLL_INTERVAL`) and how many messages it takes at a time (`WORKER_BATCH`).
>
> - **Default is no change.** Both keys are `null` in `values.yaml`. When a key is unset or null, the chart leaves its variable out of the Deployment and the worker keeps its own defaults (30s, 100). The worker stays the one place those defaults are defined, and existing installs render exactly as before.
> - **Bad values fail at render and name the key:**
>   - `pollInterval` must be a string (`pollInterval: 30` is refused). A new helper in `templates/_helpers.tpl` checks that it is a positive Go duration, so that check still runs with `--skip-schema-validation`. I ran the pattern and `time.ParseDuration` side by side on 27 inputs: the chart never refuses a value the worker accepts. A few values the worker refuses still get through the chart (`0s`, durations too large to parse), and the worker rejects them at start.
>   - `batch` must be an integer from 1 to 2^53.
>   - `worker` is a closed object, so a typo such as `worker.batchSize` fails the render instead of being silently ignored.
> - **`queue.url` tidy-up: nothing removed, on purpose.** The only check the chart's empty-`queue.url` refusal duplicates is `WORKER_QUEUE_URL must be set` in `cmd/worker/main.go`. I left it: the chart's check runs only for installs made through the chart, so the worker still needs its own for runs outside it. Nothing in the chart itself was redundant.
> - **Tests:** new `scripts/test-chart.sh` (needs helm and jq, no cluster). It covers:
>   - defaults and null values producing no variable;
>   - set values reaching the environment as set, read back with Helm's own YAML parser;
>   - wrong types and out-of-range values failing on the key's name;
>   - the duration check and the `queue.url` requirement with the schema skipped.
>
>   If the duration check's `fail` is removed, its two tests fail, so they would catch that. Nothing runs the script yet; there's no CI in the repository to add it to.
