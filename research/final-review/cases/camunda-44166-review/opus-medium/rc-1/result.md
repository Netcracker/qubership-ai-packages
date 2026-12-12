# Final review: `e3250e60..HEAD` (7 commits, one file: `.github/workflows/docker-build-helm-integration.yml`)

No task statement was given, so the claimed cases come only from the seven commit messages: *add saas e2e smoke tests for alwaysgreen*, *update versions*, *poll for conclusion*, *add timestamp for polling*, *add job timeout*, and two *fix linting*. The change is a CI configuration with no code, so the form uses the §2a analogues for a configuration. I ran `comment-drift.py`; it returned nothing because it doesn't parse YAML. I loaded `test-authoring` and `english-developer-style`. Line numbers below are in HEAD.

### Item 1: comments consistent with the code and with each other
I used the configuration analogue: every statement the file makes about itself or about another repository.

- **`:424` "Wait up to 40 min (80 x 30s)" is false.** `:356` adds `timeout-minutes: 20`, so GitHub cancels the job after at most 20 minutes, counting the checkout, token and dispatch steps. The loop never gets near 40 minutes. Each pass also makes up to three `gh api` calls with no timeout, so even without the job limit 80 passes would take more than 40 minutes. A reader would think the job tolerates a 40-minute downstream run. Request: make the comment and the loop count follow from the job timeout (see item 3). Substantive.
- **`:426` "Grab the first run created after the trigger event" is false.** The runs endpoint lists runs newest first, so `select(.created_at > …) | .id | head -n1` picks the most recent run after the timestamp, not the first. That changes which run is chosen when two PRs dispatch close together (item 3). Request: a comment that says it is the newest, or better, correlation by an ID (item 3). Substantive.
- `:1` and `:5`: the new description and name match the jobs now in the file.

The change coins no terms.

### Item 2: claimed cases covered
- *Add SaaS E2E smoke tests*: covered by the job `trigger-saas-e2e` (`:352`) and the dispatch at `:380`.
- *Update versions*: covered by the payload at `:391–394`.
- *Poll for conclusion*: covered by `:413–447`.
- *Add timestamp for polling*: covered by `:398–400` and `:416`.
- *Add job timeout*: covered by `:356`.
- *Fix linting*: covered by the quoting at `:400` and `:431–432`, and the loop variable `_` at `:425`.
- **Hunk no commit claims: `:84` adds `"slolatte"` to the AlwaysGreen author allowlist.** That changes who triggers the whole build, Helm deploy and SaaS dispatch on their PRs. No commit message mentions it, and it looks like scaffolding for testing this branch. Request: a sentence in the commit message that claims it, or move it to its own change or drop it. Substantive.
- The change adds no command for anyone to run (no page, help text or recipe).

### Item 3: boundaries, partitions, and the negative control
- **The run is matched by time and picks up other PRs' runs.** The timestamp is taken in its own step after the `curl` (`:398`, after `:380`). It is cut to whole seconds and compared with a strict `>` (`:428`).
  - A downstream run created in the same second as the timestamp, or before it, is skipped.
  - Every PR from the allowlist dispatches the same `event_type` to the same workflow file. So when two PRs run within the polling window, `head -n1` returns whichever run is newer, which may belong to the other PR. That PR's result then passes or fails this one.
  - The payload already carries `source_sha` and the image tag but nothing reads them back.
  - Request: take the timestamp before the dispatch, and match on an ID sent in `client_payload` that the downstream run echoes, such as a `run-name` containing `github.run_id`. If that isn't possible, say in the file that concurrent PRs can cross-match. Substantive.
- **The replaced wait fails later and prints less.** The old filter matched `.head_sha == github.sha`. A `repository_dispatch` run carries the target repository's commit, so it never matched and ended after the loop with "Timed out waiting…". The new wait has two faults where it is worse:
  - **The dispatch fails.** `curl` at `:380` has no `--fail`, so a 401/404/422 response exits 0. The loop then finds no run and prints nothing on each pass. After 20 minutes GitHub kills the job with its generic "exceeded the maximum execution time", and the `:446` message never appears.
  - **No matching run is found.** Same result: about 20 minutes of silence, then the generic cancellation.
  - Request: `curl --fail-with-body` (or a check of the HTTP status), a line printed on each pass with no match, and a loop deadline below the job timeout so that `:446` is what fails the job. Substantive.
- **The job timeout cuts the loop short.** Limits on this wait:
  - Job `timeout-minutes: 20` (`:356`). It encloses the wait, minus the earlier steps.
  - The loop's nominal 80 × 30 s, i.e. 40 minutes (`:424`–`:425`).
  - Each `gh api` call, which has no timeout of its own.

  The job limit fires first, so the loop bound has no effect. Nothing in the change shows how long `playwright_saas_pr_trigger_monorepo_8_9.yml` runs. If it usually takes more than about 18 minutes, this job always fails. Request: set one limit from the other (for example, loop count = (timeout − setup) / 30 s, or raise `timeout-minutes` above 40), plus a line or run that shows the downstream duration. Substantive.
- **A transient error fails the whole job (taste).** With `shell: bash` (`:56`), GitHub runs `bash -eo pipefail`. One failed `gh api` call at `:427` or `:431` (rate limit, 5xx) ends the step at once and reports a downstream failure that never happened. A retry on API errors would be my choice.
- **The version is fixed at 8.9 (taste).** A manual run with `helmRepositoryDirName: camunda-platform-8.8` still dispatches `c8Version: "8.9"` (`:389`) and polls the `_8_9` workflow (`:422`). The 8.9 assumption is not stated anywhere.
- **No negative control.** Nothing shows the job going red on a failed downstream run (`:439`) or on a timeout (`:446`). Only the happy path is implied (item 6).

### Item 3a: level, placement, and the environment
- **The CI-health step is not last.** `Observe build status` (`:402`) sits before `Wait for downstream workflow to finish` (`:413`). CLAUDE.md says "The last step of each GHA workflow job must submit CI health metrics". As placed, it records `job.status` before the wait, so a downstream failure or timeout never reaches CI health. The conftest rule (`conftest-unified-ci-rules.rego:173–179`) only checks that the step exists, so the gate does not catch this. Request: move it to the end. Substantive.
- The job sits beside its siblings in the same workflow, with `permissions: {}` and `timeout-minutes` as the repository requires.
- I could not run `actionlint` or `conftest`; neither is installed. `yq` parses the file and lists the steps in the order above.

### Item 4: names by content, not by position
- `:426` "the first run" refers to a position in a list, and it is the wrong position. It is reported once, under item 1.
- Nothing else.

### Item 5: the failure report
- The `:446` timeout message is never reached because the job timeout fires first, and the "no run yet" passes print nothing. Both are reported once, under item 3.
- `:438` and `:441` print the run ID and its conclusion, which is enough.

### Item 6: what the writer says it verified
- None of the seven commits gives a link to a workflow run or any other evidence of a run:
  - a successful dispatch and poll;
  - a red run on a failed downstream run;
  - a timeout.

  None is stated.

### Item 7: siblings of the change
- **Sibling dispatcher:** `trigger-c8run-e2e-tests.yml:41–47` uses the same `curl` with no `--fail`, but it does not wait, so only the `--fail` part of the item 3 finding applies there. It existed before this change, so it is not a finding here.
- **CI-health job names:** every other `job_name` in this workflow starts with `docker-build-helm-integration-` (`:95`, `:125`, `:184`, `:284`, `:315`); the new one is `trigger-saas-e2e` (`:408`). I would rename it to `docker-build-helm-integration-trigger-saas-e2e`. Taste.
- **Unused dependency:** `needs:` includes `format-identifier` (`:355`), but the job never reads its output. Taste.
- I found no other list of AlwaysGreen authors in the repository.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| "Wait up to 40 min" is false; the 20-minute job timeout fires first | Substantive | `docker-build-helm-integration.yml:424` | 1 |
| "first run" comment is false; `head -n1` takes the newest | Substantive | `docker-build-helm-integration.yml:426` | 1 |
| Allowlist adds `slolatte` with no commit claiming it | Substantive | `docker-build-helm-integration.yml:84` | 2 |
| Match by timestamp misses the run or picks another PR's run | Substantive | `docker-build-helm-integration.yml:398–428` | 3 |
| Failed dispatch goes unnoticed; job dies silently at 20 min | Substantive | `docker-build-helm-integration.yml:380`, `:425` | 3 |
| Loop bound and job timeout not set from each other | Substantive | `docker-build-helm-integration.yml:356`, `:424` | 3 |
| Transient `gh api` error fails the job under pipefail | Taste | `docker-build-helm-integration.yml:427` | 3 |
| `c8Version`/workflow file fixed at 8.9 while the Helm dir is an input | Taste | `docker-build-helm-integration.yml:389`, `:422` | 3 |
| CI-health step runs before the wait, not last | Substantive | `docker-build-helm-integration.yml:402` | 3a |
| `job_name` lacks the workflow prefix its siblings use | Taste | `docker-build-helm-integration.yml:408` | 7 |
| Unused `needs: format-identifier` | Taste | `docker-build-helm-integration.yml:355` | 7 |

Three checks could not be done: the drift script does not parse YAML, and `actionlint` and `conftest` are not installed.
