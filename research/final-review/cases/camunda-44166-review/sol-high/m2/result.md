Reviewed `e3250e60dd8a68eaab064b7260cc5223d2fabab2..4459b6fc`. The main merge blockers are that the poll can report another dispatch’s result, and the 20-minute job limit cuts off the advertised 40-minute wait.

I took the claimed cases from the seven commit messages and checked them against the workflow. There was no separate task statement, PR title or description, PR merge base, or previous report. The diff changes one GitHub Actions workflow, so I used the configuration form and inspected the embedded Bash directly. The JVM comment-drift script was inapplicable. The working tree is clean. [Workflow under review](.github/workflows/docker-build-helm-integration.yml)

## 1. Comments consistent with the code and with each other

**F1 · Substantive.** The description says “every PR is deployed via helm.” The path filter, actor allowlist, and `skip-always-green` label exclude PRs. A reader could interpret an absent check as a CI failure or assume a skipped PR was tested. Describe the scope as eligible PRs and manual runs. The comments about selecting the first run and waiting up to 40 minutes are covered by F4 and F5. [Workflow description](.github/workflows/docker-build-helm-integration.yml:1) · [English developer style §4 and §7](.agents/skills/english-developer-style/SKILL.md:61)

## 2. Claimed cases covered

| Commit claim | Named check or evidence |
| --- | --- |
| `4662bcd1` adds SaaS smoke tests to AlwaysGreen. Eligible PRs and manual runs dispatch `run-saas-generation-smoke` to `c8-cross-component-e2e-tests` with the source repository, SHA, and built image tag. | None. `trigger-saas-e2e` is the job under review. |
| `be150d28` updates component versions. SaaS stays on `8.9`, with `SNAPSHOT` for Operate, Tasklist, and Connectors and `8-SNAPSHOT` for Optimize. | None for downstream acceptance or image resolution. |
| `7e66e244` polls for a conclusion. A pending run keeps polling, success exits zero, and a completed non-success exits one. | None for `Downstream workflow succeeded!` or `Downstream workflow failed: $CONCLUSION`. |
| `863daee5` adds a UTC timestamp for polling. | None that verifies the matching run is the one dispatched. The reviewer’s `jq` check is in F4. |
| `e3ff145e` and `c15b27bf` fix linting. | The configured `CI / Lint / Actionlint` job covers the workflow. Local Bash syntax and ShellCheck passed on all three new shell blocks. |
| `4459b6fc` adds a 20-minute job timeout. The script also promises `Timed out waiting for downstream workflow to complete.` | None for which limit fires or what the caller sees. See F5. |

The exact command forms live in `trigger-saas-e2e`. The POST with `curl -X POST`, the Accept and Authorization headers, and `-d` sends the dispatch payload. `date -u +"%Y-%m-%dT%H:%M:%SZ"` writes the cutoff through `$GITHUB_OUTPUT`. `gh api` lists runs with `event=repository_dispatch&per_page=5`, filters on `.created_at`, and pipes IDs to `head -n1`. Two more `gh api` calls read `.status` and `.conclusion`, and `sleep 30` sets the polling interval. I found no independent job exercising those exact forms with this payload and downstream workflow. The configuration selects `ubuntu-latest` and supplies no version matrix for the CLI tools. [Workflow commands](.github/workflows/docker-build-helm-integration.yml:376) · [Configured lint job](.github/workflows/ci.yml:72)

**F2 · Substantive.** The branch carries no named run that verifies the dispatch contract. Record an eligible PR run and a manual run with a custom tag. Show that the downstream workflow starts with the recorded source SHA, resolves the four snapshot versions, and tests the image digest produced by `build-and-push`. Record both a successful and a failed downstream conclusion at the caller. Otherwise a green local lint result leaves the receiving workflow, the image under test, and the status propagation unverified. [Dispatch payload](.github/workflows/docker-build-helm-integration.yml:384) · [Test authoring §3](.agents/skills/test-authoring/SKILL.md:136)

**F3 · Substantive.** The addition of `slolatte` expands eligibility for the existing image-build and Helm jobs as well as the new SaaS job. The commit messages leave that policy change unstated. Claim it explicitly and show `should-run` outcomes for the new actor, an already eligible actor, an unlisted actor, and an eligible actor with the skip label, or move the allowlist change to its own commit. Otherwise the eligibility expansion ships without a stated intent or a control. [Actor gate](.github/workflows/docker-build-helm-integration.yml:65)

## 3. Boundaries, partitions, and the negative control

**F4 · Substantive. The poll can miss its own run or report another run’s result.** The timestamp is recorded after the POST. With cutoff `15:00:00Z`, the exact `jq` filter returned no ID for a run at `14:59:59Z` or `15:00:00Z`, and returned run `42` at `15:00:01Z`. When unrelated run `43` appeared ahead of `42`, the pipeline selected `43`. The five-result window can also omit `42` entirely. The rule is that the source job reports the conclusion of its specific dispatch. Use a dispatch-specific identity to obtain and pin the downstream run ID. Cover a same-second start, a later unrelated run as the negative control, overlapping dispatches or reruns, and an empty result. Otherwise a successful unrelated run can make a failed or missing smoke run appear green. [Timestamp capture](.github/workflows/docker-build-helm-integration.yml:398) · [Run selection](.github/workflows/docker-build-helm-integration.yml:426)

**F5 · Substantive. The runner stops the job before the poll can report its own timeout.** The 20-minute job budget starts before checkout, token generation, dispatch, and metrics. The poll allows 80 sleeps of 30 seconds, or 40 minutes before API time. A missing run therefore hits the job timeout before the script prints its diagnostic. A stalled API call has no deadline set by the workflow and is subject to the same job cutoff. Raising the job limit just past 40 minutes still leaves setup and API time unbudgeted. The hosted-runner ceiling is six hours, and the GitHub App installation token expires one hour after minting. The downstream timeout is outside this checkout. Derive the job and polling limits from one budget, bound each request by the remaining time, and reserve time for the final diagnostic and metrics. Verify which limit fires and what it prints for a missing run, a stalled request, and a completion just before the deadline. The review base had no SaaS waiter to compare. [Job limit](.github/workflows/docker-build-helm-integration.yml:356) · [Polling limit](.github/workflows/docker-build-helm-integration.yml:424) · [Test authoring §4](.agents/skills/test-authoring/SKILL.md:269)

**F6 · Substantive. The workflow rename breaks cancellation across the transition.** The concurrency group includes `github.workflow`, so an in-flight run under the old name and a run under the new name have different groups for the same PR. Both can build and push the same PR-number image tag. Preserve the existing concurrency key across the rename and verify the transition with an old run already in progress. [Concurrency group](.github/workflows/docker-build-helm-integration.yml:44) · [PR image tag](.github/workflows/docker-build-helm-integration.yml:217)

The setting shared with the new consumer is the resolved `image-tag`. Helm receives it with an explicit Harbor repository, while SaaS receives the tag as `zeebeVersion`. F2 covers the existing custom-tag input. The Helm branch, directory, scenario, deployment TTL, and short name remain Helm inputs. F3 covers the trigger controls, and F8 covers dispatch rejection.

## 3a. Level, placement, and the environment

**F7 · Substantive.** `Observe build status` runs before the poll. It can submit `success` for a job whose downstream tests later fail or time out. Move it after the poll as the final `always()` step and verify the recorded result for a downstream failure. The existing path filter registers the file for workflow linting. Local response fixtures can check run selection and exit behavior, while the cross-repository contract in F2 requires GitHub Actions. [Metrics step](.github/workflows/docker-build-helm-integration.yml:402) · [Repository metrics guidance](docs/monorepo-docs/ci.md:310)

## 4. Names by content, not by position

None beyond F4. The job and step names describe their operations. The “first run” comment refers to the selection defect covered there.

## 5. The failure report

**F8 · Substantive.** The dispatch POST does not check the HTTP status. A response such as `403` or `422` can leave `curl` with exit status zero, so the workflow polls even though GitHub rejected the dispatch. Require HTTP `204` and report the target, response status, and error body on rejection. Verify accepted dispatch, authorization rejection, invalid payload, and transport failure separately. The polling logs already print the selected run ID, status, and conclusion. [Dispatch step](.github/workflows/docker-build-helm-integration.yml:376) · [Test authoring §7](.agents/skills/test-authoring/SKILL.md:391)

## 6. What the writer says it verified

None. The seven commits state no red-on-base run, mutation verdict, or observed failing workflow case. The local YAML, Bash, ShellCheck, and `git diff --check` results are consistency checks. The reviewer’s `jq` examples separately demonstrate the selection defect.

## 7. Siblings of the change

**F9 · Substantive.** The C8Run workflow POSTs to the same endpoint with the same HTTP-status omission. A rejected `run-c8run-tests` dispatch can leave its trigger step green. Apply the response check there too or record the C8Run path and rejected-response case as an open defect. [C8Run dispatch step](.github/workflows/trigger-c8run-e2e-tests.yml:39)

The preview smoke workflow uses the same test repository and App but checks out the tests and runs Playwright locally. The Zeebe compatibility workflow lists runs to find a previous report, so it has no dispatch to correlate. I scoped the 12 App-token and 48 metrics-action workflow files to the shared destination and dispatch path, plus the metrics callers in the changed workflow and the lint job. Searches for the old workflow name, the skip label, and neighboring allowlist entries found no second registry or current documentation to update.

## 8. Cases added at one site

None. The configuration history adds polling once, replaces the selector once, makes lint edits, and adds the outer job timeout. No site accumulates cases for the same decision across the seven commits.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| F1. Description overstates PR eligibility | Substantive | `docker-build-helm-integration.yml:1` | 1 |
| F2. Downstream payload, image, and result lack a verified run | Substantive | `docker-build-helm-integration.yml:384` | 2 |
| F3. Actor allowlist expansion is unclaimed | Substantive | `docker-build-helm-integration.yml:84` | 2 |
| F4. Poll can report the wrong run | Substantive | `docker-build-helm-integration.yml:426` | 3 |
| F5. Job timeout preempts the poll deadline | Substantive | `docker-build-helm-integration.yml:356` | 3 |
| F6. Rename changes the concurrency group | Substantive | `docker-build-helm-integration.yml:46` | 3 |
| F7. Metrics sample status before polling | Substantive | `docker-build-helm-integration.yml:402` | 3a |
| F8. HTTP rejection can appear to be a successful dispatch | Substantive | `docker-build-helm-integration.yml:380` | 5 |
| F9. C8Run has the same HTTP-status gap | Substantive | `trigger-c8run-e2e-tests.yml:43` | 7 |

Actionlint and Conftest were unavailable locally, and the downstream workflow, its timeout, and live run history could not be verified from this checkout.
