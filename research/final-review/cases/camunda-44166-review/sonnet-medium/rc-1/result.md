I've finished reading the diff and the surrounding workflow, and I'm now writing the report. The change is one workflow file, so I used the no-code analogues from final-review §2a. `actionlint` and `conftest` are not installed here, so I did no lint run.

# Final review: `e3250e60..HEAD` (7 commits, `.github/workflows/docker-build-helm-integration.yml`)

**Inputs.** There was no task statement. The claimed cases come from the commit messages: SaaS E2E smoke tests for alwaysgreen, "update versions", "poll for conclusion", "add timestamp for polling", "fix linting" (twice) and "add job timeout". The drift script printed nothing, because it has no members to parse in YAML. I ran `yq` and `git` only. I loaded `final-review`, plus `english-developer-style` and `test-authoring` from the given skills directory. `docs-page-authoring` and `apm-authoring` were not provided.

## Item 1: comments consistent with the code and with each other (analogue: statements one file makes about another)
Findings:
1. **Substantive, `:354-357` against `:424`.** The comment says "Wait up to 40 min (80 x 30s)", but the job has `timeout-minutes: 20`. The job is killed at 20 minutes, so the comment and the loop bound are false. Commit `4459b6fc` added the timeout without changing the loop. The request is to make the two agree: derive the loop count from the budget, or raise the job timeout above 40 minutes plus the setup steps.
2. **Substantive, `:1` and `name:`.** The description says the workflow "runs Helm integration and E2E tests, and triggers SaaS E2E smoke tests". The new job triggers a downstream run and waits for its result, so "triggers" understates it. The new name "Docker Build, Helm Deploy & E2E Tests (SaaS + Helm)" is fine. I found no reference to the old name (`git grep "Docker Build and Helm"` returned nothing outside this file). The wording of the description is taste, not a request.
3. **Substantive, `:396-399`.** The step "Get trigger timestamp" runs after the dispatch `curl`, so the timestamp is later than the event it filters on. See item 3.

Terms the change coins: none. `c8Version`, `zeebeVersion` and the other payload keys belong to the downstream repository.

## Item 2: claimed cases covered
| Claim | Covering run |
| --- | --- |
| Dispatch triggers the SaaS smoke run | none: no run is recorded in the change |
| Poll for the downstream conclusion, success and failure | none |
| Polling timeout | none |
| `SNAPSHOT` versions (`be150d28`) | none |

The `curl` command's outcome depends on the token's scope and on the downstream workflow listening for `run-saas-generation-smoke`. The only name in this repository that points there is the event type itself, and the downstream repository is not available to me. Nothing runs the same command with the same flags except this job, so the dispatch has no check here. This is substantive: the request is one recorded run of the job. That run should show a successful dispatch and a matched downstream run, and ideally a deliberately failing one.

**Claims read the other way.** Hunk at `:83`: `"slolatte"` is added to the actor allow-list. No commit message claims it, and it widens who triggers the Always Green pipeline. This is substantive: the request is a sentence in the commit message that claims it, or moving it to its own change. The `be150d28` hunk that replaces pinned `8.9.0-alpha3` versions with `SNAPSHOT` is claimed ("update versions"), and I found no problem with it.

## Item 3: boundaries, partitions, and the negative control
No test or run is recorded, and the partitions below have no evidence.

1. **Substantive, `:396-399` and `:423-427`: the polling can match the wrong run or miss the right one.**
   - The timestamp is taken after the dispatch, so a downstream run created in the gap is missed. The poll then waits until the timeout and reports "Timed out".
   - The poll takes the first run created after the timestamp, newest first, across all `repository_dispatch` runs of that workflow. Dispatches from other PRs or from the same PR's re-runs match too. The job can therefore report another PR's result. `source_sha` is sent in the payload but never used to correlate runs.
   - The request is to take the timestamp before the `curl`, and to match the run by something in the payload, such as a run name or input that carries `source_sha`.
2. **Substantive, `:354-357` against `:424` (the limits on the same work).** The job limit is 20 minutes, with checkout, token generation and dispatch taking time out of it. The loop is bounded at 40 minutes, so the inner limit never fires and the failure message "Timed out waiting…" is never printed. The job is cancelled with no output. The request is to derive one limit from the other (see item 1).
3. **Substantive, `:372-390`: the dispatch `curl` has no `-f` and no check of the response.** A 401, 403 or 404 exits 0. The job then polls until it is killed at 20 minutes. Fail-fast would have been about a second. The request is `curl --fail-with-body` and a bounded timeout.
4. **Substantive, `:420`: `set -e` with `gh api` in a command substitution.** A transient API error fails the whole wait on the first poll. The request is to tolerate a failed poll and retry.
5. **Taste: two sequential API calls for `status` and `conclusion`.** One call with `--jq '[.status,.conclusion]'` would be tidier.

Control arm: there is no run of the failure path, so the downstream-failure partition is not covered.

*Added instructions:* not applicable (no skill or instruction file). `Not findings:` none.

## Item 3a: level, placement, and the environment
- **Substantive, `:386-410`: the Observe step is no longer the last step.** The repository rule says it must be the last step of each job. It sits before "Wait for downstream workflow", so the recorded `job.status` is `success` before the wait runs. A downstream failure or a timeout is never recorded, which defeats the purpose of AlwaysGreen's health metrics. The request is to move the step to the end. `if: always()` then records the real outcome.
- Placement otherwise matches the sibling jobs: `permissions: { }`, `timeout-minutes` and `shell: bash` (set by `defaults`).
- The token action is used as `@main` elsewhere in the repository, so that is not a finding.

## Item 4: names by content, not by position
None. The step names are descriptive.

## Item 5: the failure report
Analogue: what the run prints on failure. The failure branch prints the conclusion, and the status line prints the run ID but no URL. Taste: print `html_url`, so a failing PR links to the downstream run.

## Item 6: what the writer says it verified
Neither the commit messages nor any recorded run say that the job was exercised. Seven commits including two "fix linting" and one "poll for conclusion" suggest it was iterated by pushing. There is no stated run of the failure path.

## Item 7: siblings of the change
- The new job is a member added to the set of jobs. `git grep` found no other file listing the jobs of this workflow, such as a required-checks list or a docs table. The only other file that names the workflow is itself.
- The `curl` dispatch pattern: `chatops-command-dispatch.yml` also dispatches. I did not compare its handling, so I cannot say whether it fails fast.
- The `concurrency: cancel-in-progress` group cancels this job on a new commit, but the downstream run it dispatched keeps running. That is an open defect the change does not name. Taste: add a sentence.

## Index
| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment says 40 min, job timeout is 20 min | Substantive | `docker-build-helm-integration.yml:354`, `:424` | 1, 3 |
| Timestamp taken after the dispatch, and no correlation with the dispatched run | Substantive | `:396`, `:423` | 3 |
| `curl` dispatch does not fail on HTTP errors | Substantive | `:372` | 3 |
| `set -e` aborts on one failed poll | Substantive | `:420` | 3 |
| Observe step records status before the wait | Substantive | `:386` | 3a |
| No run records the dispatch or the downstream outcome | Substantive | whole job | 2, 6 |
| `slolatte` added to the allow-list with no claim | Substantive | `:83` | 2 |
| Description says "triggers", the job also waits | Taste | `:1` | 1 |
| Two API calls for status and conclusion | Taste | `:429` | 3 |
| Print downstream run URL | Taste | `:430` | 5 |
| Cancelled PR runs leave the downstream run going | Taste | `:45` | 7 |

Checks not done: `actionlint` and `conftest` are not installed, so lint was not run. The downstream repository's workflow was not readable, so the event type and file name are unverified.
