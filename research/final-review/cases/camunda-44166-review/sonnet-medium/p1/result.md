# Final review: `e3250e60..HEAD` (seven commits, one file: `.github/workflows/docker-build-helm-integration.yml`)

**Inputs.** No task statement was handed over, so the claimed cases come from the commit messages and the workflow's own `# description:`/`name:` header. The commits are "add saas e2e smoke tests for alwaysgreen", "update versions", "poll for conclusion", "add timestamp for polling", "add job timeout" and two "fix linting". No pull request title, description or merge base was handed over, so the pull-request reading is not done.

**Change type.** This is a configuration change with no code, so I used the §2a analogues. The drift script was not run because the file has no members. I did not read `docs-page-authoring` or `apm-authoring` in full, because the change is a workflow and not a docs page, skill or instruction file. I opened `english-developer-style` only to confirm its section list. `actionlint` and `conftest` are not installed here. I only ran `yq` to list the new job's steps. I did not run the workflow.

## Item 1: Comments consistent with the code and with each other (analogue: statements the file makes about itself and other files)

- **Header description and name.** The `# description:` and `name:` now say the workflow "runs Helm integration and E2E tests" and "triggers SaaS E2E smoke tests". The new job does trigger them, so both hold. `git grep` finds no other file that uses the old workflow name or file name, so the rename leaves nothing stale.
- **Finding A (substantive), `docker-build-helm-integration.yml:419`.** The comment says `# Wait up to 40 min (80 x 30s)`, but the job has `timeout-minutes: 20` (line 356). The job is killed at 20 minutes, so the 40-minute wait and the `Timed out waiting…` branch can never run. Plus API time, the loop is longer than 40 minutes anyway. Request: make the loop 20 minutes or less to match the job (about 36 iterations, with margin for API latency), or raise the job timeout above the loop, and fix the comment to match.
- **Finding B (substantive), `docker-build-helm-integration.yml:408` and `:414`.** The commit message and the comment at line 421 say the step "grabs the first run created after the trigger event". The code takes the first row of a list that GitHub returns newest first. So it takes the newest run of the downstream workflow created after `$TRIGGER_TIME`, with no check that the run belongs to this dispatch. The echo "triggered after $TRIGGER_TIME" is also a claim the code does not check. Request: correlate on something unique to this dispatch, such as a run name or input carrying `source_sha`, or reword the comment to say what it does.
- **Terms.** No coined terms.
- **Added inline comments.** None restates a callee. An uncommented expression a reader would find arbitrary is `"c8Version": "8.9"`, which is hardcoded next to the `helmRepositoryDirName` default `camunda-platform-8.9`. This is taste. A comment should say whether the two must move together.

## Item 2: Claimed cases covered

Claimed cases and the check that covers each:

| Claim | Covering check |
| --- | --- |
| The downstream SaaS smoke workflow is dispatched with the built image tag as `zeebeVersion` | None. The dispatch curl has no `-f`, so an HTTP 4xx from the API leaves the step green. |
| The job waits for the downstream run and fails when that run fails | None. No run of the failure path or the timeout path is recorded. |
| A job timeout is set | Line 356, but it contradicts the wait loop (Finding A). |
| `slolatte` is added to the actor allowlist | Line 84, claimed only by the author name on the commits. No commit message says so. |

- **Command lines.** The `curl` dispatch and the `gh api` calls are commands the change tells CI to run. No script, build target or CI job runs the same commands elsewhere, so each is `none`. The outcome of the `curl` depends on the HTTP status it ignores. That is Finding C.
- **Finding C (substantive), `:377-396`.** `curl -X POST` without `--fail-with-body` or a status check exits 0 on a 401, 403 or 404, for example when the app token lacks access to `c8-cross-component-e2e-tests`. No run is created, and the job then spends its whole timeout polling. Request: add `--fail-with-body` and `-sS`, or check the HTTP status, and say what that run prints on a rejected dispatch.
- **Finding D (substantive), `:398-401`.** `trigger_time` is taken after the dispatch curl. A downstream run that GitHub creates in the seconds between the dispatch and the next step has `created_at` earlier than the timestamp and is filtered out by `select(.created_at > …)`. The loop then never finds it and times out. The comparison is also a string comparison at one-second resolution. Request: capture the timestamp before the dispatch, with a small backward margin. Combine it with the correlation of Finding B.
- **Finding E (substantive), `:403-411`.** The `Observe build status` step sits before `Wait for downstream workflow to finish`. The repository rule is that it is the last step of each job so that `job.status` reflects the whole job. As written it always reports `success`, even when the wait fails or times out. Request: move it to the last position, which keeps the `if: always()`.
- **Unclaimed hunks.** The `slolatte` allowlist entry and the `needs: [... format-identifier]` on the new job have no sentence that claims them. `format-identifier`'s output is not used by the job, so the dependency delays the job for no reason. This is taste for the dependency. The allowlist entry needs one sentence in the commit message or description that claims it, so it is substantive but minor.

## Item 3: Boundaries, partitions, and the negative control

Partitions of the wait: the downstream run succeeds, fails, never appears, or is already completed from an earlier dispatch. No evidence for any of them is in the change, and no negative control exists. The two cases that would show the defects above are:

1. A dispatch that is accepted while an unrelated run of the same workflow is newer (other PRs share `repository_dispatch`).
2. A dispatch rejected by the API.

- **Slowest-fault count.** The loop is up to 80 attempts of 30 s sleep plus three `gh api` calls, unbounded by a per-call timeout. By line 356, the job ends at 20 minutes in any case. The wait cannot overrun, but its own timeout message is dead code (Finding A).
- **Concurrency.** `cancel-in-progress: true` cancels this workflow's run for a new commit but does not cancel the downstream run already started. The next run of this job can then match the previous run of the downstream workflow if its `created_at` is later than the new trigger. That follows from Finding B and needs the same fix.
- **Pre-existing state.** The downstream workflow `playwright_saas_pr_trigger_monorepo_8_9.yml` and the event type `run-saas-generation-smoke` live in another repository and are not checked here. I could not read that repository. Request: a line in the description confirming that the file and event name exist there, and a run showing the match.

## Item 3a: Level, placement, and the environment

- No gate runs here (`actionlint` and `conftest` are not installed), which the repository requires for workflow changes. The commits "fix linting" suggest linting was run, but no output is carried.
- The new job lives in the existing workflow, beside the sibling jobs, with `permissions: { }`, `timeout-minutes` and a pinned `shell` default from the workflow level. That matches the repository rules.
- `generate-github-app-token-from-vault-secrets@main` is a floating reference; the repository's CI rules say to avoid new third-party actions. It is in the organization's own `infra-global-github-actions`, so this is taste.
- `# owner:` is present at the workflow header.

## Item 4: Names by content, not by position

none. The step names (`Get trigger timestamp`, `Wait for downstream workflow to finish`) name content. The commit subjects "fix linting" and "update versions" are position-free but vague; this is not a finding.

## Item 5: The failure report

- The wait step prints `Workflow run $RUN_ID status: $STATUS ($CONCLUSION)` each cycle, and on failure `Downstream workflow failed: $CONCLUSION` without the run URL. Request, substantive but small: print the run's `html_url` on failure so a reader can open the downstream run. Without it a failing job points nowhere.
- When no run was ever found, nothing is printed in the loop. The reader sees only silence for 20 minutes. Request: print a line such as "no run found yet" per cycle.

## Item 6: What the writer says it verified

No commit or description states a run of the new job: no green run, no red run for the failure path or the timeout. Nothing says the lint was run on the final file (`fix linting` twice suggests a loop with an external linter). I did not run anything to supply it.

## Item 7: Siblings of the change

- **Observe step.** All other jobs place `Observe build status` last. The new job is the only one that does not (Finding E).
- **Sibling members.** The run-condition allowlist is one list, in one place. A search for `ce-dmelnych` finds only this file, so no other list is missed.
- **Job timeouts.** The sibling jobs have timeouts of 1, 5, 15 and 30 minutes. The new job uses 20 minutes. The downstream SaaS E2E suite's duration is not stated, so I could not check that 20 minutes is enough for its run. The cap on the wait is the job timeout, which makes Finding A decisive.
- **Version values.** The change from alpha tags to `SNAPSHOT` (commit `be150d28`) removes pinned versions. The dispatch now depends on whatever `SNAPSHOT` resolves to downstream. The commit message "update versions" does not say so. Taste: the message could name the change.
- **Old name.** No other file refers to the old workflow name.

## Item 8: Cases added at one site

`--history` is not applicable (no code). The workflow's wait step changed in three commits: poll for conclusion, add timestamp for polling, add job timeout. The first two each added handling to the same decision: how to find the right downstream run. Property: "the run that belongs to this dispatch". Inputs the list does not name:

1. A concurrent run from another PR created after the timestamp: the loop takes it, because it is the newest (Finding B).
2. A run created in the second between the dispatch and the timestamp: the loop misses it (Finding D).

Both inputs get the wrong answer, so this is substantive. The commits whose cases they bypass are `7e66e244` (the first poll) and `863daee5` (the timestamp filter). Request: compute the match in one place that identifies the run by something that is unique to the dispatch, with the timestamp taken before the dispatch, instead of another case on the time filter.

## Added instructions

Not a skill or an instruction file, so no table.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A: wait comment says 40 min but the job timeout is 20 min, so the timeout branch is dead | Substantive | `docker-build-helm-integration.yml:356`, `:419` | 1 |
| B: "first run created after the trigger" is the newest run of that workflow, not necessarily this dispatch's | Substantive | `docker-build-helm-integration.yml:414`, `:421` | 1, 8 |
| C: dispatch `curl` ignores HTTP errors, so a rejected dispatch leaves the step green | Substantive | `docker-build-helm-integration.yml:377-396` | 2 |
| D: timestamp is taken after the dispatch, so a fast downstream run is filtered out | Substantive | `docker-build-helm-integration.yml:398-401` | 2, 8 |
| E: `Observe build status` runs before the wait and always reports success | Substantive | `docker-build-helm-integration.yml:403-411` | 2 |
| `slolatte` allowlist entry is claimed by no commit message | Substantive | `docker-build-helm-integration.yml:84` | 2 |
| No run of the new job's success, failure or timeout path is stated | Substantive | whole job | 3, 6 |
| Failure prints no downstream run URL, and no line while no run is found | Substantive | `docker-build-helm-integration.yml:426-442` | 5 |
| Wait loop adds a case to the same match decision in commits `7e66e244` and `863daee5` | Substantive | `docker-build-helm-integration.yml:419-442` | 8 |
| `c8Version: "8.9"` is hardcoded beside the 8.9 chart default | Taste | `docker-build-helm-integration.yml:388` | 1 |
| `needs: format-identifier` is unused by the job | Taste | `docker-build-helm-integration.yml:355` | 2 |
| `generate-github-app-token…@main` is a floating reference | Taste | `docker-build-helm-integration.yml:362` | 3a |
| Commit `be150d28` does not say that pinned versions became `SNAPSHOT` | Taste | commit message | 7 |

**Checks not done.** The `actionlint` and `conftest` gates could not run, because neither tool is installed here. The downstream repository's workflow file and event name could not be read. The drift script was not run, because the change has no members.
