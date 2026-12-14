# Final review

Reviewed all seven commits in `e3250e60dd8a68eaab064b7260cc5223d2fabab2..HEAD`. I took the claimed cases from `git log` because there was no separate task statement. No PR title, description, merge base, or previous review was supplied. The review covers one GitHub Actions workflow and its embedded Bash. All line numbers refer to that workflow unless another file is named. [docker-build-helm-integration.yml](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-g7dhrznt/session/.github/workflows/docker-build-helm-integration.yml)

## 1. Comments consistent with the code and with each other

- **The workflow description overstates PR coverage.** Line 1 says “every PR is deployed via helm.” The path filter, actor allowlist, and `skip-always-green` label restrict which PRs reach deployment. Describe the eligible PRs and manual runs. `english-developer-style` §4.
- **The timestamp is recorded after the dispatch response.** The step at line 398 calls it the trigger timestamp, and line 426 says the selector looks for a run created after the trigger event. The clock is read after the POST returns. If the timestamp remains part of discovery, name when it is captured and document the cutoff the selector actually uses. The separate 40-minute comment is covered by the deadline finding in item 3. `english-developer-style` §4.

## 2. Claimed cases covered

The workflow steps below configure the claimed behavior. The range supplies no named behavioral test or recorded CI run for these cases.

| Commit claim | Case and configured workflow step | Named coverage or recorded run |
|---|---|---|
| `4662bcd1` adds AlwaysGreen SaaS smoke tests | `Trigger repository_dispatch for SaaS Monorepo` POSTs `run-saas-generation-smoke` with the source repository, SHA, and newly built image tag | None |
| `be150d28` updates versions | The same POST sends `c8Version: 8.9`, the build output as `zeebeVersion`, `SNAPSHOT` for Operate, Tasklist, and Connectors, and `8-SNAPSHOT` for Optimize | None showing that the downstream workflow accepts the payload and resolves those images |
| `7e66e244` polls for a conclusion | `Wait for downstream workflow to finish` polls while the run is pending, exits zero for `success`, and exits one for other completed conclusions or polling exhaustion | None |
| `863daee5` adds timestamp-based polling | `Get trigger timestamp` writes `date -u +"%Y-%m-%dT%H:%M:%SZ"` to `GITHUB_OUTPUT`. The wait step lists the workflow’s five latest dispatch runs, filters with `created_at > TRIGGER_TIME`, and takes the leading ID with `head -n1` | None. The local filter check in item 3 is reviewer evidence |
| `e3ff145e` and `c15b27bf` fix lint | Loop variable and shell quoting in the timestamp step and the two run-status lookups | `ci / actionlint` is configured to run. The three Bash blocks passed local syntax and ShellCheck checks |
| `4459b6fc` adds a job timeout | `trigger-saas-e2e` sets `timeout-minutes: 20` and empty job permissions. The wait step sleeps for 30 seconds between polls | None exercising the deadline or verifying the app token can dispatch and read run status |

**Missing behavioral evidence.** Record a cross-repository run that accepts the exact payload, resolves the snapshots, uses the image produced by the caller, and propagates the downstream result. Add local tests for the polling outcomes and deadline in item 3. `test-authoring` §§3–4.

**Unclaimed eligibility and dependency changes.** Line 84 adds `slolatte` to the allowlist for the entire AlwaysGreen workflow, including Helm. Line 355 makes the SaaS job depend on `format-identifier` without consuming its output, so a failure in Helm identifier formatting also skips SaaS. State and verify each intended behavior, or remove or move the corresponding hunk.

## 3. Boundaries, partitions, and the negative control

- **The poller can miss its run or accept another dispatch’s result.** The rule is that the caller’s result must come from the downstream run created by that dispatch. The selector at lines 427–428 uses the workflow, event kind, timestamp, and first page. Local `jq` checks showed that a run created while the POST response was in flight or in the cutoff second yields no match. The intended run one second later was selected when alone. A newer unrelated run was selected when both appeared. The intended run was invisible when sixth newest. The selector also runs again on every iteration, so it can switch IDs after observing a pending run. Correlate the dispatch to one downstream run and retain that ID. Add cases for the cutoff and its neighbors, an empty list, competing and pre-existing runs, and a second dispatch arriving while the intended run is pending. `test-authoring` §4.
- **The job deadline preempts the polling deadline.** Lines 356 and 424–447 give the job 20 minutes from startup and the loop 40 minutes of sleeps plus API time. If no matching run appears, the earlier branch revision could reach the script’s timeout message after roughly 40 minutes plus request time. At `HEAD`, GitHub stops the job at 20 minutes, with checkout, token setup, dispatch, and metrics already consuming part of that budget. A stalled API call has no explicit request timeout, so the earlier loop had no script-level bound for that fault and the current job can be stopped during the call. Raising only the loop budget leaves the 20-minute limit in force. Derive the polling deadline and request timeouts from the job budget, leaving time for the timeout diagnostic and metrics. Verify both faults at the default and with the polling budget raised past the enclosing limit. `test-authoring` §§4, 10.
- **The trigger controls and inherited manual input lack coverage.** Exercise an eligible PR and a manual run, with an already eligible Helm PR as the base-green control. Check the skipped-label and unlisted-actor PRs separately. The existing manual `version` override already supplies the image tag to Helm at line 343 and now reaches the SaaS consumer as `zeebeVersion` at line 390. Verify both the generated tag and an existing valid override such as `8.9.0-SNAPSHOT-custom` against the downstream image resolver. `test-authoring` §§3–4.

## 3a. Level, placement, and the environment

**CI health records the job before the smoke result is known.** `Observe build status` reads `${{ job.status }}` at lines 402–408, before the wait at line 413. A rejected downstream result can therefore leave a success metric. Move the observer to the final step and verify the metric on a downstream failure.

Run selection and exit behavior can be tested locally with fixture responses and a controlled clock. Payload acceptance, image resolution, and token permissions require the cross-repository run in item 2. The existing CI path filter registers the workflow for lint. YAML parsing, Bash syntax, and ShellCheck passed locally. [CI lint job](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-g7dhrznt/session/.github/workflows/ci.yml:72)

## 4. Names by content, not by position

None. The job and step names identify their operations, and the change adds no ordinal test IDs or positional cross-references. The “first run” comment describes the selector reviewed in items 1 and 3.

## 5. The failure report

- **An HTTP rejection can leave the dispatch step green.** The POST at line 380 uses `curl` without HTTP failure handling. A `403` or `422` can return shell status zero and send the job into polling. Fail at the dispatch step on a non-success response and report the target, HTTP status, and API error. Add a rejected-dispatch case that asserts polling never starts.
- **The timeout summary omits the last observed state.** Line 446 prints the same message when discovery found no run and when a known run stayed pending. Report the workflow and dispatch identifier, elapsed time, and the last run ID and state, or explicitly report that discovery found no run. `test-authoring` §7 and `english-developer-style` §7.

## 6. What the writer says it verified

None. The commit messages supply no named passing behavioral run, red run on the base, or mutation verdict. The local checks above are reviewer checks.

## 7. Siblings of the change

- **C8Run shares the HTTP rejection behavior.** The other caller of the same repository dispatch endpoint also uses `curl` without HTTP failure handling. Its event type differs and it has no conclusion poller. Apply the same dispatch failure check there or record the open defect. [trigger-c8run-e2e-tests.yml](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-g7dhrznt/session/.github/workflows/trigger-c8run-e2e-tests.yml:39)
- **C8Run invokes the local metrics action without checkout.** The new SaaS job checks out the repository before calling the action. The C8Run job calls the same local action without a checkout, which the action requires to load. Add checkout there or record the open defect. [C8Run metrics step](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-g7dhrznt/session/.github/workflows/trigger-c8run-e2e-tests.yml:49) · [Action prerequisite](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-g7dhrznt/session/.github/actions/observe-build-status/action.yml:1)

I checked metrics placement across 124 calls in 48 workflow files. The new SaaS call was the only one followed by another step. The preview smoke workflow runs Playwright directly, and the standalone Helm workflow calls a reusable workflow. Neither selects a dispatch result by timestamp. Searches for the old AlwaysGreen name, gate, job names, and counts found no stale sibling enumeration.

## 8. Cases added at one site

None. The per-file history shows the wait step was introduced in `7e66e244`, changed from SHA matching to timestamp matching in `863daee5`, and edited for shell lint in `e3ff145e` and `c15b27bf`. Those edits replaced one selection rule and adjusted syntax. No series of commits added cases to the same decision.

## Findings index

| Finding | Label | File and line | Item |
|---|---|---|---|
| PR coverage is overstated | Substantive | `docker-build-helm-integration.yml:1` | 1 |
| Timestamp description names the wrong event | Substantive | `docker-build-helm-integration.yml:398,426` | 1 |
| Dispatch and polling lack behavioral evidence | Substantive | `docker-build-helm-integration.yml:376,413` | 2 |
| Eligibility and job dependency changes are unclaimed | Substantive | `docker-build-helm-integration.yml:84,355` | 2 |
| Polling can use the wrong downstream run | Substantive | `docker-build-helm-integration.yml:427` | 3 |
| Job timeout preempts the polling deadline | Substantive | `docker-build-helm-integration.yml:356,424` | 3 |
| Trigger controls and manual tag lack coverage | Substantive | `docker-build-helm-integration.yml:65,390` | 3 |
| Metrics precede the smoke result | Substantive | `docker-build-helm-integration.yml:402` | 3a |
| HTTP rejection can leave the dispatch step green | Substantive | `docker-build-helm-integration.yml:380` | 5 |
| Timeout summary omits the last state | Substantive | `docker-build-helm-integration.yml:446` | 5 |
| C8Run shares the HTTP rejection behavior | Substantive | `trigger-c8run-e2e-tests.yml:43` | 7 |
| C8Run metrics action requires checkout | Substantive | `trigger-c8run-e2e-tests.yml:49` | 7 |

The working tree is clean. Both drift modes returned no entries because they parse JVM members, so I reviewed the YAML and Bash history manually. `actionlint` and `conftest` were unavailable locally, and the external workflow and live GitHub behavior were outside the supplied local review inputs.
