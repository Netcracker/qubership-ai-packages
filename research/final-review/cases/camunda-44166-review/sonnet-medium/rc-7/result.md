I was finishing the review. The change is a single workflow file, so I'm writing up the report now.

# Final review: `e3250e60..HEAD` (7 commits, `.github/workflows/docker-build-helm-integration.yml`)

**Inputs.** There was no task statement, so item 2 uses the commit messages as the only source of claims. The claims are:
- `4662bcd1` add SaaS E2E smoke tests for AlwaysGreen
- `be150d28` update versions
- `7e66e244` poll for conclusion
- `863daee5` add a polling timestamp
- `4459b6fc` add a job timeout
- two "fix linting" commits

**No code.** This is a configuration change, so I used the §2a analogues throughout. I did not run the drift script because there are no members or doc comments to parse. I loaded `test-authoring` and `english-developer-style`. I only read the first 539 lines of `test-authoring`, which covers §0–§7. `actionlint` and `conftest` are not installed here, so I could not run either gate.

## Item 1: comments consistent with the code and with each other
Analogue: statements the file makes about itself and about other files.

**Finding A, Substantive (`:424`).** The comment says "Wait up to 40 min (80 x 30s)". The job has `timeout-minutes: 20` (`:356`).
- **What the reader gets wrong:** the runner kills the job at 20 minutes, minus checkout and token time, so the 40-minute loop can never finish. The "Timed out waiting…" branch is unreachable.
- **Request:** derive one limit from the other. Either set the job timeout above the loop (about 45 minutes), or size the loop from the job timeout (about 36 iterations).

**Finding B, Substantive (`:1`, `:5`).** The header description and the new `name` say the workflow "runs Helm integration and E2E tests".
- I checked this: `helm-deploy` passes `e2e-enabled: true` (`:337`), so the claim holds.
- The `name` carries `&` and `(SaaS + Helm)`, which stand in for words. This is taste, so I'm not filing it.
- Renaming the workflow also changes `github.workflow`, and so the concurrency group (`:46`), and any required check or dashboard that uses the old name. The old name appears nowhere else in this repo. Branch protection lives outside it, so I could not check that. The commit messages do not claim the rename (see item 2).

**Added-comment check.** The inline comments at `:424` and `:426` state a limit and a selection rule, not a callee's contract. I opened `gh api` and `curl` usage and found no restated contract.

**Terms.** None coined: "downstream workflow" is used the same way in the step name, the echo and the messages.

**Unexplained expression, Taste (`:427`).** `per_page=5` with `head -n1` selects the newest of the last five dispatch runs. Nothing says why five. See finding C, which makes this a correctness problem.

## Item 2: claimed cases covered
Claims from the commit messages, and what covers each:

| Claim | Covered by |
|---|---|
| Trigger SaaS smoke tests | no run output in the change |
| Versions updated (`be150d28`) | no check |
| Poll for the downstream conclusion | no run on any outcome |
| Polling timestamp | no run |
| Job timeout | no run |

Commands the change tells CI to run:
- `curl -X POST …/dispatches`. The same form is in `trigger-c8run-e2e-tests.yml:46` and `preview-env-smoke-test.yml` (I did not compare flags).
- `gh api …/runs?event=repository_dispatch…` with `--jq`. No other job runs this form; the answer is `none`.

For the `none`: the outcome depends on `gh` and the GitHub API returning the new run, which relies on a clock comparison and a filter that is not correlated with this PR. See finding C. No run on any outcome (success, downstream failure, timeout) is recorded anywhere.

**Finding C, Substantive (`:398–400`, `:427–428`).** The run lookup is not tied to this dispatch.
1. The timestamp is taken in a step after the `curl` returns. A downstream run created in the gap, or before the runner's clock, has `created_at` earlier than `TRIGGER_TIME` and is never matched.
2. Any later dispatch from another PR's job in the same window, `head -n1` over a newest-first list, can be matched instead of this PR's run. `source_sha` is in the payload but is never used to filter.

The result is a false pass or fail, or a wait that runs to timeout.
- **Request:** take the timestamp in the same step before the `curl`, minus a small margin. Match the run to this dispatch, for example by passing a unique id in `client_payload` and reading it from the run (display title or inputs), or at least filter on `head_sha` or the payload.

**Finding D, Substantive (`:380–396`).** `curl` has no `--fail`/`-f` and the exit code is not checked for HTTP status. A 401, 403, or 404 from the dispatch API (the GitHub App token covers `camunda,c8-cross-component-e2e-tests` only) returns exit 0. The job then waits to timeout instead of failing at the cause.
- **Request:** use `curl --fail-with-body -sS`, and print the response.

**Finding E, Substantive (`:402–411`).** `Observe build status` runs *before* `Wait for downstream workflow` and is not the last step. The repository's CI rule requires it last.
- Observability reports `job.status`, which is `success` at that point even when the wait then fails or times out.
- **Request:** move the step to the end of the job.

**Hunks no commit message claims:**
- `slolatte` added to the actor allow-list (`:84`). It is the author of all seven commits, so the sentence "add the author to the allow-list" is missing. Request a sentence in the description, or a separate change.
- The workflow rename (`:5`) and the header description (`:1`). They are claimed loosely by the first commit's subject, but the rename is a behavior change (item 1, finding B).

## Item 3: boundaries, partitions, and the negative control
- **Partitions the change claims:** downstream success, downstream failure (conclusion other than `success`), no run found, timeout. One path is run: none on the record. Two are reachable only by reading the code. Request: one run each of success and failure, and one with a dispatch that matches no workflow, saving duration and output for each (finding D makes the no-dispatch case time out silently).
- **Pre-existing state:** none. A new job, no earlier state to meet.
- **Limit conflict:** see finding A (job 20 min against loop 40 min). The inner limit does not fire first. The loop is also checked per iteration and each `gh api` call has no timeout; only the job timeout bounds it.
- **Unconsidered setting reach:** `workflow_dispatch` inputs (`scenario`, `shortname`, …) are not forwarded to the SaaS dispatch, and `version` flows into `zeebeVersion`. See finding F.
- **Replaced mechanism:** none replaced, so no fault comparison is owed.

**Finding F, Taste (`:380–396`, `:218–220`).** `${{ needs.build-and-push.outputs.image-tag }}` is expanded into a single-quoted shell string next to the App token.
- The tag derives from the `inputs.version` the workflow already expands unquoted at `:222`.
- A `'` in that input breaks the JSON quoting.
- Passing the value through `env:` and building the body with `jq -n` is the preferred form.
- A dispatcher already needs write access, so I label this taste.

**Added instructions.** Not applicable: no skill or instruction file changed.

## Item 3a: level, placement, and the environment
- **Level:** a workflow can only be exercised in CI. The only available check is `actionlint`, which is not installed here, so I did not run it. The change records no run of either gate.
- **Placement:** the job sits beside its siblings, uses the same observe-step shape, and `permissions: { }` plus `timeout-minutes` as the rules require. `actions/checkout@v4` is used as elsewhere in the file.
- **Environment:** `generate-github-app-token-from-vault-secrets@main` is unpinned, but the same reference is used in several other workflows. This follows existing practice, so it is not a finding. The `c8Version`, workflow file name, and `8-SNAPSHOT` versions are hard-coded for 8.9 (`:389–394`, `:422`) and will go stale with the branch. That is taste.

## Item 4: names by content, not by position
None. Step names and job names describe their content. The "Wait up to 40 min (80 x 30s)" comment states counts, not ordinals.

## Item 5: the failure report
Analogue: what a failure prints.
- The wait loop prints the run id, the status, and the conclusion each time, and a timeout message. That is adequate.
- **Finding G, Taste (`:439`, `:446`).** "Downstream workflow failed: $CONCLUSION" and "Timed out…" do not print the run URL. A reader of a red build has to search the downstream repo. Printing `https://github.com/$TARGET_REPO/actions/runs/$RUN_ID` is the request.
- The no-run-found case prints nothing per iteration.
- The pipefail note: with `shell: bash` the step runs under `-eo pipefail`, so one transient `gh api` error at `:431` or `:432` fails the whole job with no message. This is taste; a retry is the preference.

## Item 6: what the writer says it verified
None stated. The commits carry no run of the workflow, no red run on any partition, and no `actionlint` or `conftest` result, despite two "fix linting" commits. Say so in the description, and attach the run links.

## Item 7: siblings of the change
- **Dispatch sites:** `git grep` finds `trigger-c8run-e2e-tests.yml` and `preview-env-smoke-test.yml` (and a further dispatch in `chatops-command-dispatch.yml`) doing the same trigger. I did not read them in depth, so I cannot say whether they carry the same lack of `--fail` or a unique-id wait (finding C and D). Count: 3 sites, 0 read beyond the matching lines. Criterion: the sites that call `/dispatches` on the same target repo.
- **Allow-list set:** the new actor was added to one list. I searched for the neighbors `ce-dmelnych` and `mustafadagher`: only this file names both, so no second list needs the name.
- **Set sizes:** no prose counts the jobs or workflows in this file.
- **Symptom paths:** only one downstream workflow file is waited on (`playwright_saas_pr_trigger_monorepo_8_9.yml`); an `8_9` rename elsewhere would not follow.

## Index of findings

| Finding | Label | File and line | Item |
|---|---|---|---|
| A. Comment says 40 min, job times out at 20 min | Substantive | `docker-build-helm-integration.yml:356`, `:424` | 1, 3 |
| B. Rename changes the concurrency group and any check named after it, unclaimed | Substantive | `:5` | 1, 2 |
| C. Run lookup not tied to this dispatch (timestamp after `curl`, newest run wins) | Substantive | `:398–400`, `:427–428` | 2 |
| D. `curl` without `--fail`, so a failed dispatch is silent until timeout | Substantive | `:380` | 2, 3 |
| E. `Observe build status` precedes the wait and is not the last step | Substantive | `:402–411` | 2 |
| Unclaimed hunk: `slolatte` added to the allow-list | Substantive | `:84` | 2 |
| No run of success, failure, no-run-found, and timeout paths | Substantive | `:413–447` | 3, 6 |
| F. Tag interpolated into single-quoted shell JSON | Taste | `:384–396` | 3 |
| G. No run URL printed; one transient `gh api` failure kills the step | Taste | `:431–446` | 5 |
| Hard-coded 8.9 versions and workflow file | Taste | `:389–394`, `:422` | 3a |

Not done: `actionlint` and `conftest` were not available, the drift script does not apply to this change, and the sibling dispatch workflows were located but not read in full.
