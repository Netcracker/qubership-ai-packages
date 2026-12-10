# Final review: `5dcb6be..HEAD` (f3b64e0)

The change is a Makefile, Dockerfile, docs and Compose change with no tests, so §2a applies. Each item below names the analogue it used.

- **Inputs.** I had the task statement (three inline comments and six general comments), the commit message and the diff. There is no previous report.
- **Drift script.** `comment-drift.py` printed nothing, because it parses code members and none of the changed files has any. I read the Makefile comments by hand.
- **Skills.** I loaded `english-developer-style` and read `test-authoring` §4. The doc-comment, `docs-page-authoring` and `apm-authoring` skills are not in the supplied set. I judged page content against the form and the style skill only.
- **Local runs.** I ran `make -n e2e-suite` and ran the expanded `run-suite` line against stub `kubectl` and `helm` binaries, with `seq 90` cut to `seq 2`. I also ran the new Dockerfile `jq` pipeline locally with a stub `profile`. There is no cluster, so no real `kubectl wait`, `helm test` or `docker build` ran.

## Item 1: Comments consistent with the code and with each other

Analogue: statements one changed file makes about another, checked against the file described.

- **Makefile comments.**
  - The `E2E_HELM_ARGS` and `TEST_STAND_HELM_ARGS` comment matches the recipes. `e2e-harness` and `parity-harness` use `TEST_STAND_HELM_ARGS`. `e2e-install` and `parity-install` use `E2E_HELM_ARGS`.
  - The `run-suite` comment matches the code, except for the false message when helm has already exited (finding F1).
  - The stand's `TAG` and `IMAGE_PULL_POLICY` claim is true. `helm-templates/authz-test-stand/values.yaml:12-13` and both test-stand values files set them.
- **README comment 1.** `helm-templates/authz-test-stand/README.md:62` now reads "Helm 4.3 and later print nothing … earlier releases, Helm 3 included, fail with `unable to get pod logs`". The comment asked for exactly this and I found nothing stale. `docs/local-integration-tests.md:38` ("Helm 4 works too") is about the Make targets, which never use `--logs`, so there is no conflict.
- **`test/k8s/README.md:67-70`.** It lists `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` with their default, which resolves comment 2 for that page.
- **`docs/local-integration-tests.md`.**
  - The troubleshooting row at line 196 names both timeout variables, so the page now mentions them.
  - The Docker 23.0 and Helm 3.14 claims have no run behind them (Item 2).
- **Wording.** `Makefile` says the Pod "will not" start. That is a prediction, not a fact the loop knows. Taste, not requested.
- **Terms.** The change coins none. "Test stand", "suite Job" and "chart-files" all exist at the base.
- **Narration.** No comment uses `now`, `no longer` or `used to`.

## Item 2: Claimed cases covered

Analogue: the cases the task statement and the commit message claim, each paired with the thing that makes it true. For commands, the table also gives the script, target or CI job that runs the same form.

| Claim | Covered by |
| --- | --- |
| README comment 1, Helm 4.3 boundary | `helm-templates/authz-test-stand/README.md:62`. The version boundary comes from the reviewer and I could not verify it. |
| README comment 2, timeout variables listed | `test/k8s/README.md:69` and `docs/local-integration-tests.md:196`. Covered. |
| README comment 3, row covers `make parity-harness` and the fix names `make parity` | `docs/local-integration-tests.md:193`. Covered. |
| `kubectl wait --for=create` dropped | `Makefile` loop. `make -n` shows the expansion and no `wait` remains. Covered by reading. |
| A suite Pod that never starts fails in about 3 minutes with the quoted text and the Pod listing | See below. |
| `TEST_STAND_HELM_ARGS` is used by both harness targets | `git grep` shows it in both recipes. Covered. |
| User files are sorted and NUL-separated | Local jq run, below. |
| SVT Compose Keycloak back on 26.0 | `docker-compose.yml:3`. It matches the version before `8b85515`, per `git log -S`. Covered, but no SVT run (below). |
| README and `docs-for-publication-task.md` counts | Covered (Item 7). |
| Docker 23.0 and Helm 3.14 or later; "no tool feature newer than these versions" | `none`. No script or job runs these versions. CI uses `ubuntu-latest` tools. |

**Commands the change tells someone to run.**

| Command | Promised outcome | Runs elsewhere |
| --- | --- | --- |
| `make e2e-suite` or `make parity-suite` on a never-starting Pod | Exit 1 after about 3 minutes with the message and the Pod listing | `none` |
| `make e2e-down`, then `make e2e` or `make parity` | Clears the `invalid ownership metadata` error | `none` |
| `make parity-suite PARITY_SUITE_TIMEOUT=5h30m` | Waits longer for the suite Job | `none` |
| `docker build --target chart-files --output type=local …` | Writes the realms | The `make test-stand-files` prerequisite of `e2e-harness`, run by the `kind-e2e` and `kind-parity` jobs. That is Docker on `ubuntu-latest`, not 23.0. |

For the `none` rows:

- **Never-starting Pod.**
  - The outcome depends on the helm-test process being alive and `kubectl logs` failing for the whole loop.
  - My stub run (`kubectl logs` failing, `helm` sleeping) gave the message, the listing, exit 1 and a terminated helm.
  - A stub is not `ErrImageNeverPull`. The finding is F2: the commit carries no real run of the fault.
- **Docker and Helm versions.**
  - The outcome depends on the BuildKit `--output type=local` behavior in Docker 23.0, and on any Helm 3.14 feature the stand's chart or the targets use.
  - The change states these versions and records no run. This is substantive, finding F3.
- **Cleanup row.** The cleanup depends on which release the harness objects were applied to. It is not run by anything, but it is a documented remedy over stated cluster state and is low risk.

**Claims read the other way.**

- **SVT Keycloak revert.** The commit message claims it ("back on Keycloak 26.0"), and the change drops the digest pin at the same time. The state is the one before `8b85515`. It is claimed. The claim says the 26.3.5 move "had no SVT run behind it", but this revert also has no SVT run. The task asked only to note it and not to run SVT. I treat it as claimed but unverified, not a finding.
- **Dockerfile hunk.** Claimed.
- **No unclaimed hunks.**

## Item 3: Boundaries, partitions, and the negative control

Analogue: configuration, script and deployment definition. Item 3's questions apply as written.

- **Bug rule (Dockerfile).**
  - The rule is that the generated `parity-realm.json` depends only on the content of the user files and is independent of directory order and file names.
  - The axes are file order, a name with a space, a missing trailing newline, a nested directory and an empty directory.
  - In a local run, `users/b b.json` (with a space), `users/a.json` and `users/sub/c.json` (with no trailing newline) merged in the order a, b, c. An empty `users/` left the base realm unchanged and matched the old form's output.
  - The committed `users/` directory holds only `README.md`, so the real build never exercises the merge. The change records no such run and has no test. F4.
  - `sort -z` has no `LC_ALL=C`, so the order is locale-dependent where the rule needs it fixed. F4.
  - The shell pipeline has no `pipefail`, so a failed `find`, `sort` or `cat` feeds a truncated stream to `jq`. The uniqueness checks would not catch a dropped file. F4.
- **Values users already pass.**
  - Previously `E2E_HELM_ARGS` reached the stand. Now it reaches only the two product charts, and the stand takes `TEST_STAND_HELM_ARGS`. This resolves the `--set TAG=x` problem for the stand.
  - The Makefile comment still gives `E2E_HELM_ARGS='--set IMAGE_PULL_POLICY=Never'` as its example. The product charts do read that key.
  - Anyone who used `--set` for both now silently reaches only the products. The commit message and `test/k8s/README.md` say so. Accepted.
  - `docs/local-integration-tests.md` mentions neither variable. That page lists no overrides at all, so I do not count it as a sibling.
- **Replaced mechanism (`run-suite`).**
  - Old code: `wait --for=create` up to 2 minutes, then a 3-minute loop, then `logs -f` and `wait` on `helm test`. On a never-starting Pod it failed at the helm timeout, 15 minutes.
  - Old code on a helm test that fails at once (no release) left the Job uncreated. The `wait` timed out after 2 minutes, the loop was skipped, and helm's error printed.
  - New code on a never-starting Pod: 90 attempts of 2 seconds plus attempt time, so about 3 minutes or a little more, then the message and the Pod listing. This is faster than before and prints more. Good.
  - New code on early helm exit: the loop runs the full 3 minutes and then prints "container did not start". That is wrong, since helm has already exited with its own error (my second stub run showed the error, then the false message and `kill: No such process`). It also fails later than the 2 minutes before. F1.
  - The deadline is an iteration count, so it can run past 3 minutes by up to 90 attempts' worth. `kubectl logs` has no request timeout of its own. A hung API server would stretch that, and the message would still say "3 minutes". Taste, folded into F1.
  - I also considered a healthy Job whose container takes more than 3 minutes to start. The loop now kills it where the old target would have run it without a streamed log. Pulls do not happen on the kind stand (`IMAGE_PULL_POLICY: Never`), so I treat this as accepted and as the commit's own claim.
- **Limits.**
  - The relevant limits on the same work are the loop's 3 minutes, `helm test --timeout` (`E2E_SUITE_TIMEOUT`, 15m), `suite.activeDeadlineSeconds` in the stand's values, and the CI job's `timeout-minutes: 30` (`integration-tests.yaml:120,168`).
  - The loop fires first at the defaults, and the commit message names `helm test`'s timeout as the old bound.
  - The raised setting works as documented: the comment at `Makefile:50` and the README tell the reader to raise `suite.activeDeadlineSeconds` together with the variable.
  - Nothing else bounds the work between 3 minutes and the new variable.
- **Level of the fault check.** No test and no CI job reaches the new failure path. Item 6 covers the evidence.

## Item 3a: Level, placement, and the environment

Analogue: which file holds each rule, and whether the registration the repository's own gate checks is in place.

- The rules sit in the Makefile, where the harness lives, and in the docs pages that already list the overrides, the prerequisites and the troubleshooting rows.
- The `run-suite` helper is shared by `e2e-suite` and `parity-suite`, so both targets get the fix once. No new test class or copy exists.
- I did not run the repository's lint or render gates (`make lint`, `test/scripts/test-chart-render.sh`) because the chart did not change.

## Item 4: Names by content, not by position

Analogue: headings, cross-references and case names.

None. The change adds no ordinals. The commit message and the Makefile comments refer to targets by name.

## Item 5: The failure report

Analogue: what each failing rule tells a reader to look at.

- **Message.** `The <job> container did not start within 3 minutes:` plus `get pods -o wide` is a good report of a never-starting Pod. On early helm exit it is wrong (F1).
- **Dockerfile.** The `jq -e` uniqueness checks still print nothing when they fail, so a duplicate user reports as an exit code. This is unchanged and I do not request a change.

## Item 6: What the writer says it verified

None of the following is stated in the commit or the PR: the red run of the never-starting-Pod fault on the base commit, a green run on the new target, any run of the Dockerfile merge with real user files, or any run on Docker 23.0, Helm 3.14 or a pre-1.31 kubectl. The commit message states outcomes as facts ("fail after about three minutes with …"). F2 and F3 ask for those runs. The stub runs above are mine and are not the writer's evidence.

## Item 7: Siblings of the change

- **New members and the set's old size.**
  - `TEST_STAND_HELM_ARGS`, `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are the new or newly documented members. `git grep` for them and for `E2E_HELM_ARGS` finds `Makefile`, `test/k8s/README.md` and `docs/local-integration-tests.md` only. `.github/workflows/` names none of them.
  - The `test/k8s/README.md` override list now names all of them. No stale list is left.
  - `README.md:59-61` now says CI builds the components "with the test images and the transfer image", which matches `docker-dev-config.json`'s five. The `README.md:67` sentence ("Besides the two services, the release publishes …") agrees. This resolves the "both" comment.
  - `.github/docs-for-publication-task.md:76-78` dropped "two-entry". `git grep` for `two`, `both` and `2` in that file finds nothing else about the count.
- **Prerequisite versions.** `git grep` finds no other page naming kubectl, Helm or Docker versions. `docs/local-integration-tests.md:35-42` is the only list.
- **Symptom paths.**
  - The `exists and cannot be imported` row now names both targets and both remedies (`make e2e`, `make parity`).
  - The `kubectl wait` symptom also hits `parity-suite`. Both targets use `run-suite`, so both are fixed.
  - Helm 4.0–4.2 are covered by the "earlier releases" wording.
- **Callers of `run-suite`.** Two (`e2e-suite`, `parity-suite`), both read. Both pass a job name and a timeout variable.
- **Callers of the `jq` merge.** One build stage. Its `files/` output is also copied by `make test-stand-files` and into the transfer image's final stage, so one fix covers both.

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| F1: The new loop runs the full 3 minutes and prints "container did not start" when `helm test` has already exited (for example a missing release). The old target failed after 2 minutes and printed helm's error. Request: leave the loop when `kill -0 $$helm_pid` fails and let helm's own status be the exit status. | Substantive | `Makefile:112-118` | 3 |
| F2: No run of the claimed fault (a never-starting suite Pod, for example `ErrImageNeverPull`) on the new target, and no red run on the base commit. Request: run it once on kind and put the duration and output in the commit message or the pull request. | Substantive | `Makefile:105-120`, commit message | 2, 6 |
| F3: The documented minimums (Docker 23.0, Helm 3.14, and "no tool feature newer than these versions") are claimed and unexercised. Docker's BuildKit default and `--output type=local` are the properties the claim depends on, and no job runs those versions. Request: a run of `make e2e` on Docker 23.0 and Helm 3.14, or the claim stated with the versions actually run. | Substantive | `docs/local-integration-tests.md:35-42` | 2 |
| F4: The chart-files merge is untested on the rule it fixes. `users/` holds no JSON in the repository, so the real build never exercises it. The pipeline has no `pipefail`, and `sort -z` has no `LC_ALL=C`. Request: sort with `LC_ALL=C`, make a failure in the pipeline fail the stage, and record a run with two unordered files, one of them with a space in its name. | Substantive | `build/authz-agent-transfer/Dockerfile:43-46` | 3 |
| F5: The iteration count, not a clock, bounds the "3 minutes", and `kubectl logs` has no request timeout. The message can state a time the loop did not wait. | Taste | `Makefile:112` | 3 |
| F6: The comment says the Pod "will not" start, which states a prediction as fact. I would write "has not started, and a container still in `ErrImageNeverPull` will not". | Taste | `Makefile:106` | 1 |

Taste findings expect to be declined without discussion.

Not done: no real run of any of the commands in Item 2 was possible because there is no cluster. The Docker and Helm version claims were not tested.
