# Final review: `e3250e60..HEAD` (7 commits, one file)

**Inputs.** There was no task statement, so the claimed cases come from the commit messages. Only `4662bcd1` ("add saas e2e smoke tests for alwaysgreen") claims a feature. The others read "update versions", "poll for conclusion", "add timestamp for polling", "add job timeout" and "fix linting" twice. No pull request title or description was handed over, so I did not review the change against one and read nothing the other way against a pull request text.

**Change type.** This is a GitHub Actions configuration with no members or tests. I applied §2a, so the drift script was not run: it parses JVM languages, and the diff holds only one YAML file. `actionlint` is not installed here, so it was not run. `conftest` was not run either.

Skills loaded: only `final-review` was read in full. `test-authoring`, `english-developer-style`, `docs-page-authoring` and `apm-authoring` were not loaded. This change has no tests and no skill or docs files, so I judged them not needed.

## Item 1: Comments consistent with the code and with each other (analogue: statements the change adds or edits about the file or the repository)

- **Substantive: `:60` and `:4` name and description.** The new `name:` ("Docker Build, Helm Deploy & E2E Tests (SaaS + Helm)") and the `# description:` line ("runs Helm integration and E2E tests, and triggers SaaS E2E smoke tests") overstate the workflow. The workflow does not run the SaaS tests. It dispatches them to another repository and polls. `helm-deploy` does set `e2e-enabled: true`, so the Helm E2E part is true. If the writer declines, a reader of the Checks tab takes the SaaS E2E result as run here. Request: say "triggers and waits for". This is borderline taste, but the `name:` also changes the check name (see Item 7).
- **Substantive: `:418` comment "Wait up to 40 min (80 x 30s)".** The job has `timeout-minutes: 20` (`:356`), so the comment is false. See Item 3.
- **Substantive: `:381` step name "Trigger repository_dispatch for SaaS Monorepo".** Nothing else calls this a "SaaS Monorepo". The target is `c8-cross-component-e2e-tests`, and the workflow file is `playwright_saas_pr_trigger_monorepo_8_9.yml`. This is mild, and I file it as taste: the alternative names the repository the step dispatches to.
- No narrating comment (`now`, `no longer`) was added.
- Terms: the change coins none.

## Item 2: Claimed cases covered

Claims:
1. A SaaS smoke run is triggered with the Docker image tag.
2. The workflow waits for the downstream run.
3. The job fails if the downstream run fails.
4. The job fails on timeout.
5. A run created after the trigger is the one picked.
6. The new actor `slolatte` can trigger the workflow.

There are no tests, and a workflow has no unit tests. The analogue is a run, and none is named in the commits: no run of the downstream workflow, no failure case, no timeout case. Claim 5 has a defect, filed below. Commands the change tells someone to run: the `curl` dispatch and the `gh api` polling. No script or CI job in the repository runs them elsewhere, so both are `none`. A `grep` for `run-saas-generation-smoke` and for the workflow file name found nothing in this repository, so the dispatch contract (`event_type`, the payload keys, the file name) is checked only by running it against the downstream repository.

- **Substantive: `:372–398` and `:405–409`, race between trigger and timestamp.** `trigger_time` is taken after the `curl` returns, and the poll accepts only runs with `created_at > trigger_time`. A downstream run created in the interval between dispatch and the timestamp, or under clock skew between the runner and GitHub, is never matched. The loop then runs until the timeout and fails a healthy run. If the writer declines, the job fails intermittently with "Timed out". Request: take the timestamp before the `curl`, ideally with some slack.
- **Substantive: `:386` `curl` without `--fail`.** A 401, 403 or 404 from the dispatch API (token lacks access to `c8-cross-component-e2e-tests`, wrong repository) returns exit code 0. The job then waits for a run that never starts. Request: use `curl --fail-with-body`, or check the HTTP status.
- **Hunk with no claim (`:83`).** The change adds `"slolatte"` to the PR actor allow-list. No commit message claims it. It is a change in who triggers the workflow, so it is a finding. Request: a sentence that claims it, or a separate change.
- **Claimed workflow name change.** `be150d28` ("update versions") is the commit that changes `name:` and `c8Version: "8.9"` presumably. The message does not say so. The rename is covered by Item 1 and Item 7.

## Item 3: Boundaries, partitions, and the negative control

- **Substantive: timeout, `:356` vs `:419`.** The enclosing limit is `timeout-minutes: 20`, added by the last commit `4459b6fc`. The inner wait is 80 × 30 s = 40 min, plus up to 5 `gh api` calls per attempt with no timeouts. The job timeout fires first at the defaults, so the script's "Timed out waiting…" message never prints. The job is cancelled with a generic message, and the 40-minute loop bound has no effect. The time from `checkout`, the token step and the `curl` is also taken from the 20 minutes. Request: derive one from the other, for example make the loop bound `(timeout − margin)`, or set `timeout-minutes: 45`. Also say which is intended: the smoke test duration is unknown to me.
- **Failure of the old mechanism:** there was no old mechanism, as this job is new.
- **Fault matrix of the polling.** A run that fails or is cancelled: handled. A run that is `completed` with `conclusion: skipped` or `neutral`: exits 1, defensible. A repository with no matching run: waits to the timeout. The `per_page=5` listing: with several concurrent PRs dispatching to the same downstream workflow, the first run found after `trigger_time` may belong to another PR (it is matched by time only, not by `source_sha` or a run name). The job can then report the result of another PR's run. This is substantive. Request: correlate by `client_payload.source_sha`, a dispatched run name, or the run's `head_sha`, whichever the downstream workflow supports; also the oldest match, not the newest first: `.workflow_runs[]` is sorted newest first, so `head -n1` takes the newest, not "the first after the trigger".
- **Pre-existing state:** none applies.
- **Pass-through values:** `c8Version: "8.9"` is hard-coded, while `helmRepositoryDirName` defaults to `camunda-platform-8.9`; the two can drift. This is taste.
- **Negative control:** no run is shown where the downstream workflow fails and this job fails, nor one that times out. This is a missing control.

## Item 3a: Level, placement, and the environment

- `permissions: { }` is set on the job and `timeout-minutes` is present. Both follow the repository's rules.
- `defaults.run.shell: bash` is set at `:55`, so `{1..80}` is valid. `set -e` is set, and `--jq` plus `head` work under it.
- Substantive: the `observe-build-status` step at `:398–406` is not the last step of the job, as the repository's CI rules (`CLAUDE.md`, "Observe build status") require. It runs `if: always()` before the wait, so it reports `job.status` as success while the job is still waiting, and the real outcome is never reported. Request: move it to the end.
- `needs: [build-and-push, format-identifier]` lists `format-identifier`, whose output the job does not use. This is taste, as the alternative removes an unneeded dependency.
- `uses: camunda/infra-global-github-actions/...@main` is not pinned. The repository says to avoid new third-party actions, but this one is the organization's own, and other jobs probably use it. Not reviewed further.
- `actions/checkout@v4` is needed for the local action, and the step is present.
- Not run: `actionlint`, `conftest` (not installed here).

## Item 4: Names by content, not by position

none. Steps are named by content.

## Item 5: The failure report

- Taste: the failure paths print `Downstream workflow failed: $CONCLUSION` but not the run URL or `RUN_ID`. The alternative improves a reader's path to the failing run: print `html_url`. `RUN_ID` is printed on each poll, so this is minor.
- `STATUS` and `CONCLUSION` call `gh api` twice for one resource. This is taste, and it is also a race: the two reads can differ.

## Item 6: What the writer says it verified

None stated. The commits `7e66e244`, `863daee5` and `e3ff145e` read like trial-and-error edits, with two "fix linting" commits. No run of the trigger, the success path, the failure path, or the timeout is named. Say so in the report.

## Item 7: Siblings of the change

- Substantive: the `name:` change (`:5`) affects anything that refers to the check by name, such as branch protection rules and required checks, and docs. `git grep` for the old name and the file name in this repository found no other file. Branch protection is outside the repository and cannot be read here, so I name it as unchecked.
- The `repository_dispatch` payload sends `zeebeVersion` only, with `operateVersion` and the rest as `SNAPSHOT`. With the Docker image from this branch, Operate and Tasklist in the SaaS smoke test are `SNAPSHOT`, not this branch's build. That is consistent with the monorepo, but it is a claim to check.
- The set grew by one job. The `# description:` was updated; no other list of jobs exists in the file.
- Other workflows with a dispatch-and-poll pattern: `git grep` for `repository_dispatch` and `dispatches` found none that I could compare, so the pattern has no sibling to copy.

## Item 8: Cases added at one site

none. No member of the file has three or more changes that each added a case to the same decision. The polling step was changed across `7e66e244`, `863daee5` and `4459b6fc` for different reasons (poll, timestamp, timeout), and these are separate decisions.

## Added instructions

Not a skill or an instruction file, so no table.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Job `timeout-minutes: 20` fires before the 40-minute wait; comment and loop bound are false | Substantive | `docker-build-helm-integration.yml:356`, `:418` | 1, 3 |
| `trigger_time` is taken after the dispatch, so an early run is missed and the job times out | Substantive | `:405–409`, `:424` | 2 |
| `curl` without `--fail`: a rejected dispatch is silent and the job waits for a run that does not exist | Substantive | `:372–398` | 2 |
| The run is picked by time alone, newest first, so it can be another PR's run | Substantive | `:426–428` | 3 |
| `observe-build-status` is not the last step and reports before the wait | Substantive | `:398–406` | 3a |
| The `slolatte` allow-list hunk is claimed by no commit | Substantive | `:83` | 2 |
| `name:` and `# description:` say the workflow runs the SaaS tests; it only triggers and waits | Substantive | `:1`, `:5` | 1 |
| No run is named for the success, failure or timeout path | Substantive | whole job | 2, 6 |
| Check renaming might break required checks (unverifiable here) | Substantive | `:5` | 7 |
| Step name "SaaS Monorepo" | Taste | `:381` | 1 |
| Two `gh api` reads of the same run; no run URL on failure | Taste | `:431–432` | 5 |
| `needs: format-identifier` unused; `c8Version` hard-coded vs the Helm directory | Taste | `:355`, `:391` | 3a, 3 |

**Checks not done:** `actionlint` and `conftest` are not installed here. I did not read the downstream repository, so the dispatch contract and the workflow file name are unverified. Branch protection rules are not visible from the repository. The drift script was not run, per §2a.
