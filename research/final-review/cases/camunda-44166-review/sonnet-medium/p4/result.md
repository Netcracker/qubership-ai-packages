I'm filling the final-review form for this change. The tools I have show no version of a task statement, so claimed cases come from the commit messages.

# Final review of `e3250e60..HEAD`

**Inputs.**
- **Task statement:** none was handed over. The claimed cases come from the seven commit subjects and the workflow's `# description:` header. I could not ask for more.
- **Change type:** one file, `.github/workflows/docker-build-helm-integration.yml`. It is a configuration with no code, so §2a analogues apply under every item. `comment-drift.py` was not run because the file has no members for it to parse.
- **Skills loaded:** `english-developer-style` and `test-authoring` (§4 read; §7 onward were not read in full).
- **Pull request text:** none handed over. The merge base is unknown, so I did not check pull-request-level claims.
- **Checks run:** the YAML parses. `actionlint` and `conftest` are not installed here, so I did not run them.

**Claimed cases** (commit subjects):
1. Add SaaS E2E smoke tests for AlwaysGreen (`4662bcd1`).
2. Update versions (`be150d28`).
3. Poll for the downstream conclusion (`7e66e244`).
4. Add a timestamp for polling (`863daee5`).
5. Fix linting (`e3ff145e`, `c15b27bf`).
6. Add a job timeout (`4459b6fc`).

## Item 1: comments consistent with the code and with each other (analogue: statements in the file about the file, the repository, other repos)

**Finding 1, substantive.** `docker-build-helm-integration.yml:408` says `# Wait up to 40 min (80 x 30s)`, but line 356 sets `timeout-minutes: 20`.
- The job is cancelled at 20 minutes, so the 40-minute wait cannot happen.
- The `Timed out waiting…` message (line 446) cannot print either.
- Request: make the loop bound and the job limit agree, and make the comment match. See Item 3 for the limit analysis.

**Finding 2, substantive.** The comment `# Grab the first run created after the trigger event` (line 410) does not describe the code.
- The API lists runs newest first. `head -n1` therefore takes the newest run after the timestamp, not the first.
- The comment also implies the run is ours. The filter checks only the workflow file, `event=repository_dispatch`, and `created_at`.
- Request: say what is matched, or correlate the run (Finding 3).

**Taste.** The step name `Trigger repository_dispatch for SaaS Monorepo` (line 376) does not match its target, the `c8-cross-component-e2e-tests` repo, which is not a monorepo. The step is also the only one in the file that sends the dispatch for the other repo. `trigger-c8run-e2e-tests.yml:44` names its equivalent step `Trigger repository_dispatch event`. The alternative is a name that says the target repo.

Other statements I checked:
- The `# description:` header says "runs Helm integration and E2E tests". The `helm-deploy` job already has `e2e-enabled: true`, so this holds.
- The renamed workflow `name:` is not referenced by anything else. `git grep` found no other hit for the old name.
- No comment narrates the change.
- No coined terms: AlwaysGreen, Harbor, and "SaaS" all exist at the base.

## Item 2: claimed cases covered

| Claim | What covers it | Verdict |
| --- | --- | --- |
| The SaaS E2E smoke dispatch is sent | `trigger-saas-e2e`, "Trigger repository_dispatch" step (`:376`) | No evidence the dispatch succeeded or is accepted. See Findings 4 and 5. |
| Versions updated (`be150d28`) | `"…Version": "SNAPSHOT"` entries (`:391-394`) | Claimed in the commit message. I cannot check the downstream repo's accepted values. |
| Poll for the conclusion | The "Wait for downstream" step | See Findings 3 to 5. |
| The job has a timeout | `timeout-minutes: 20` | Conflicts with the loop. See Finding 1. |
| The job reports its build status | The "Observe build status" step | Falsified, see Finding 6. |

Nothing in the repository runs these commands. The downstream workflow file `playwright_saas_pr_trigger_monorepo_8_9.yml` and the event type `run-saas-generation-smoke` live in another repo, which I could not read. The report cannot confirm that the file listens to that event.

The `gh api` and `curl` command lines have no job that runs them apart from this workflow itself. The workflow runs only on PRs from the allowlist. No run output was supplied.

Claims read the other way:

**Finding 7, substantive.** The hunk that adds `"slolatte"` to the actor allowlist (`:84`) is not claimed by any commit message. The message of `4662bcd1` says "add saas e2e smoke tests".
- It widens who can trigger the whole AlwaysGreen build, including secrets and Harbor push.
- Request: a sentence in the commit that claims it, or a separate change.

The `name:` rename and the `# description:` edit are claimed by the SaaS addition, so they are not findings.

## Item 3: boundaries, partitions, and the negative control

The "partitions" are the outcomes of the downstream run. The claimed outcomes are success and failure. None of these partitions has a recorded run: timeout, dispatch rejected, and run not found. Only a run on a PR could show them. No evidence of such a run was supplied.

**Mechanism replaced.** The first commit sent the dispatch and finished. Later commits added a wait for the downstream result. The faults on that wait are:
- **Dispatch fails.** `curl` has no `--fail`, so a 401, 403, or 404 still gives exit 0. The step then goes green, and the wait loop runs to the job limit. It fails after 20 minutes with a cancellation and no hint that the dispatch was rejected.
- **The longest attempt.** The `gh api` calls have no timeouts. A hung call, with no per-call limit, never returns, and the job again ends only at the 20-minute limit.

**Finding 3, substantive: the poll finds the wrong run or none.** The timestamp step (`:398`) runs after the dispatch step and fills `TRIGGER_TIME`.
- The downstream run is created right after the dispatch call returns. A run created before the timestamp step has started is never matched (`created_at > TRIGGER_TIME`). The loop then runs to the limit.
- The runner clock is compared with GitHub's `created_at`, so clock skew can also drop it.
- The match has no tie to this change. A run from another PR, or from `trigger-c8run`'s sibling, in the same window is picked up if it is newer than the timestamp. `source_sha` is in the dispatch payload but never used to select the run.
- `per_page=5` hides older matching runs when more than five exist.
- Request: take the timestamp before the dispatch step, and correlate the run, for example by a unique id in `client_payload` that the downstream workflow echoes in its run name. If the downstream repo cannot change, say so and accept it.

**Finding 4, substantive: failed dispatch is silent.** `curl -X POST` (`:380`) has no `--fail`, `-f`, or a status check, so a rejected dispatch is silent. This is the dominant failure for a new token (the app token must reach `c8-cross-component-e2e-tests`). Request: `curl --fail-with-body --silent --show-error`, or check the HTTP status.

**Finding 5, substantive: a transient API error kills the job.** The shell is `bash` with `-e` and `pipefail` because the workflow sets `shell: bash`. Any non-zero `gh api` in the `$(...)` assignments at lines 412, 417, and 418 exits the step at once.
- A single 5xx from the API ends a 40-minute wait on the first poll.
- `gh … | head -n1` can also fail through SIGPIPE under `pipefail`.
- Request: retry or tolerate the call (for example `|| true` plus an empty check), and print the HTTP error.

**Finding 8, substantive: the two limits disagree.** This is Finding 1 seen as limits.
- The wait is 80 × 30 s = 40 minutes, plus the up to one extra call and sleep.
- `timeout-minutes: 20` bounds the whole job, including the checkout, the token step, and the time before the wait starts.
- The job timeout fires first at the defaults. The loop bound is dead code, and the cancellation prints less than `Timed out waiting…`.
- Request: derive one from the other, for example `timeout-minutes` above the wait bound. If 20 is the intended bound, make the loop 36 iterations or fewer, and keep a margin for the earlier steps. No output of the new mechanism's failure was supplied; request a run of the timeout path.

**Pre-existing state:** none, as the job starts from a fresh runner. **Shared setting:** `GH_TOKEN` and `GITHUB_TOKEN` are the same app token (`:378`, `:419`). It reaches only the new consumer, so there is no old consumer for it to mean something else to.

## Item 3a: level, placement, and the environment

None. A workflow has no in-process level. The new job sits next to its sibling jobs in the file that already carries the build and the Helm deploy. It adds no fixture copy. The `observe-build-status` calls and `permissions: { }` follow the file's own pattern. The job does check out the repository, which the local `observe-build-status` action needs.

## Item 4: names by content, not by position

None. Step names, job names, and the output `trigger_time` name content. The ordinal-looking `{1..80}` is a count. Note, taste: the job's `job_name: trigger-saas-e2e` (`:386`) lacks the `docker-build-helm-integration-` prefix the other jobs' `job_name` values carry, so the metric names are inconsistent. The alternative is `docker-build-helm-integration-trigger-saas-e2e`.

## Item 5: the failure report

**Finding 6, substantive: the metric reports success when the job fails.** `Observe build status` (`:380`) sits before `Wait for downstream workflow to finish` (`:403`).
- `job.status` at that point is `success` as long as the dispatch step passed. A downstream failure or timeout is therefore recorded as a success. The project instruction file says the observe step must be the last step of every job.
- Request: move it to the end of the job with `if: always()`, so `job.status` includes the wait.

**Other messages:**
- The loop prints `Workflow run $RUN_ID status: $STATUS ($CONCLUSION)` each poll, which shows both values. It prints nothing while no run is found, so a never-found run looks like silence for 20 minutes. Request: print `no run found yet` with the filter used.
- On failure the step prints `Downstream workflow failed: $CONCLUSION` and not the run URL. Taste: add the run URL, so the reader of the red build can open it.

## Item 6: what the writer says it verified

Neither the commits nor any handed-over text state a run of the workflow, a red run, or a trial of the failure paths. No mutation tooling applies. The evidence is missing. I did not run anything to supply it.

## Item 7: siblings of the change

- **Helper and sibling workflows:** `trigger-c8run-e2e-tests.yml` has the same `curl` dispatch with no `--fail` (Finding 4 applies there too). It was not changed here, it does not wait, and its call is outside this diff. I note it as the same defect on another path; I have not filed a separate finding.
- **Set additions:** the actor list contains `ce-dmelnych` only in this file (`git grep`), so no other list needs `slolatte`.
- **Old behavior stated as current:** the old `# description:` and `name:` are gone, and nothing else cites them.
- **`format-identifier`:** `trigger-saas-e2e` lists it in `needs:` (`:355`) but reads none of its outputs. Taste: drop it, so the job does not wait on an unrelated job.
- **Token scope:** `permissions: { }` plus an app token for the other repo. I cannot tell whether the app can read `actions` on the downstream repo, which `gh api …/actions/workflows/…/runs` needs. This is unverified and not a finding.

## Item 8: cases added at one site

None. Four commits touched the wait step. Only `7e66e244` and `863daee5` changed how the run is found. `e3ff145e` and `c15b27bf` are lint fixes. That is two changes, under the three the item needs. Steps 3 and 4 are skipped, but the property "find the run this dispatch started" is the one Finding 3 names. Two inputs fail it: a run created before the timestamp, and a second dispatch in the same window.

## §2a analogues not otherwise covered

The report carries no table of added instructions. This is a workflow, not a skill or an instruction file.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Observe step runs before the wait, so a downstream failure is recorded as success | Substantive | `docker-build-helm-integration.yml:380` | 5 |
| The comment says 40 minutes, but `timeout-minutes: 20` cancels the job first, so the loop bound and the timeout message are dead | Substantive | `:356`, `:408` | 1, 3 |
| The timestamp is taken after the dispatch, and the run is matched by time only, so the poll can miss the run or take another PR's | Substantive | `:398`, `:410` | 3 |
| `curl` has no `--fail`, so a rejected dispatch is silent and costs 20 minutes | Substantive | `:380` | 3 |
| `set -e` plus `pipefail` ends the wait on one transient `gh api` error | Substantive | `:412-418` | 3 |
| `slolatte` added to the allowlist with no commit claiming it | Substantive | `:84` | 2 |
| "First run created after" comment contradicts `head -n1` of a newest-first list | Substantive | `:410` | 1 |
| No run of the timeout, dispatch-rejected, and run-not-found paths is recorded | Substantive | whole job | 3, 6 |
| Step name says "SaaS Monorepo" for the e2e-tests repo | Taste | `:376` | 1 |
| `job_name` lacks the prefix the other jobs use | Taste | `:386` | 4 |
| No message while no run is found, and no run URL on failure | Taste | `:412-440` | 5 |
| Unused `format-identifier` in `needs` | Taste | `:355` | 7 |

Checks I could not do: the downstream workflow file and event type (another repo), the app token's `actions` scope, `actionlint`, and `conftest`.
