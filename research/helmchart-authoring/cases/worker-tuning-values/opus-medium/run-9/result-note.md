I added `worker.pollInterval` and `worker.batch` to the chart, but I didn't remove anything for the `queue.url` tidy-up, because nothing turned out to be redundant. Nothing is committed.

**Why nothing was removed for `queue.url`:**
- **The check in `cmd/worker/main.go` stays.** The `WORKER_QUEUE_URL must be set` check is the only one that runs when the worker is deployed without the chart, or when the chart is rendered with `--skip-schema-validation`. The chart refusing an empty URL earlier doesn't replace it.
- **The chart's two checks catch different mistakes.** The schema's `required: ["url"]` catches `queue.url=null`, which deletes the key. The template's `required` catches an empty string, which the schema lets through.

## Message for the reviewer

> **Chart: add `worker.pollInterval` and `worker.batch`**
>
> These new optional values set `WORKER_POLL_INTERVAL` and `WORKER_BATCH`. Both default to `null`. When a value is null the chart leaves its env entry out, and the worker uses its own default (30s and 100). The default render is the same as before, so existing installs don't change on upgrade and no release-note warning is needed.
>
> - **Schema:** `worker` is a new object that rejects unknown keys, so a typo like `pollnterval` fails the render with the key's name.
>   - `pollInterval` must be a string or null. A pattern matches Go's duration syntax, a second pattern requires a nonzero digit, and a leading `-` is refused.
>   - `batch` must be an integer of at least 1, or null.
> - **Template:** each entry is wrapped in `if not (kindIs "invalid" …)` and read as `(.Values.worker).x`, so `worker: null` also works. `batch` is written as `int64 | quote`, so 1000000 renders as `"1000000"` instead of `1e+06`.
> - **Not changed:** the app's empty-URL check and the schema's `required: ["url"]` both stay, for the reasons above.
>
> **Checks run** (not committed: the repo has no chart test setup yet):
> - Default render: no new env entries.
> - Both keys set: both entries render. `batch: 1000000` from a values file renders `"1000000"`.
> - Keys set to null, and `worker: null`: no new entries.
> - Each of these fails with an error at the right path: `batch` as `"2s"`, `0` and `1.5`; `pollInterval` as `30`, `"30"`, `"0s"`, `"-5s"`, `"10 s"` and `"a: #b"`; an unknown key under `worker`.
> - Empty `queue.url` still fails with `queue.url must be set`.
> - `helm lint` passes, and the skill's `check-chart.mjs` finds nothing, before or after the change. `go vet` and `go build` pass.
> - I checked the schema pattern against Go's `time.ParseDuration` plus the worker's "must be positive" check on 27 inputs. They agree on all but one: the schema never refuses a value the worker accepts. The exception is a value that rounds down to zero, like `0.1ns`. The schema accepts it, the worker then exits at start, and the key's comment and schema description say so.
>
> **Worth a look:**
> - The advice text in the descriptions (when to raise or lower each value, and the OOMKilled symptom for large batches) is generic. Please correct it if you know how this queue actually behaves.
> - Adding these render checks as a CI test would be a good follow-up.

The Go program for the duration comparison is at `/private/tmp/claude-501/-private-var-folders-hq-dhvxggnd1gv0fpmt8lg8xzkc0000gn-T-run-skill-case-gaes-vci-session/314f5622-0597-405e-a8c6-24c9ea3cc598/scratchpad/durcheck/main.go`.
