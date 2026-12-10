I'm writing the final report now. I've read the diff, the seven commit messages and the skills, and the checks are done. `actionlint` isn't installed here.

# Final review: `e3250e60..HEAD`

**Setup.** There was no task statement, so the claimed cases come from the seven commit messages. They claim:
- SaaS E2E smoke tests for alwaysgreen
- version updates
- polling for the conclusion
- a polling timestamp
- a job timeout
- lint fixes

The change is one file, `.github/workflows/docker-build-helm-integration.yml`, so §2a (a change with no code) applies and the drift script was not run. I loaded `english-developer-style` and `test-authoring`. `docs-page-authoring` and `apm-authoring` are not in the skills directory, so I did not load them. `actionlint` and `conftest` are not installed here, so the CLAUDE.md lint checks were not run. I could not run `gh` and did not change any file.

## Item 1: Comments consistent with the code and with each other
*Analogue used: every statement the file makes about itself or another file.*

- **Wait-time comment** (`:423`, `# Wait up to 40 min (80 x 30s)`). The job has `timeout-minutes: 20`, so the loop is killed at 20 minutes and the comment is false. **Substantive.** Make the loop bound and the job timeout agree, and state the real figure.
- **Dead timeout branch** (`:445-446`). The line `Timed out waiting…` can never print for the same reason, and it does not print on a cancel either.
- **Header description** (`:1`). It says the workflow "runs Helm integration and E2E tests". The `helm-deploy` job did already pass `e2e-enabled: true`, so the Helm half is true. The new `name:` says "(SaaS + Helm)". I found no workflow that references the old name (`git grep` was clean), so the rename is safe. **None** for this item.
- **Coined terms.** None. `SaaS`, `downstream` and `dispatch` all have sources.

## Item 2: Claimed cases covered
*Analogue used: the claim is covered by the part of the file that implements it.*

| Claim (commit) | Covered by |
| --- | --- |
| Dispatch the SaaS smoke run (`4662bcd1`) | `trigger-saas-e2e`, step "Trigger repository_dispatch" |
| Versions use SNAPSHOT (`be150d28`) | the payload; it passes `zeebeVersion` as the built image tag |
| Poll for the conclusion (`7e66e244`) | the wait loop |
| Timestamp for polling (`863daee5`) | `trigger-time` step and the `created_at > $TRIGGER_TIME` filter |
| Job timeout (`4459b6fc`) | `timeout-minutes: 20` |

Commands the change tells the runner to run are the `curl` dispatch and the `gh api` polling. Nothing runs them outside this job, so the CI job and script column is `none` for both. Their outcomes depend on the following.

- **Finding A, substantive: the dispatch is never checked.** `curl -X POST` has no `--fail`. A 401, 403 or 404 exits 0 and the step goes green. The next step then polls for a run that was never created, until the timeout kills it at 20 minutes. Request `curl --fail-with-body` (or a check of the HTTP status) so a rejected dispatch fails in seconds.
- **Finding B, substantive: the run is not identified, so the wrong run can be picked.**
  - `head -n1` takes the newest run of the workflow created after the timestamp. Nothing ties that run to this PR. The payload carries `source_sha`, but the poll never uses it.
  - Two PRs dispatching close together can make one PR report the other's result.
  - The timestamp is taken after the `curl` returns. A run created within that gap fails `created_at > TRIGGER_TIME`, and the job waits until the timeout.
  - The timestamp comes from the runner clock and `created_at` from GitHub's, so clock skew widens the gap.
  - Request this: take the timestamp before the dispatch, and match the run on something the dispatch puts in it. Examples are a run name that carries `source_sha`, or the run's `display_title`.
- **Unclaimed hunk, substantive: `"slolatte"` was added to the actor allow-list** (`4662bcd1`, `:83`). No commit message claims it, and it changes who can trigger the workflow. Request a sentence that claims it, or move it to its own change.
- **Unclaimed hunk, taste: `be150d28` also adds `actions/checkout`.** It is needed for the local `uses: ./` action, so I did not make it a finding.

## Item 3: Boundaries, partitions, and the negative control
*Analogue used: configuration questions, and the change of the old mechanism.*

- **Limits on the same work (substantive).**
  - The loop allows 40 minutes (80 × 30s) and the job allows 20.
  - The `needs` jobs have their own limits, but each is checked before this job starts and not inside it.
  - The downstream workflow's own duration is unknown, and nothing here derives one limit from the other.
  - Request that the loop bound be derived from `timeout-minutes` (for example, 20 min minus the dispatch time), and a note on how long the downstream run normally takes.
- **Fault: downstream never starts.** This job fails only after 20 minutes. Findings A and B are the ways it gets there. The old workflow had no equivalent wait.
- **Fault: downstream run fails.** The step exits 1 with `Downstream workflow failed: <conclusion>` and no link to the run. Taste: print the run URL.
- **Observe-build-status is not the last step** (substantive). CLAUDE.md requires the CI-health step to be last in every job. Here it runs before the wait step, so it records `success` even when the wait fails or times out. Request moving it to the end.
- **Negative control.** There is no control arm anywhere in the change. A workflow cannot be run here, so no trial exists.
- **Added instructions: n/a.** This is a workflow, not a skill or instruction file.

## Item 3a: Level, placement, and the environment
*Analogue used: the file is a workflow, so I checked the layout and the gate.*

- **Job placement.** The new job sits beside the sibling jobs and follows their pattern (`permissions: { }`, `timeout-minutes`, observe step).
- **Missing `permissions` for checkout.** `permissions: { }` with `actions/checkout` is fine here because the repository is public. Not a finding.
- **Gate not run.** `actionlint` and `conftest` were not available, so I could not run the gate CLAUDE.md names. The writer should show both clean.

## Item 4: Names by content, not by position
**None.** The step and job names describe their content. The commit titles `fix linting` ×2 are generic but are not names the file refers to.

## Item 5: The failure report
*Analogue used: what a failure prints.*

- **Dispatch failure.** It prints nothing useful (Finding A).
- **Poll failure.** It prints the conclusion but not the run URL (taste, above).
- **Possible no-`jq`-match case.** If no run exists, the loop prints nothing between sleeps. Taste: print "no run yet".

## Item 6: What the writer says it verified
**None stated.** No commit message or description records a run of the workflow, a red run, or a negative case. Please state the run that dispatched and the run that polled, and one dispatch that fails.

## Item 7: Siblings of the change

- **Same dispatch pattern elsewhere.** `trigger-c8run-e2e-tests.yml` and `preview-env-smoke-test.yml` dispatch to the same repository, and the first one uses the same `curl` form. The same missing `--fail` applies to `trigger-c8run-e2e-tests.yml`. I did not read how it waits. Name it as an open defect or fix it in this change.
- **Hardcoded `8.9`.** `c8Version` is `"8.9"` and the workflow file is `..._8_9.yml`, while the Helm directory is an input defaulting to `camunda-platform-8.9`. A dispatch run for another version would still test 8.9. Taste.
- **Set-size claims.** No prose counts the jobs. The header description now lists the new behavior.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| "Wait up to 40 min" comment contradicts the 20-minute job timeout, and the timeout branch is unreachable | Substantive | `docker-build-helm-integration.yml:423`, `:445` | 1, 3 |
| Dispatch `curl` lacks `--fail`, so a rejected dispatch passes and the poll waits out the timeout | Substantive | `:379` | 2 |
| Poll picks the newest run with no tie to this PR's `source_sha`, and the timestamp is taken after the dispatch | Substantive | `:407`, `:427` | 2 |
| `slolatte` allow-list addition claimed by no commit message | Substantive | `:83` | 2 |
| Loop bound is not derived from `timeout-minutes` | Substantive | `:423`, `:356` | 3 |
| Observe step is not the last step, so a failed wait is recorded as success | Substantive | `:402` | 3 |
| No stated evidence of a run or a red case | Substantive | n/a | 6 |
| Print the downstream run URL and a "no run yet" line | Taste | `:430-445` | 5 |
| `trigger-c8run-e2e-tests.yml` has the same dispatch pattern | Taste (open defect) | `trigger-c8run-e2e-tests.yml:46` | 7 |
| Version `8.9` is hardcoded in the payload and the workflow file name | Taste | `:386`, `:423` | 7 |

**Checks I could not do:** `actionlint` and `conftest` (not installed), the drift script (it parses code, and this change has none), and an `sb` search (not on the path).
