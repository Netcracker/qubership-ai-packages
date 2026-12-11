# Final review

Reviewed `e3250e60dd8a68eaab064b7260cc5223d2fabab2..4459b6fcb170d3774761119ca782ef324b30877c`. The seven commit messages supply the claimed cases. No separate task statement, PR title or description, PR merge base, or previous report was supplied. I used the workflow configuration analogues in §2a and read the embedded Bash and its history directly. The comment-drift parser has no GitHub Actions or Bash support.

## 1. Comments consistent with the code and with each other

**Correct — `.github/workflows/docker-build-helm-integration.yml:1`.** The description says “every PR is deployed via helm.” The workflow filters changed paths at lines 34–42, and the gate at lines 65–86 requires an allowlisted actor and excludes `skip-always-green` PRs. Say that AlwaysGreen runs for eligible PRs and retain the manual-dispatch mode in the description if describing both entry points. That keeps the conditions with the claim they qualify (English developer style §4). The wait comment at line 424 has the timeout discrepancy recorded in item 3.

## 2. Claimed cases covered

| Commit claim | Workflow step or job | Named evidence |
| --- | --- | --- |
| `4662bcd` adds AlwaysGreen SaaS smoke tests alongside the existing Helm path | `trigger-saas-e2e` dispatches `run-saas-generation-smoke` with source repo/SHA, Camunda `8.9` and the built Zeebe tag. `helm-deploy` enables integration tests and E2E at lines 331–332. | None for live dispatch, downstream startup, or consumption of the image. The preview smoke workflow checks out and runs its tests directly and does not exercise this dispatch. |
| `be150d2` updates component versions | The dispatch sends `SNAPSHOT` for Operate, Tasklist and Connectors, and `8-SNAPSHOT` for Optimize. | None for the downstream workflow resolving all four versions with the supplied Zeebe tag. |
| `7e66e24` polls for the conclusion | `Wait for downstream workflow to finish` follows a run status and exits 0 on `success`, 1 on other completed conclusions, or 1 after exhausting the loop. | Reviewer-local Bash fixtures covered completed success, completed failure and an empty listing. No authored check or live run was supplied. |
| `863daee` uses a timestamp for polling | `Get trigger timestamp` records UTC seconds and `Wait for downstream workflow to finish` filters the workflow listing. | Reviewer-local fixtures exercised dates before, at and after the cutoff and concurrent dispatches. The failing cases are in item 3. |
| `e3ff145` and `c15b27bf` fix lint | CI’s `Lint / Actionlint` job includes ShellCheck and Conftest. | All three added shell blocks passed local ShellCheck with workflow expressions replaced by literals. The full lint gate was unavailable locally. |
| `4459b6f` adds a job timeout | `trigger-saas-e2e` sets `timeout-minutes: 20`. | None for deadline behavior on the hosted runner. Item 3 shows the conflict with the loop. |

**Verify — `.github/workflows/docker-build-helm-integration.yml:359–396`.** Supply a named hosted AlwaysGreen run showing that checkout and the App token work with the declared permissions, GitHub accepts the event, and the intended workflow consumes the built tag and resolves the four snapshot versions. Verify the PR and manual entry points, including one established manual `version` override, with the dispatch and downstream run linked. The shell fixtures do not check that external contract (test-authoring §3).

**Correct — `.github/workflows/docker-build-helm-integration.yml:83–86`.** Adding `slolatte` changes eligibility for the existing frontend, image and Helm jobs as well as for SaaS. The commit messages cover adding a smoke job, versions, lint, polling and timeout. Record the eligibility expansion and its verification, or move it to a separate change. Exercise an eligible `slolatte` PR, a previously eligible actor, an actor outside the list, and the `skip-always-green` opt-out.

## 3. Boundaries, partitions, and the negative control

**Correct — `.github/workflows/docker-build-helm-integration.yml:385–400, 421–439`.** A source job should report the conclusion of the downstream run that it dispatched. The POST carries source repo and SHA, but polling uses neither. It records a whole-second cutoff after the POST and takes a run from the first page of five whose `created_at` is strictly greater. In a Bash replay with API fixtures, an intended run at `10:00:10Z` was skipped when the cutoff was `10:00:10Z`, and the result was the same for `10:00:09Z`. An intended run alone at `10:00:11Z` passed. A newer run from another source caused exit 0 when the intended run failed, and exit 1 when the intended run succeeded. When the intended run fell outside the returned page, the job reported run 106’s success. Carry a unique source invocation identifier through dispatch, including the attempt, and obtain the downstream run ID through that identifier. Poll that ID through completion. Add named cases for the timestamp boundary, overlapping PRs and reruns, a superseded run already present, a run outside the first page, queued and in-progress transitions, and completed success, failure and cancellation. Keep a base-green control that proves a skipped PR dispatches nothing and preserves the original gate (test-authoring §§4, 7).

**Correct — `.github/workflows/docker-build-helm-integration.yml:356, 424–447`.** The 20-minute job budget starts before checkout, Vault authentication and dispatch. The loop has 80 sleeps of 30 seconds, which total 40 minutes before API latency, and the workflow supplies no per-request time bound. On an empty listing the fixture reaches `Timed out waiting for downstream workflow to complete.` The hosted job can terminate first, even while the final request is pending, so that diagnostic is unreachable under the declared budget. A longer loop value cannot extend the effective wait past the remaining job budget. Derive the wait and its per-request deadlines from one budget, with time reserved for reporting, and update the comment at line 424. Verify just below and just beyond the deadline, including a request that never responds. Supply the downstream workflow timeout or a hosted run that reaches it, since it constrains how long the upstream job needs to wait. There was no SaaS poll on the base commit (test-authoring §§3–4).

**Correct — `.github/workflows/docker-build-helm-integration.yml:44–47`.** The comment promises to cancel the previous run for the same PR. The group includes `github.workflow`, which changes with the workflow name at line 5. During the transition an in-flight run under the base name and a new run for the same PR have different groups. Both can reach the push of the same PR-number image tag at lines 224–226. Keep a stable concurrency group compatible with the existing runs and verify a run started under the old name is cancelled by a subsequent run for the same PR (test-authoring §§3–4).

## 3a. Level, placement, and the environment

**Correct — `.github/workflows/docker-build-helm-integration.yml:402–417`.** `Observe build status` submits `job.status` before the wait. Once dispatch and timestamp capture pass, the local composite action can send success even if the poll later fails. The other build jobs report after their work, and `.github/copilot-instructions.md:67` requires the metrics step to come last. Move the observer after the wait, retain `always()`, and verify its status with downstream success and failure. Reserve cleanup time as part of the timeout correction.

**Correct — `.github/workflows/docker-build-helm-integration.yml:50, 356`.** The opt-in CI policy warns on job timeouts above 15 minutes (`.github/conftest-unified-ci-rules.rego:20–28, 144–153`). The new 20-minute job independently adds to that warning even though a preceding job already exceeds 15. Choose a coherent budget within the policy or document the reason for the exception under the repository’s CI policy. Run `Lint / Actionlint`, which invokes both actionlint and Conftest (`.github/workflows/ci.yml:72–97`).

**Verify — `.github/workflows/docker-build-helm-integration.yml:413–447`.** Put deterministic selection and exit-status cases in a local shell test beside the CI scripts. A Bash replay with fixture API responses can exercise the logic without running SaaS. Keep the hosted test for the event, permissions, remote consumer and timeout integration in items 2 and 3 (test-authoring §3). The workflow parsed with `yq`, the three added `run` blocks passed ShellCheck, and `git diff --check` passed.

## 4. Names by content, not by position

**Correct — `.github/workflows/docker-build-helm-integration.yml:426`.** “Grab the first run created after the trigger event” describes list position and reads as if it identifies this dispatch. After the correlation fix in item 3, describe the selected run as the one belonging to the source invocation, or remove the comment if the selection expresses that directly.

## 5. The failure report

**Correct — `.github/workflows/docker-build-helm-integration.yml:376–396`.** The dispatch POST omits HTTP status checking. Curl’s local manual confirms that a fully received 4xx or 5xx response can leave curl with exit 0. A denied or rejected dispatch can therefore reach polling and be reported as a wait failure or as the result of another dispatch. Require the expected HTTP success before polling and surface the status and server error body for rejection, without printing credentials. Add separate accepted, authorization-denied, validation-error, server-error and transport-failure cases that assert the exit status and whether polling starts (test-authoring §§4, 7).

## 6. What the writer says it verified

none. The commit messages state lint fixes but include no lint output, base-red run, mutation verdict, or hosted result. The Bash cases above are reviewer evidence.

## 7. Siblings of the change

**Correct — `.github/workflows/trigger-c8run-e2e-tests.yml:39–47`.** This is the only other caller of the same `c8-cross-component-e2e-tests/dispatches` endpoint. It uses the same unchecked POST for `run-c8run-tests` and can report success after rejection. Apply the HTTP check from item 5 there too, or record the C8Run dispatch as an open defect with a rejected-response example (test-authoring §4). Preview smoke tests check out the downstream repository and run Playwright directly, so this POST defect does not apply there.

**Correct — `.github/workflows/trigger-c8run-e2e-tests.yml:23–57`.** The C8Run dispatch job calls the same local metrics action with no prior checkout. The action declares checkout as a prerequisite at `.github/actions/observe-build-status/action.yml:1`, and `continue-on-error` can hide failure to locate the action. Add the prerequisite or record the C8Run metrics defect. The metrics action appears in 48 workflow files. I checked the same-endpoint caller and the build, frontend and identifier jobs of the changed workflow for the dependency and placement. Searches for the old workflow name, the workflow file, `skip-always-green`, and the existing allowlisted names found no external registry or documentation that repeats the changed gate.

## 8. Cases added at one site

none. The YAML is configuration. In the embedded Bash history, `7e66e24` introduced a run selector, `863daee` replaced its SHA predicate with the timestamp and workflow query, and `e3ff145` and `c15b27bf` changed lint-related syntax. The history shows a replacement predicate rather than two commits accumulating cases in one decision.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Workflow comment overstates PR eligibility | Correct | `.github/workflows/docker-build-helm-integration.yml:1` | 1 |
| Hosted dispatch and snapshot contract lack evidence | Verify | `.github/workflows/docker-build-helm-integration.yml:359` | 2 |
| Actor eligibility expansion is unclaimed | Correct | `.github/workflows/docker-build-helm-integration.yml:84` | 2 |
| Polling can skip or attribute the wrong run | Correct | `.github/workflows/docker-build-helm-integration.yml:427` | 3 |
| The enclosing job cuts off the polling deadline | Correct | `.github/workflows/docker-build-helm-integration.yml:356` | 3 |
| Renaming the workflow changes its concurrency group | Correct | `.github/workflows/docker-build-helm-integration.yml:46` | 3 |
| Telemetry runs before the outcome it reports | Correct | `.github/workflows/docker-build-helm-integration.yml:402` | 3a |
| The new job exceeds the policy’s timeout threshold | Correct | `.github/workflows/docker-build-helm-integration.yml:356` | 3a |
| Polling lacks deterministic shell test coverage | Verify | `.github/workflows/docker-build-helm-integration.yml:413` | 3a |
| Run-selection comment names a position | Correct | `.github/workflows/docker-build-helm-integration.yml:426` | 4 |
| A rejected dispatch can leave the POST step green | Correct | `.github/workflows/docker-build-helm-integration.yml:380` | 5 |
| C8Run dispatch also ignores HTTP rejection | Correct | `.github/workflows/trigger-c8run-e2e-tests.yml:43` | 7 |
| C8Run telemetry omits the required checkout | Correct | `.github/workflows/trigger-c8run-e2e-tests.yml:52` | 7 |

The complete actionlint and Conftest gate, hosted runs, external workflow contract, and PR metadata checks were unavailable in the local review.
