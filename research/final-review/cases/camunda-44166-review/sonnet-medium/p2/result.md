I'm reviewing a workflow-only change (`.github/workflows/docker-build-helm-integration.yml`), so I'm filling the form through the §2a analogues. I have the whole diff and nothing left to read, so here is the report.

# Final review: `e3250e60..HEAD` (7 commits, one workflow file)

**Task statement:** none was handed over. The claimed cases come from the commit subjects only:
- `4662bcd1` "add saas e2e smoke tests for alwaysgreen"
- `be150d28` "update versions"
- `7e66e244` "poll for conclusion"
- `863daee5` "add timestamp for polling"
- `4459b6fc` "add job timeout"
- two "fix linting" commits

The commits have no bodies, and no pull request title or description was handed over. There is no previous report, so there is no table of earlier findings.

**Tools:**
- I ran the drift script in both modes. It printed nothing, because it parses only JVM languages. It was not usable on YAML.
- `actionlint` and `conftest` are not installed, so neither ran.
- I loaded `test-authoring` (only the first 538 of its 987 lines) and `english-developer-style`. The authoring skill for a workflow file is not among the three skills.

## Item 1: Comments consistent with the code and with each other
Analogue: statements the file makes about itself, other files, and the repository.

- **Substantive: the timeout comment is false.** `:412` says `# Wait up to 40 min (80 x 30s)`, but the job has `timeout-minutes: 20` (`:356`, added by `4459b6fc`). The job is killed at 20 minutes, so the loop's last 20 minutes can never run, and the "Timed out" message never prints. Request: derive one limit from the other. Either set the job timeout above the loop budget plus API latency, or cut the loop to about 36 iterations. Then fix the comment to match.
- **Substantive: the claim "Grab the first run created after the trigger event" is not what the code does.**
  - `TRIGGER_TIME` comes from a step that runs after the `curl` dispatch (`:398-401`). A run created between the dispatch and that step is excluded by `created_at > TRIGGER_TIME`.
  - The runner clock is compared with GitHub's `created_at`, and the `date` has one-second resolution.
  - The query filters only on workflow file and event. If another PR's dispatch creates a run in the same window, this job reports that run's result.
  - Request: take the timestamp before the `curl`, with a small margin. Better, match the run to this one by something the dispatch carries, such as `source_sha` or a run id the downstream workflow echoes into its run name. Then filter on it.
- **Substantive: the `description:` header (line 1) and the new workflow name claim "SaaS + Helm" E2E tests.** The job only dispatches and polls the downstream workflow. The claim holds only if the polling reports the real result, which finding 1 under Item 3 puts in doubt. No separate wording change is requested.
- **Narration:** none outside the comment on `:412`.
- **Terms the change coins:** none. The terms `dispatch`, `repository_dispatch`, `downstream workflow`, and `conclusion` have field or code sources.
- **Wording:** `Grab the first run created after the trigger event` is a stacked sentence, covered by the first finding above.

## Item 2: Claimed cases covered
Claims taken from the commit subjects (see above). The only test is the pull-request run of this workflow, and nothing in the change records a run.

| Claimed case | Covering evidence |
| --- | --- |
| Smoke tests dispatched with the built image tag | No run is recorded. `needs.build-and-push.outputs.image-tag` exists (`:196`). |
| Versions updated to SNAPSHOT (`be150d28`) | None. It is a hardcoded payload, and the reason for `8-SNAPSHOT` for Optimize is not stated. |
| Poll for conclusion: success and failure | None. |
| Timestamp filter (`863daee5`) | None. |
| Job timeout (`4459b6fc`) | It contradicts the loop (Item 1). |

Commands the change tells the runner to run, and what runs them:
- `curl -X POST …/dispatches` has no other runner and no recorded run. It has no `-f`, so an HTTP 4xx or 5xx (revoked app token, wrong `event_type`, missing repository access) exits 0. The job then polls for 20 minutes and fails with a misleading timeout. **Substantive.** Request: `curl --fail-with-body`, or check the status code.
- `gh api …/runs?event=repository_dispatch&per_page=5` has no other runner. I cannot verify that the workflow file `playwright_saas_pr_trigger_monorepo_8_9.yml` exists in another repository, or that it listens for `run-saas-generation-smoke`.

Claims read the other way (unclaimed hunks):
- **Substantive: `"slolatte"` added to the `should-run` allowlist.** No commit message claims it. It is an access-control change, not a typo. Request: claim it in the pull request, or move it to its own change.
- **Substantive: the workflow `name:` rename.** It changes the check name that required-status rules and dashboards use. Unclaimed. Request: confirm that no branch protection or dashboard keys on `Docker Build and Helm Integration Test`. A `git grep` of the repository finds no reference.
- **Taste: hardcoded `"c8Version": "8.9"`.** It is a literal, while the same file takes the Helm directory (`camunda-platform-8.9`) from an input. Request: derive it from the same source, or accept it knowingly.

## Item 3: Boundaries, partitions, and the negative control
Analogue: the partitions are the downstream success, failure, and "no run found" outcomes, and the dispatch itself failing. None has a recorded run.

- **Substantive, a quieter and later failure than the nearest mechanism.** The old workflow had no wait. The new wait fails after 20 minutes (the job cap) with no message in the log, because the "Timed out" `echo` is unreachable. Request: bound the loop so the last attempt and its sleep fit inside the job timeout, and run the "no downstream run appears" fault once to show the output and the duration.
- **Substantive, observe step ordering.** `Observe build status` (`:402-411`) runs before the wait step, so `job.status` is `success` at that point, even when the wait later fails or times out. The CI-health record is wrong for exactly the failures that matter. The repository's instructions also require this as the last step of every job. Request: move it after `Wait for downstream workflow to finish`.
- **Substantive, limits on the same work.**
  - Job cap: 20 minutes.
  - Loop budget: 40 minutes plus API latency.
  - Workflow `concurrency` has `cancel-in-progress: true`, so a new push cancels the job. The downstream run is then orphaned and not cancelled.
  - The downstream workflow's own duration is unknown.
  - Raising the loop count has no effect, because the job cap fires first.
  - Request: derive the loop count from the timeout.
- **Boundaries and invalid partitions:** there is no case for the dispatch rejected, the run not found, the run `cancelled`, or `skipped`. The loop treats every non-`success` conclusion as a failure. That is acceptable, but it is untested.
- **Pre-existing state:** none to read.
- **Negative control:** none. No run shows the job staying green when the downstream workflow succeeds, or red when it fails.
- **Bug-fix rule:** not a bug fix.
- **Added instructions:** not applicable. This is not a skill or an instruction file.

## Item 3a: Level, placement, and the environment
- **Substantive: no `workflow_dispatch` or PR guard.** The new job runs on every `pull_request` and `workflow_dispatch`, because it needs only `build-and-push` and `format-identifier`, which come after `should-run`. The `should-run` actor allowlist still applies transitively, so there is no finding on who triggers it.
- **Taste:** `generate-github-app-token-from-vault-secrets@main` is an unpinned internal action. The file already references `camunda-platform-helm/...@main`, so it matches the sibling.
- Layout matches the neighboring jobs: `permissions: { }`, `timeout-minutes`, and `Observe build status` with `job_name` (but see Item 3 for the ordering).
- `actionlint` and `conftest` did not run (not installed). The commits titled "fix linting" suggest the writer ran them. I cannot confirm the outcome.

## Item 4: Names by content, not by position
None. I checked the job and step names. The `job_name: trigger-saas-e2e` of the new step does not follow the sibling pattern `docker-build-helm-integration-<job>`. That is taste: it leaves the new job unlinked from the others in analytics.

## Item 5: The failure report
- **Substantive (small):** the wait reports neither the run id found nor the last state when it fails. When no run was found, it prints nothing per iteration, and the final message `Timed out waiting for downstream workflow to complete.` does not name the repository, the workflow file, or the last state. Request: print `no run created after $TRIGGER_TIME` while no run is found, and include the last `STATUS` and `CONCLUSION` in the final message (`test-authoring` §7, *A wait that fails reports what it waited for and the last state it saw*).
- The success and failure messages do not print the downstream run URL, so a reader of a red build cannot find the failing run. This is taste.

## Item 6: What the writer says it verified
Nothing in the seven commits shows a run: no red or green run link, and no dispatch against the downstream repository. Four of the seven commits fix the previous commit's lint or timestamp (`e3ff145e`, `863daee5`, `c15b27bf`, `4459b6fc`), so the polling was iterated without a recorded verification.

## Item 7: Siblings of the change
- Other places listing the workflow by name: `git grep` for the old name and the file name finds only the file itself.
- Other `observe-build-status` calls in this file name their jobs with the `docker-build-helm-integration-` prefix. The new one does not (Item 4).
- The `8.9` literal has two other readers in this file, the Helm directory default (`:21`, `:329`). The new payload does not share it. This is taste, as above.
- The hunk that adds the second allowlist entry has a sibling in `should-run` only. No other list needs the entry.
- No helper was touched.

## Item 8: Cases added at one site
- **Entry: the "which downstream run is ours" step.** Three commits changed the wait step: `7e66e244`, `863daee5`, and `c15b27bf` (the last only for lint). That makes two real changes, so the member has fewer than three changes in all and the entry ends there.
- **Property:** the step identifies the run this dispatch started.
- **Two inputs the list does not name:**
  - A run created between the dispatch and the timestamp step. The code excludes it.
  - A concurrent dispatch from another PR inside the same window. The code takes the newest run and may report the other PR's result.
- Both inputs get the wrong answer. They are filed under Item 1 (first finding on identification), and the writer should fix them there rather than add another filter.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment says 40 minutes, job cap is 20, so the timeout message never prints | Substantive | `docker-build-helm-integration.yml:356`, `:412` | 1, 3 |
| Timestamp is taken after the dispatch, and the run is not matched to this dispatch | Substantive | `docker-build-helm-integration.yml:398-401`, `:422` | 1, 3 |
| `curl` has no `--fail`, so a rejected dispatch exits 0 and the job polls for 20 minutes | Substantive | `docker-build-helm-integration.yml:375-397` | 2 |
| `Observe build status` runs before the wait, so a downstream failure is recorded as success | Substantive | `docker-build-helm-integration.yml:402-411` | 3 |
| Loop budget is bounded by neither the job cap nor the `concurrency` cancel | Substantive | `docker-build-helm-integration.yml:356`, `:412` | 3 |
| No recorded run, no failure-path or negative-control run | Substantive | whole job | 2, 3, 6 |
| The wait prints no run id or last state on failure | Substantive | `docker-build-helm-integration.yml:413-445` | 5 |
| Unclaimed allowlist entry `"slolatte"` | Substantive | `docker-build-helm-integration.yml:83` | 2 |
| Unclaimed workflow `name:` rename | Substantive | `docker-build-helm-integration.yml:5` | 2 |
| Hardcoded `c8Version` `8.9` beside an input-driven Helm directory | Taste | `docker-build-helm-integration.yml:388` | 2, 7 |
| `job_name` does not follow the sibling prefix | Taste | `docker-build-helm-integration.yml:408` | 4 |
| Unpinned `@main` internal action | Taste | `docker-build-helm-integration.yml:362` | 3a |

**Checks not done:** `actionlint` and `conftest` could not run (not installed). I could not check the downstream repository's workflow file or event name (no network access). The drift script does not parse YAML.
