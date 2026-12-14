# Final review: `e3250e60..HEAD`, seven commits, `.github/workflows/docker-build-helm-integration.yml` only

**Inputs.** No task statement and no pull request title, description or merge base were handed over. I took the claimed cases from the seven commit subjects; the commits have no bodies. The change is a CI configuration with no code, so every item below uses the §2a analogue for a configuration. I ran `comment-drift.py <base>` and `--history <base>`. Both exit 0 and print nothing, because they parse JVM sources and this diff has only YAML. `actionlint` and `conftest` are not installed, so I checked the two `.rego` policies by reading them. There was no previous report.

## Item 1: comments consistent with the code and with each other

*Analogue: every statement the change adds about the workflow.*

- **`:424` "Wait up to 40 min (80 x 30s)" is false.** The job's `timeout-minutes: 20` (`:356`) cancels the run at 20 minutes. That 20 minutes also includes checkout, token generation and the dispatch. The request is a comment that states the bound actually enforced; the limit itself is filed under Item 3. If declined, a reader sizing the downstream workflow believes there are 40 minutes of headroom.
- **`:426` "Grab the first run created after the trigger event" is false.** The runs endpoint returns runs newest first, so `head -n1` picks the newest matching run, not the first one created after the trigger. The request is to reword the comment once the selection is fixed (Item 3). If declined, a maintainer debugging a misattributed result trusts the comment over the code.
- The header `# description` (`:1`) is true: the base already had `e2e-enabled: true` at `:331`. No terms are coined.

## Item 2: claimed cases covered

| Claim (commit) | Section that handles it |
| --- | --- |
| add SaaS E2E smoke tests (`4662bcd1`) | `trigger-saas-e2e`, `:352–396` |
| update versions (`be150d28`) | payload `:391–394`; the added checkout is needed by the local `observe-build-status` action, so it is part of the claim |
| poll for conclusion (`7e66e244`) | `:413–447` |
| add timestamp for polling (`863daee5`) | `:398–400`, `:416`, `:427–428` |
| fix linting ×2 (`e3ff145e`, `c15b27bf`) | shellcheck quoting and an unused loop variable; I could not rerun it because `actionlint` is absent |
| add job timeout (`4459b6fc`) | `:356`; `:357 permissions: { }` comes with it, as the `default GITHUB_TOKEN permissions` deny rule requires |

No commands are documented, so there are no command claims.

**Reading the claims the other way:**

- **Unclaimed hunk at `:84`: `"slolatte"` is added to the `should-run` actor allowlist** (commit `4662bcd1`). This changes who triggers the whole workflow, including the GKE Helm deploy, and no subject claims it. The request is a sentence in the commit message that claims it, or a separate commit. If declined, an access change to a workflow that pulls Vault secrets lands hidden inside a feature commit.

## Item 3: boundaries, partitions, and the negative control

- **Limits: the inner wait limit never fires first.** The loop allows 80 × 30 s plus three `gh api` calls per iteration, which is more than 40 minutes. The job allows 20 minutes, starting before checkout. So the job is always cancelled first: its status becomes `cancelled` and it never prints "Timed out waiting…". The `>15` `timeout-minutes` warn rule in `conftest-unified-ci-rules.rego` also fires on this job. The request is to derive one limit from the other: a loop deadline below the job timeout, both set from the downstream workflow's measured duration. I need a recorded run that shows that duration.
- **Fault: a failed dispatch is silent.** `curl -X POST` at `:380` has no `--fail`. A 401, 403 or 404 (app not installed, expired token, wrong repo) leaves the step green, and the loop then waits until the job is cancelled about 19 minutes later, with nothing naming the dispatch as the cause. The request is `curl --fail-with-body` (or `gh api -X POST`) and a run with a bad token, showing its duration and output.
- **Fault: the wait attributes the wrong downstream run.** There are two causes:
  1. The timestamp is taken in a separate step *after* the dispatch (`:398`), and the filter is a strict `>` at one-second resolution. A downstream run created before that step starts is excluded.
  2. Any `repository_dispatch` run of that workflow created afterwards matches, including runs dispatched by other PRs running this same workflow. Because the list is newest first, `head -n1` (`:428`) prefers the later run.

  This PR can go green or red on another PR's smoke test. The request is to take the timestamp before the curl, and to correlate on a unique value in the payload (for example `github.run_id`) that the downstream workflow puts in its `run-name`, matched on `display_title`. The downstream half is a change in the other repo, which I could not read.
- **Fault: one transient API error ends the wait.** `set -e` at `:418` means a single failed `gh api` call ends the wait as a failure while the downstream run keeps going. The request is to tolerate a failed poll and retry on the next iteration.
- **An existing setting now reaches a new consumer.** The `workflow_dispatch` input `version` (`:10`) now flows into `zeebeVersion` (`:390`). Meanwhile `c8Version: "8.9"` and `WORKFLOW_FILE …_8_9.yml` (`:389`, `:422`) are hardcoded. A dispatch with an 8.8 tag, or with `helmRepositoryDirName: camunda-platform-8.8`, deploys 8.8 through Helm but runs the 8.9 SaaS generation against an 8.8 image. The request is to derive these from an input, or to state in the workflow description that the SaaS job is 8.9 only.
- **Negative control:** the failure branch (`:439–440`) has no recorded run; see Item 6.

## Item 3a: level, placement, and the environment

- **The `Observe build status` step is not last (`:402`); it runs before the wait step (`:413`).** CLAUDE.md requires it to be the job's last step. As placed, it records `job.status` before the downstream result exists, so CI health metrics show success for every downstream failure or timeout. The `cihealth` policy only checks that the step exists, so the gate does not catch this. The request is to move it to the end.
- `needs: format-identifier` (`:355`) is unused: no output of it is read. Taste: dropping it removes a needless dependency.

## Item 4: names by content, not by position

None. I checked job, step and `job_name` values and the comments. The "first run" wording is filed under Item 1 because it is false, not because it is positional.

## Item 5: the failure report

*Analogue: what the job prints when it fails.* The downstream-failure message (`:439`) prints the conclusion and, on the line before, a bare run ID. Taste: also print the run's `html_url` so a reader reaches the failing run in one click. The silent dispatch failure and the cancelled-without-message timeout are filed under Item 3.

## Item 6: what the writer says it verified

Nothing is stated. No commit records a green or red run of `trigger-saas-e2e`, a run of the dispatch-failure or downstream-failure path, or evidence that the downstream workflow pulls the image from `registry.camunda.cloud/team-camunda/camunda`. The payload sends only a tag (`:390`), with no registry or repository. That last point is the central claim of `4662bcd1`, that the SaaS smoke tests run against this PR's image, and nothing in the change shows it.

## Item 7: siblings of the change

- `.github/workflows/trigger-c8run-e2e-tests.yml:43` has the same `curl -X POST` with no `--fail`, so a failed dispatch leaves that job green too. It is a base-file sibling of the curl `--fail` finding in Item 3. The request is to fix it in this change or name it as an open defect.
- **`job_name` convention.** Every other job in this file uses the prefix `docker-build-helm-integration-` for `job_name`; the new job uses `trigger-saas-e2e` (`:408`). Taste: matching the prefix keeps the CI-health metrics for this workflow grouped together.
- The workflow `name` change (`:5`) has no other reference in the repository (`git grep` at base and at `HEAD`). The concurrency group key changes with it, which is harmless.

## Item 8: cases added at one site

None. The wait step was changed by four commits (`7e66e244`, `e3ff145e`, `863daee5`, `c15b27bf`). Two of them are lint fixes, and one replaced the run-matching criterion (`head_sha`, which could never match a run in another repo) with a timestamp. None added a case to an existing decision.

*§2a table of added instructions: not applicable; this is a configuration, not a skill or an instruction file.*

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The job's 20-minute timeout fires before the 40-minute loop; no timeout message, status is `cancelled` | Substantive | `docker-build-helm-integration.yml:356`, `:425` | 3 |
| Dispatch `curl` has no `--fail`; a failed dispatch waits about 19 minutes in silence | Substantive | `:380` | 3 |
| Run selection picks another PR's run, or misses its own (timestamp taken after the dispatch) | Substantive | `:398–400`, `:427–428` | 3 |
| `Observe build status` is not last and records status before the downstream result | Substantive | `:402` | 3a |
| No recorded run, and no evidence the downstream run uses this PR's image | Substantive | `:390` | 6 |
| "Wait up to 40 min" comment is false | Substantive | `:424` | 1 |
| "first run created after" comment is false; the code takes the newest | Substantive | `:426` | 1 |
| Unclaimed allowlist addition `slolatte` | Substantive | `:84` | 2 |
| `set -e` lets one transient `gh api` error end the wait | Substantive | `:418` | 3 |
| `c8Version` and workflow file hardcoded to 8.9 while `version` and `helmRepositoryDirName` inputs vary | Substantive | `:389`, `:422` | 3 |
| Same `curl` without `--fail` in the c8run trigger | Substantive | `trigger-c8run-e2e-tests.yml:43` | 7 |
| Unused `needs: format-identifier` | Taste | `:355` | 3a |
| Print `html_url` on downstream failure | Taste | `:439` | 5 |
| `job_name` lacks the file's `docker-build-helm-integration-` prefix | Taste | `:408` | 7 |

I could not run `actionlint` or `conftest` (neither is installed), and the drift script does not parse YAML. I also could not read the downstream workflow `playwright_saas_pr_trigger_monorepo_8_9.yml` in `c8-cross-component-e2e-tests`, so the run-correlation request and the image-registry question are unchecked on that side.
