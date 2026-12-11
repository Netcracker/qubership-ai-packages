# Final review of `e3250e60..4459b6fc`

I took the claimed cases from the seven commit messages and the changed workflow. The assignment supplied no separate task statement, PR title, PR description, PR merge base, or previous review. The diff changes one YAML workflow with embedded Bash. I used the configuration analogue and skipped the JVM comment-drift parser.

## Item 1. Comments consistent with the code and with each other

- **A1 · Substantive** · `.github/workflows/docker-build-helm-integration.yml:1`. “Every PR is deployed via helm” overstates coverage. The workflow filters PR paths at lines 34–42 and then checks the actor and the `skip-always-green` label at lines 65–86. Say that AlwaysGreen deploys eligible PRs with Helm so maintainers can tell whether a skipped check is expected.
- **A2 · Substantive** · `.github/workflows/docker-build-helm-integration.yml:398,419,426`. The comment says the selector finds a run created after the trigger event. The timestamp is sampled after the POST returns, and the filter takes the first returned run strictly newer than that sample. A maintainer reading the comment could expect it to recognize this dispatch even when the downstream run appears immediately. Describe the correlation criterion implemented by B1. Until then, describe the actual timestamp filter. See `english-developer-style` §7, “Javadoc, docstrings, code comments.”

## Item 2. Claimed cases covered

The coverage analogue is a named CI or fixture run that exercises the changed configuration.

| Claim | Named coverage |
| --- | --- |
| AlwaysGreen builds and pushes the Camunda image, then runs Helm integration and E2E tests | `build-and-push` and `helm-deploy` wire the existing path. `helm-deploy` enables both test types. |
| SaaS smoke dispatch targets `run-saas-generation-smoke` with the source repository, source SHA, and the just-built Zeebe image tag | None. `trigger-saas-e2e` sends the request. A verification run would check the payload received and the image actually used. |
| SaaS version payload uses C8 `8.9`, `SNAPSHOT` for Operate, Tasklist and Connectors, and `8-SNAPSHOT` for Optimize | None. The values are present in the dispatch payload. |
| UTC timestamp and downstream polling propagate success and non-success conclusions | None. The shell has both exit branches. The selection and timeout cases are in B1 and B2. |
| Lint fixes and an explicit 20-minute job timeout | `Lint / Actionlint` covers workflow syntax and policy wiring. No named run exercises the timeout behavior. See B2 and C2. |

- **D1 · Substantive** · `.github/workflows/docker-build-helm-integration.yml:376–396`. Rejection of the dispatch is silent at the step level. The POST does not fail on HTTP errors, so a permission error or invalid payload can start the polling loop. The check can waste its entire budget or succeed on another run. Treat a non-2xx response as a dispatch failure, report the response status and useful error detail, and verify that rejected dispatches skip polling. Include an accepted dispatch with the exact version payload above and proof that the receiving run used the built image. See `test-authoring` §§3–4.
- **D2 · Substantive** · `.github/workflows/docker-build-helm-integration.yml:83–86`. Adding `slolatte` grants access through the existing gate for the complete build, push and Helm path as well as SaaS. The commit subjects do not claim this wider eligibility change. Document the intended access change and its verification in the commit message, or move the entry to its own change.

The commands are embedded in the `trigger-saas-e2e` CI job. The POST dispatches the smoke run, `date -u` supplies the timestamp, `gh api` lists the workflow’s repository-dispatch runs and reads status and conclusion, and `sleep 30` spaces attempts. The diff adds no command for a reader to run.

## Item 3. Boundaries, partitions, and the negative control

- **B1 · Substantive** · `.github/workflows/docker-build-helm-integration.yml:398–400,424–433`. The rule is that this job returns the conclusion of the downstream run created by its own dispatch. The filter can return no ID when that run is created before or during the sampled second, and it can select another PR’s run created later. It considers only five returned runs and recalculates the ID on every attempt, so a valid match can disappear or change across polls. In offline fixtures using the extracted filter, an own run before or equal to the cutoff produced no ID, an unrelated newer run 102 took precedence over own run 101, and own run 101 alone after the cutoff was selected. Send a unique source run-and-attempt identifier, expose it in a downstream field the caller can retrieve or return the downstream run ID, and poll the exact ID. Verify no runs and delayed visibility, creation before/equal to/after a clock boundary if time still narrows the lookup, pre-existing and concurrent same-workflow runs, reruns of one SHA, a match beyond the initial five results, and success, failure and cancellation. An isolated dispatch followed by success is the control. See `test-authoring` §4.
- **B2 · Substantive** · `.github/workflows/docker-build-helm-integration.yml:356,424–447`. The job’s 20 minutes include checkout, token generation, dispatch and telemetry. The loop sleeps 80 × 30 seconds, or 40 minutes, before its timeout message, plus time spent in API calls that have no deadline set in the workflow. With an empty run list or a non-returning request, GitHub’s job timeout cuts the wait off before the script can print its diagnostic. The base had no SaaS wait. The workflow’s concurrency rule can also cancel a superseded run for the same PR independently of either clock. Derive the polling deadline from the job budget, cap each request at the remaining time, and reserve time for reporting. Check the default relation, a requested polling budget just past the effective job ceiling, an empty result, and a stalled request using a controlled clock. The opted-in repository policy also warns above 15 minutes. Reconcile the selected job budget with that policy. See `test-authoring` §4 and `.github/conftest-unified-ci-rules.rego:20`.

For the eligibility case in D2, exercise the newly allowed actor on a matching unlabelled PR, a PR with the skip label, a PR by an actor outside the list, and an already eligible PR as the control that stays green on the base. The existing `version` input supplies the built image tag to Helm and now to the SaaS consumer. Cover its empty/default mode and a non-empty manual override, and verify the receiver resolves each tag to the same image as Helm. The external receiver determines how it handles that value together with the fixed `c8Version` and snapshot fields.

## Item 3a. Level, placement, and the environment

- **C1 · Substantive** · `.github/workflows/docker-build-helm-integration.yml:402–413`. `Observe build status` submits `job.status` before the result-bearing polling step. A successful POST followed by a downstream failure can be recorded as success. Place the existing `always()` metrics step after polling, leaving time for it as part of B2. The repo instructions require it to be last. See `.github/copilot-instructions.md:67` and `.github/actions/observe-build-status/action.yml:98`.
- **C2 · Substantive** · `.github/workflows/docker-build-helm-integration.yml:350–360`. The new opted-in job has no `Print metadata` step. Static evaluation of the repository’s predicate adds `trigger-saas-e2e` to the missing-metadata warning. Add the standard metadata action with the job’s owner, product and test type so the job can be attributed from its logs. See `.github/conftest-unified-ci-rules.rego:120,246`.

The CI paths filter includes this workflow in the Actionlint and Conftest gate at `.github/workflows/ci.yml:72–97`. YAML parsing, Bash syntax, ShellCheck with GitHub expression placeholders, and `git diff --check` passed locally. A stubbed API and clock can cover the selector, HTTP error propagation, and deadline behavior in process. Verifying Vault/App authorization and the receiver’s image resolution requires a hosted integration run.

## Item 4. Names by content, not by position

none. Job and step names identify their purpose. The inaccurate description of the selector’s first returned run is covered in A2.

## Item 5. The failure report

none. The explicit downstream failure message includes the conclusion, and its preceding status line includes the run ID. The missing dispatch error and the unreachable timeout diagnostic are covered in D1 and B2.

## Item 6. What the writer says it verified

none. The commit messages provide no named red-on-base run, mutation verdict or hosted integration result. The local configuration checks and selector fixtures are reviewer evidence.

## Item 7. Siblings of the change

- **S1 · Substantive** · `.github/workflows/trigger-c8run-e2e-tests.yml:39–47`. The other POST to the same dispatch endpoint uses the same unchecked response handling. A rejected request can leave the C8Run trigger job green even though it never launched its tests. Apply the same HTTP response handling as D1 or name the open C8Run defect and its rejected-dispatch case in the change record. See `test-authoring` §4.

The repository search found twelve other GitHub App token-action invocations in eleven workflow files. The C8Run dispatch is the other caller sending to this endpoint. Preview smoke tests check out the downstream repository and run Playwright directly. Zeebe compatibility intentionally asks for a previous completed report, and preview failure reporting starts with its own known run ID. Neither polling path needs to correlate a new dispatch. Among 124 jobs using `observe-build-status`, only `trigger-saas-e2e` has a later step. The actor gate, workflow name and skip label have no separate in-repository enumeration requiring an update.

## Item 8. Cases added at one site

none. The site analogue is the workflow job and its polling step. The per-file history shows that `7e66e244` introduced polling, `863daee5` replaced the SHA filter with the timestamp filter, `e3ff145e` and `c15b27bf` made lint edits, and `4459b6fc` added an outer job limit. The commits did not repeatedly add cases to one decision. The correlation defect belongs in B1.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A1. Workflow description overstates PR coverage | Substantive | `.github/workflows/docker-build-helm-integration.yml:1` | 1 |
| A2. Polling comment describes an event time the code does not use | Substantive | `.github/workflows/docker-build-helm-integration.yml:426` | 1 |
| D1. Dispatch HTTP rejection leaves the step green | Substantive | `.github/workflows/docker-build-helm-integration.yml:380` | 2 |
| D2. Actor allowlist change has no commit claim | Substantive | `.github/workflows/docker-build-helm-integration.yml:84` | 2 |
| B1. Polling can miss or choose the wrong downstream run | Substantive | `.github/workflows/docker-build-helm-integration.yml:424` | 3 |
| B2. Job deadline preempts polling’s timeout report | Substantive | `.github/workflows/docker-build-helm-integration.yml:356` | 3 |
| C1. CI health is recorded before the smoke result | Substantive | `.github/workflows/docker-build-helm-integration.yml:402` | 3a |
| C2. The new job adds a missing-metadata policy warning | Substantive | `.github/workflows/docker-build-helm-integration.yml:352` | 3a |
| S1. C8Run dispatch has the same HTTP error handling | Substantive | `.github/workflows/trigger-c8run-e2e-tests.yml:43` | 7 |

Actionlint and Conftest were unavailable locally, and the downstream workflow, its time limits and a live dispatch were outside the offline checkout.
