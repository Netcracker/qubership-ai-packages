# Final review of Camunda AlwaysGreen SaaS smoke tests

I reviewed the seven commits from `e3250e60dd8a68eaab064b7260cc5223d2fabab2` to `4459b6fcb170d3774761119ca782ef324b30877c`. The commit messages and workflow description supplied the claims. The review had no separate task statement, PR title, PR description, declared PR merge base, or previous report. File references to `docker-build-helm-integration.yml` and other workflows are under `.github/workflows/`.

## 1. Comments consistent with the code and with each other

**The workflow description promises Helm deployments for every PR.** `docker-build-helm-integration.yml:1` says “every PR is deployed via helm.” The workflow requires a matching changed path, an allowlisted actor, and the absence of `skip-always-green` for PR runs (lines 34–42 and 65–86). Say that the workflow deploys eligible PRs and supports manual runs. Keep the eligibility condition in the sentence that makes the deployment claim (English developer style §4).

I read the workflow description and both added Bash comments directly. Item 3 covers the limits and timestamp assumptions in the comments at lines 424 and 426.

## 2. Claimed cases covered

The entries below name the job that implements each case and the available evidence. For SaaS, the production job is the only in-tree execution of the commands. I found no named test or recorded run that verifies its outcomes. The change adds no commands for a reader to run.

| Claimed case | Job or check |
| --- | --- |
| Build the Camunda image, push it to Harbor, and run Helm integration and E2E tests | Existing `build-and-push` publishes the image. Existing `helm-deploy` passes its tag and enables both test modes at lines 320–343. |
| Dispatch SaaS generation smoke tests for AlwaysGreen with source repository, SHA, and the built image tag (`4662bcd1`) | `trigger-saas-e2e` executes the repository dispatch POST at lines 376–396. Downstream acceptance and use of the tag have no recorded run. |
| Target C8 8.9, with `SNAPSHOT` for Operate, Tasklist and Connectors and `8-SNAPSHOT` for Optimize (`be150d28`) | The POST contains all four values at lines 389–394. Downstream resolution has no recorded run. |
| Wait through a pending run. Exit 0 for success and 1 for a completed run with another conclusion (`7e66e244`) | `trigger-saas-e2e` lists runs, then reads status and conclusion with separate `gh api` calls at lines 427–444. No recorded run exercises the pending-to-completed transition, success, failure or cancellation. |
| Record a UTC trigger timestamp and use it to select a downstream run (`863daee5`) | The same job writes the UTC timestamp with `date -u` and filters on `created_at` at lines 398–400 and 427–428. Item 3 gives the observed boundary results. |
| Correct shell lint issues (`e3ff145e`, `c15b27bf`) | Unified CI's `actionlint` job enables ShellCheck and runs Conftest. A local consistency check is recorded in item 3a. |
| Cap the job and fail when waiting expires (`4459b6fc`, `7e66e244`) | The job sets a 20-minute cap at line 356. The Bash failure message at lines 424–447 belongs to a separate 40-minute sleep budget. See item 3. |

**The SaaS cases lack an end-to-end run.** Record a run of `trigger-saas-e2e` (line 352) that verifies the receiving workflow starts with the source and version values in the table, pulls the image built upstream, and reports its own conclusion. Exercise pending-to-success and pending-to-failure or cancellation. Use both the normal PR image tag and an existing manual `inputs.version` override. Helm uses that value as an image tag at line 343, and SaaS receives the same value as `zeebeVersion` at line 390. The receiving workflow's image-resolution code is outside this checkout. See `test-authoring` §§3–4.

**The PR allowlist expansion is unclaimed.** Line 84 admits `slolatte` to the existing build and Helm path as well as the new SaaS path. Claim that admission in the change description and show the run, or move it to a separate change. Include the eligibility controls in item 3.

**An unrelated prerequisite can skip SaaS.** Line 355 lists `format-identifier` in `needs`. Helm consumes that job's identifier at line 326. SaaS reads only the build job's image tag. Drop the dependency or claim it and show why a failed identifier job should skip a SaaS run for a successfully built image.

## 3. Boundaries, partitions, and the negative control

**The polling job can observe the wrong dispatch or miss its own.** At `docker-build-helm-integration.yml:376–428`, the job records whole UTC seconds after the POST. The selector accepts any later run of the target workflow from the first five returned records. A local jq probe of the actual predicate selected no ID for the intended run one second before the recorded timestamp or in the timestamp second. It selected the intended run one second later in isolation. With a separate run ahead of it in the returned list, it selected that separate run. The lookup repeats on each poll, so the chosen run can also change while the job waits. Workflow concurrency is scoped by PR number or ref at line 46, so the two runs can come from ordinary overlapping PRs or manual runs. Track a unique dispatch identity through to the downstream run ID, and use that ID for the entire wait. Test the same-second and earlier timestamps, an overlapping run with the opposite conclusion, reversed listing order, and an intended run outside the first page. Keep an isolated matching dispatch as the control. The rule is that the check reports the result for the image this job dispatched. See `test-authoring` §4.

**An HTTP-rejected dispatch proceeds into polling.** The POST at lines 380–396 checks the process exit status. With this curl invocation, a completed HTTP error response can leave a zero exit status, so the timestamp and polling steps still run. Require an accepted service response before entering the wait, and preserve the response status and body on rejection. Exercise accepted, rejected, and transport-error responses in separate cases. Report a rejected POST as a dispatch failure. Item 7 covers the existing C8Run path.

**The runner preempts the poll's timeout.** The 80 sleeps of 30 seconds at lines 424–447 require 40 minutes before accounting for API calls. Line 356 gives the entire job 20 minutes. Checkout, token creation, POST, timestamp and telemetry consume part of that budget. For the empty-list path, the polling commit `7e66e244` slept for 40 minutes plus API time before printing “Timed out waiting for downstream workflow to complete.” The current runner cancels by 20 minutes from job start, before that message. The lookup and detail requests have no explicit call deadlines, so a stalled call can last until the runner cancels. Adding a polling iteration cannot extend the effective budget. Derive the poll deadline from the job budget, bound each API call by the remaining time, and leave time for the timeout message and final telemetry. Record an empty-list run and a stalled-call run with duration and output. Exercise the defaults and a poll budget above the enclosing limit using a controlled clock or configuration check (test-authoring §4). The downstream workflow's own runtime limit is outside the checkout.

**Renaming the workflow changes the cancellation key for in-flight PRs.** Lines 5 and 46 put `github.workflow` into the concurrency group. An active run using `Docker Build and Helm Integration Test` belongs to a different group than a run of the renamed workflow on the same PR. Preserve the existing grouping across the rename and verify the transition with a run already in progress under the old name.

For the actor change in item 2, use a matching-path PR by the newly added actor, a PR by an already allowed actor as the base-green control, a PR by a nonmember, and an allowed PR with `skip-always-green`. Check manual dispatch and a PR with no matching paths separately because those take different entry paths.

## 3a. Level, placement, and the environment

**CI health is reported before the SaaS result exists.** `docker-build-helm-integration.yml:402–413` submits `job.status` before the wait. A downstream failure can leave the GitHub job red after the analytics action has recorded success. The action submits the supplied value at `.github/actions/observe-build-status/action.yml:98–103`, and `.github/copilot-instructions.md:67` specifies that it be the last step. Move observation after the wait and check telemetry for a failed downstream run. Leave time for this step in the poll's budget.

**The opted-in workflow adds policy warnings.** The 20-minute job at line 356 exceeds the warning threshold in `.github/conftest-unified-ci-rules.rego:20–27`, and the new job has no `Print metadata` step as checked at lines 120–127 and 246–269. Set or justify the job budget within repository policy, include the standard metadata step, and verify both through Unified CI's `Lint / Actionlint` job.

The smallest check for status mapping, selection, HTTP failure handling and deadline calculation is the dispatch/poll script with fixture responses and a controlled clock. The Vault token, downstream dispatch contract and image pull require a hosted run. Unified CI's path filter includes workflow files, and its `actionlint` job covers syntax and policy, while `trigger-saas-e2e` is the cross-repository job. Locally, the YAML parsed with `yq`, the Bash blocks passed `bash -n` and ShellCheck 0.11.0 after substituting representative Actions expression values, and `git diff --check` passed.

## 4. Names by content, not by position

**The run-selection comment names response position.** `docker-build-helm-integration.yml:426` says “Grab the first run created after the trigger event.” The code selects the first qualifying record in API response order, which does not establish that it is the first run created or that it belongs to this dispatch. When fixing selection in item 3, name the run in the comment by the dispatch identity that matches it.

## 5. The failure report

none. I checked the executable result checks and their messages. The completed-run status line includes the selected run ID, status and conclusion, and items 3 and 3a cover the missing dispatch, timeout and final health outcomes.

## 6. What the writer says it verified

none. The seven messages and workflow give no red-on-base run or mutation verdict. The local jq probe and lint checks are review evidence.

## 7. Siblings of the change

**C8Run can report success for a rejected dispatch.** `trigger-c8run-e2e-tests.yml:39–54` is the only other direct POST to this repository's dispatch endpoint. It uses the same GitHub App and the same HTTP exit-status handling for `run-c8run-tests`, then reports job status. Apply the accepted-response check there too, or record the rejection path as an open defect per `test-authoring` §4.

The App token action has 12 other call sites. I read the two that use the same QA App and target repository. C8Run shares the POST issue, and `preview-env-smoke-test.yml:124–178` checks out and runs the suite directly. Of 16 `gh api` call lines in workflows, the two other workflow/run API consumers are `zeebe-version-compatibility.yml:38–43`, which deliberately requests a previous completed report, and `preview-env-smoke-test.yml:251–269`, which lists jobs under its known run ID. `retry-workflow.yml:19–25` also starts with an explicit run ID. These three consumers do not infer which dispatch is theirs. The status action has 124 call lines in 48 workflow files. I read the six sibling callers in the changed workflow and the related C8Run and lint jobs. Those callers put observation after their work. Searches for the old workflow name and for the existing allowlist members found no other in-tree declaration that needs to change.

## 8. Cases added at one site

none. I read the seven per-file patches by hand. Four commits changed the wait step. `7e66e244` introduced its state decision, `863daee5` replaced its matching predicate, and `e3ff145e` and `c15b27bf` changed shell lint details. No two commits added a case to the same decision. The dispatch step gained a payload and then changed version values, and the actor gate gained one member.

| Finding | File and line | Item |
| --- | --- | --- |
| Description overstates PR eligibility | `docker-build-helm-integration.yml:1` | 1 |
| SaaS payload and downstream outcomes lack a recorded run | `docker-build-helm-integration.yml:352` | 2 |
| PR allowlist expands without a claim | `docker-build-helm-integration.yml:84` | 2 |
| Unused identifier prerequisite can skip the SaaS job | `docker-build-helm-integration.yml:355` | 2 |
| Timestamp lookup can miss or misattribute a dispatch | `docker-build-helm-integration.yml:427` | 3 |
| Polling proceeds after HTTP dispatch rejection | `docker-build-helm-integration.yml:380` | 3 |
| Runner preempts the shell timeout | `docker-build-helm-integration.yml:356`, `:424` | 3 |
| Workflow rename splits cancellation groups | `docker-build-helm-integration.yml:5`, `:46` | 3 |
| CI health is sent before the SaaS result | `docker-build-helm-integration.yml:402` | 3a |
| New job adds timeout and metadata policy warnings | `docker-build-helm-integration.yml:352`, `:356` | 3a |
| Run-selection comment identifies a record by position | `docker-build-helm-integration.yml:426` | 4 |
| Rejected C8Run dispatch can report success | `trigger-c8run-e2e-tests.yml:43` | 7 |

The JVM-only drift script does not cover YAML or Bash, so I checked comments and history manually. Actionlint and Conftest were unavailable locally, and the downstream workflow and hosted runs were outside the review's offline scope.
