# Final review: `e3250e60..4459b6fc` (seven commits, `.github/workflows/docker-build-helm-integration.yml`)

**Inputs.** No task statement was handed over, so the claimed cases come from the seven commit subjects alone; the commits have no message bodies. No pull request title, description or merge base was handed over, so the paragraph *The pull request* was not applied. There is no previous report. The change is a configuration (a GHA workflow), so each item uses the §2a analogue for a configuration. `comment-drift.py` and `--history` both ran and printed nothing, because they don't parse YAML. `actionlint` and `conftest` are not installed here, so neither ran; `ci.yml` runs them as the gate. Skills loaded: `english-developer-style` and `test-authoring` §4. No doc-comment skill applies.

## Item 1: comments consistent with the code and with each other
*Analogue: every statement the change adds about the workflow's behavior.*

- **`:424` "# Wait up to 40 min (80 x 30s)"**: false. The job has `timeout-minutes: 20` (`:356`), which also has to cover checkout, the Vault token, the dispatch and the observe step. GitHub cancels the job at about iteration 35, and the line `Timed out waiting…` (`:446`) never prints. Each iteration also takes longer than 30 s, because of three `gh api` calls. **Request:** make the comment state the bound that actually applies, after the limits are aligned (see Item 3). If declined, a reader trusts a 40-minute budget that cannot happen.
- **`:426` "# Grab the first run created after the trigger event"**: false. The `…/runs` endpoint lists newest first, so `head -n1` takes the *most recent* run created after `TRIGGER_TIME`, not the first one. **Request:** reword it to match the code, or change the selection; Item 3 asks for the selection to change. If declined, a reader assumes the earliest-run attribution that Item 3 shows does not hold.
- Line 1 `# description:` and the new `name:` agree with the jobs. No coined terms.

## Item 2: claimed cases covered
*Analogue: each claimed case, against the section that handles it, plus whether a run of it is evidenced.*

| Claim (commit) | Where | Run evidence |
| --- | --- | --- |
| add saas e2e smoke tests (4662bcd1) | job `trigger-saas-e2e` `:352-447` | none stated |
| update versions (be150d28) | payload `:391-394`, plus `actions/checkout` `:359-360`, which the local observe action needs | none stated; whether the downstream accepts `SNAPSHOT`/`8-SNAPSHOT` can't be checked here |
| poll for conclusion (7e66e244) | `:413-447` | none |
| add timestamp for polling (863daee5) | `:398-400`, `:427-428` | none |
| add job timeout (4459b6fc) | `:356`; `permissions: { }` `:357` is repo policy and needs no claim | none |
| fix linting ×2 | `:400`, `:425`, `:431-432` | gate (`ci.yml`) |

**Unclaimed hunk (substantive): `:84` adds `"slolatte"` to the AlwaysGreen actor allowlist.** That widens who triggers a 30-minute GCP build and a GKE deployment on every PR. No commit subject claims it. **Request:** a commit message sentence that claims and justifies it, or move the hunk to a change of its own. If declined, a gate change lands with no record of why.

## Item 3: boundaries, partitions, and the negative control

- **Two limits on the same wait, and the inner one never fires (substantive).** Two limits bound this wait: the poll loop allows 80 × (30 s + three API calls), which is at least 40 minutes, and the job's `timeout-minutes: 20` (`:356`) bounds the whole job. The job limit encloses the loop and fires first at the defaults. So the loop's limit has no effect, and a downstream suite that runs longer than about 18 minutes always shows as "cancelled", never as passed or failed. The SaaS suite's duration lives in another repo and nothing here states it. **Request:** derive one limit from the other: either set `timeout-minutes` to cover setup plus the full loop, or size the loop from the job budget. Also give one sentence or one run showing how long the downstream suite takes. The old version had no job timeout (default 360 min), so the old loop's own 40-minute timeout fired and printed its own message. The new version fails with GitHub's cancellation message instead.
- **Run correlation by timestamp picks the wrong run (substantive).** Commit 863daee5 replaced the `head_sha` match with `created_at > TRIGGER_TIME`. That replacement was right: a run in the downstream repo never had this repo's SHA, so the old version waited out its full 40 minutes. The new version has two faults:
  1. **Concurrent PRs.** Fifteen allowlisted actors can start this workflow. If PR A dispatches at T1 and PR B at T2 > T1, A's query returns both runs, newest first, and A takes B's run. PR A then reports B's image's result, either green or red.
  2. **Late timestamp.** `TRIGGER_TIME` is taken in a separate step *after* `curl` returns (`:398-400`), with whole-second precision and a strict `>`. A run created in the gap or in the same second is excluded. The loop then waits for a run that already exists, and the job is cancelled at 20 minutes, or it adopts another PR's run.

  **Request:** pass a correlation id in `client_payload` (for example `${{ github.run_id }}`) and select the downstream run by it (for example through its `run-name`/`display_title`, which the downstream workflow must set). At minimum, take the timestamp *before* the dispatch.
- **A failed dispatch fails late and quietly (substantive).** `curl -X POST` (`:380`) has no `--fail`/`--fail-with-body`. A 401, 403, 404 or 422 from `/dispatches` exits 0. The poll then finds no run and the job is cancelled at 20 minutes. The same happens with a 204 when no downstream workflow listens for `run-saas-generation-smoke`. Neither case prints the cause. **Request:** add `--fail-with-body` and do a run with a wrong token or repo, showing how long it takes to fail and what it prints. For the no-listener case, add a bounded first-run wait (a few minutes) that fails with a message naming the event type and the workflow file.
- **Partitions of the downstream outcome.** The cases are success, failure/cancelled, never created, and slower than the job limit. No run of any of them is evidenced (see Item 6). The partitions with findings are covered by the findings above.
- **A value users already pass now reaches a new consumer (substantive).** A manual dispatch with `version` set and `helmRepositoryDirName` set to something other than `camunda-platform-8.9` (for example an 8.8 image tested against the 8.8 chart) now also sends that tag as `zeebeVersion` to a SaaS run pinned to `"c8Version": "8.9"` (`:389`) and `…_8_9.yml` (`:422`). That run tests an 8.8 image against 8.9 components and fails or misleads. **Request:** skip `trigger-saas-e2e` unless the chart dir is the 8.9 one, or derive `c8Version` and the workflow file from the same input.

## Item 3a: level, placement, and the environment
*Analogue: where the rule lives and the repository's gate.*

- **The observe step is misplaced (substantive).** "Observe build status" (`:402-411`) sits *before* "Wait for downstream workflow to finish". CLAUDE.md requires it as the last step of each job. Placed here, `job.status` is recorded before the wait runs, so a downstream failure or a timeout is never reported to CI health. The conftest rule only checks that the step exists, so the gate does not catch this. **Request:** move it to be the last step.
- Placement otherwise matches the sibling `trigger-c8run-e2e-tests.yml`. The gate (`actionlint` and `conftest` in `ci.yml`) could not run locally.

## Item 4: names by content, not by position
none: I checked the step names, the job id, `job_name` and the echo texts. The "first run" wording at `:426` is filed under Item 1 as a false statement.

## Item 5: the failure report
*Analogue: what a failure tells the reader to look at.*

- **Taste.** `Downstream workflow failed: $CONCLUSION` (`:439`) prints the run id but not its URL. Printing the run's `html_url` would make the downstream run one click away. On a timeout the reader gets only GitHub's cancellation message; that is covered by the limits finding in Item 3.

## Item 6: what the writer says it verified
Nothing is stated. No commit names a run of the new job: not a successful downstream run, a failed one, or one that ran into the limit. The only evidence would be this workflow's own PR runs, which the allowlist addition makes possible. I did not run anything to supply evidence.

## Item 7: siblings of the change

- **`trigger-c8run-e2e-tests.yml:42-47`** dispatches to the same repo with the same `curl -X POST` and no `--fail`. That job doesn't wait, so a rejected dispatch leaves it green. **Request:** add `--fail-with-body` there as well in this change, or name it as an open defect.
- **Taste.** `job_name: trigger-saas-e2e` (`:408`) breaks this file's `docker-build-helm-integration-*` prefix (`:95`, `:125`, `:154`, …). Using the prefix keeps the CI-health entries grouped.
- **Workflow rename.** `git grep` found no other reference to the old name `Docker Build and Helm Integration Test`. Branch-protection required checks can't be inspected from here.
- **Allowlist.** No other file lists the AlwaysGreen actors (searched for `ce-dmelnych` and `mustafadagher`).
- **Taste.** `needs: format-identifier` (`:355`) is unused by this job; dropping it removes a dependency nothing reads.

## Item 8: cases added at one site
none: this is a configuration, and `--history` doesn't parse YAML. Four commits touched the wait step, but they replaced its matching criterion and fixed lint. None of them added cases to a decision.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The 40-minute poll comment is false; the 20-minute job timeout fires first | Substantive | `docker-build-helm-integration.yml:424` | 1 |
| "first run" comment is false; `head -n1` takes the newest | Substantive | `docker-build-helm-integration.yml:426` | 1 |
| Allowlist addition `slolatte` claimed by no commit | Substantive | `docker-build-helm-integration.yml:84` | 2 |
| Poll limit (≥40 min) and job timeout (20 min) not derived from each other | Substantive | `docker-build-helm-integration.yml:356`, `:425` | 3 |
| Timestamp correlation adopts another PR's run, or misses its own | Substantive | `docker-build-helm-integration.yml:398-428` | 3 |
| `curl` without `--fail`: a failed dispatch only times out, silently | Substantive | `docker-build-helm-integration.yml:380` | 3 |
| Manual `version` for another minor goes to a SaaS run pinned to 8.9 | Substantive | `docker-build-helm-integration.yml:389`, `:422` | 3 |
| Observe step is not last; wait outcome never reaches CI health | Substantive | `docker-build-helm-integration.yml:402` | 3a |
| No run evidence for any downstream outcome | Substantive | — | 6 |
| Sibling dispatch without `--fail` | Substantive | `trigger-c8run-e2e-tests.yml:42` | 7 |
| Print the downstream run URL on failure | Taste | `docker-build-helm-integration.yml:439` | 5 |
| `job_name` breaks the file's prefix | Taste | `docker-build-helm-integration.yml:408` | 7 |
| Unused `needs: format-identifier` | Taste | `docker-build-helm-integration.yml:355` | 7 |

Three checks could not be done: `comment-drift.py` doesn't parse YAML, `actionlint` and `conftest` are not installed here, and the downstream repo `c8-cross-component-e2e-tests` (its workflow file, `run-name` and run duration) is not available offline.
