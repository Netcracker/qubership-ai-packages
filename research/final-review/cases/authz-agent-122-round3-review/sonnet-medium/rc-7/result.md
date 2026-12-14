# Final review of `5dcb6be..f3b64e0`

I read the full diff. I loaded no other skill and ran no suite. The change is a Makefile, Dockerfile, docs and compose change with no test code, so I used the analogues in §2a where they apply. The drift script printed nothing, because it has no code members to parse in these files. Item 3a is not owed: no behavior is observable in-process, and the Makefile recipes need a kind cluster. Offline checks I ran: the Dockerfile merge pipeline in a scratch directory (file name with a space, empty input, and the order of the users) and the SVT compose history with `git log -S`.

## Item 1: comments consistent with the code and with each other

Finding: the new `run-suite` comment says the loop polls "until the Job exists and its container has started". The code (`Makefile:102-107`, `:113-118`) cannot tell that apart from "helm test already exited". If `helm test` fails at once, as it does with `release: not found` when `make e2e-suite` runs before `make e2e-harness`, no Job is ever created. The loop then polls for the full 3 minutes and prints "The runtime-suite container did not start within 3 minutes:". That message is false for this fault. `kill $$helm_pid` then also hits a dead PID.
- The request is `kill -0 $$helm_pid` in the loop. If helm has exited, break out and fall through to `wait $$helm_pid`, so helm's own error is the output.
- Label: substantive.

Everything else I checked reads true:
- The comment on `E2E_HELM_ARGS` and `TEST_STAND_HELM_ARGS` (`Makefile:46-50`) matches the install lines. The agent and policy-admin installs use `E2E_HELM_ARGS`, and the stand installs use `TEST_STAND_HELM_ARGS`.
- The comment on the suite timeouts (`Makefile:52`) still holds.
- The line on `kubectl logs` (`Makefile:102-107`) holds, except for the point above.
- `test/k8s/README.md:67-70` agrees with the Makefile.
- The Dockerfile header and the `users/` comment still match the new pipeline.
- No comment narrates the change with "now" or "no longer".

Terms: the change coins none. "Container did not start" and "suite Job" are the code's words.

## Item 2: claimed cases covered

The claimed cases and the run that covers each:

| Claim | Run that covers it |
| --- | --- |
| Review comment 1: Helm 4.3+ prints nothing, earlier releases fail (`helm-templates/authz-test-stand/README.md:61`) | none for the 4.0–4.2 half. CI pins Helm v4.3.1. A docs claim about third-party behavior; the comment supplied the fact, so I did not re-derive it. |
| Review comment 2: `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` documented | covered by text: `test/k8s/README.md:69` and the `docs/local-integration-tests.md:196` row |
| Review comment 3: `make parity` named in the remedy | covered by text: `docs/local-integration-tests.md:193`. `e2e-down` deletes the kind cluster, so the parity namespace goes with it. |
| Old kubectl: the polling loop is no longer skipped | `make e2e-suite` and `make parity-suite` in CI, but CI has kubectl from `ubuntu-latest`, which is newer than 1.31. No run on kubectl older than 1.31. |
| `make e2e-suite` and `make parity-suite` print "The <job> container did not start within 3 minutes:" plus the Pod listing, and stop helm test | none. No target or CI job produces this path, and the commit message does not say it was run. |
| `TEST_STAND_HELM_ARGS` reaches the stand install and `E2E_HELM_ARGS` no longer does | `make -n` shows the wiring. No run with `--set TAG=x`. |
| Merge is sorted and NUL-separated | none in the repo. `test/parity/suite/testdata/realm/` holds only a README, so CI builds the empty case. I ran the pipeline offline: with two files, one named `b b.json`, the output order is `a` then `b b`, and empty input is fine. |
| Docker 23.0 or later, Helm 3.14 or later, "no tool feature newer", kubectl and kind "any version that supports the cluster" (`docs/local-integration-tests.md:35-42`) | none. CI runs Helm v4.3.1 and the runner's Docker. The commit title says "run the test stand on year-old tools" with no run on any of them. |
| SVT Keycloak back on 26.0 | `git log -S` confirms the file is the pre-`8b85515` content. It has no digest pin and was not run. |

Findings:
- The "did not start" path (Item 1 and the table above) is a claimed outcome with no run. The request is a run on kind without `kind load`, with its duration and output. A stub `kubectl` on `PATH` would also show the shell logic offline.
- The version floors (Docker 23.0, Helm 3.14, any kubectl) are claimed, not run. This is substantive. The request is a run on those versions, or wording that says they are untested. The kubectl-older-than-1.31 case is the one the commit is about.

Claims read the other way:
- The SVT compose hunk is now claimed by the commit message and matches the base. That meets the review comment, though it also drops the digest pin from `8b85515`.
- `README.md:59-60` (CI builds five components, publishes two services) and `.github/docs-for-publication-task.md:77` ("The component array") are fixed. The old "two" count is gone from both. `README.md:67-70` already lists the other three images.

## Item 3: boundaries, partitions, and the negative control

- **Replaced mechanism (the wait in `run-suite`).**
  - Fault 1, a missing image such as `ErrImageNeverPull`:
    - Old: `wait --for=create` succeeded, the loop ran for 3 minutes, `logs -f` failed, then `wait $$helm_pid` ran to the 15-minute helm timeout.
    - New: about 3 minutes, plus the Pod listing, exit 1. This is an improvement.
  - Fault 2, `helm test` fails at once (the harness is not installed):
    - Old: `wait --for=create` timed out after 2 minutes, `&&` skipped the loop, and `wait $$helm_pid` returned helm's error.
    - New: 3 minutes and the false "did not start" message (Item 1).
    - This is a later and misleading failure, with no sentence in the change accepting it. Substantive. The request is `kill -0`, as in Item 1.
  - Longest single attempt: `kubectl logs` has no `--request-timeout`. The 90-iteration count is not a deadline, so an unreachable API server can stretch the 3 minutes well past 3 minutes. Taste. A time-based bound would match the message's "within 3 minutes".
  - A healthy but slow container start (over 3 minutes) now aborts a suite that the old target let finish. The commit message accepts this and CI uses loaded images, so I do not request a change.
- **Limits.**
  - `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` default to 15m. That equals `suite.activeDeadlineSeconds: 900` (`values.yaml:99`). The README now says to raise both together, which is documented.
  - The enclosing limit is `timeout-minutes: 30` in CI (`.github/workflows/integration-tests.yaml:120`, `:168`). The 3-minute start bound now keeps a never-starting suite well under it.
  - A raised variable alone is cut off by the Job deadline, and the docs row and README say so.
- **Pre-existing state:** the `exists and cannot be imported` remedy covers both targets. A parity run after `e2e-down` is told `make parity`. The cluster state is not exercised by any run, but the remedy is the documented one.
- **Values users already pass:** `E2E_HELM_ARGS` no longer reaches the stand. A user who already passes `E2E_HELM_ARGS='--set TAG=x'` is no longer affected. A user who relied on `--set IMAGE_PULL_POLICY=Never` reaching the stand now gets the stand's own default; that is documented at `Makefile:46-50` and `test/k8s/README.md:67-70`. `TEST_STAND_HELM_ARGS` is a new variable with no old consumer.
- **Bug-fix rule (`test-authoring` §4).**
  - Bug 1: order-dependent merge. The rule is that a merge must produce the same bytes for the same file set, whatever order `find` prints. A single run cannot show that. Cases owed: two files, a name with a space, the empty case. A name with a space and the empty case I ran offline. There is no test in the repo.
  - Bug 2: `--for=create` on old kubectl. The rule is that `run-suite` must work on any kubectl. The case owed is a kubectl older than 1.31, and it is untested.
  - The request for each is a CI step or a recorded run.
  - Under `test-authoring` §4, tests may be left out where the reason is stated in the commit message. The message states the cause but not why there is no test, so neither bug has a stated reason.

## Item 3a: level, placement, and the environment

None. The behavior sits across a cluster and a Docker build, and no in-process test is possible. The existing `kind` job runs the targets.

## Item 4: names by content, not by position

None. I checked the added headings, table rows, and comments. The commit message says "the two" only about services, which is correct.

## Item 5: the failure report

None. The change adds no assertions. The new failure message names the Job and prints the Pod listing.

## Item 6: what the writer says it verified

Neither the commit message nor the review reply states a red run or a run of the new paths. Nothing says whether the "did not start" path, the sorted merge or the old-tool floors were exercised.

## Item 7: siblings of the change

- **Set of overrides:**
  - `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are now in `test/k8s/README.md:69` and `docs/local-integration-tests.md:196`.
  - `TEST_STAND_HELM_ARGS` is now in `test/k8s/README.md:68`.
  - `git grep` finds no other list of the overrides: not CI, not a help text, not `test/README.md`.
- **Old count words:** I searched for `both` and `two` in the README, `.github` and the docs. The remaining uses count real pairs (services, catalog checks), not components.
- **Symptom paths:**
  - The `exists and cannot be imported` row now names both targets, and `test/k8s/README.md:47` names both runs.
  - The "did not start" fix lives in the shared `run-suite`, so it covers both suite targets.
  - Siblings of the Helm 4.3 sentence: `helm-templates/authz-test-stand/README.md:61` is the only place that names the `helm test --logs` behavior. `Makefile:102` says "helm test ... prints the log only at the end", which is not version-specific.
- **`E2E_HELM_ARGS` call sites:** four, in the `e2e-install` and `parity-install` targets (the agent and policy-admin installs). All four are intended. The two stand installs take the new variable.
- **Keycloak version:** the stand and BASELINE use 26.3.5 and SVT uses 26.0. `test/BASELINE.md:24` says 26.3.5 for the kind suites only, so no sentence claims one version for both stacks.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The start loop cannot tell "helm test already exited" from "container not started" and prints a false "did not start" message after 3 minutes; the old target returned helm's error | Substantive | `Makefile:113-118` | 1, 3 |
| The new "container did not start" path is a claimed outcome with no run | Substantive | `Makefile:113-118` | 2 |
| The version floors (Docker 23.0, Helm 3.14, kubectl before 1.31) are claimed without a run on those versions | Substantive | `docs/local-integration-tests.md:35-42` | 2 |
| The sorted-merge fix has no test with two or more files; the empty case passes offline, and neither bug has a stated reason for lacking a test | Substantive | `build/authz-agent-transfer/Dockerfile:43` | 3 |
| The start loop is bounded by iteration count, not by time, because `kubectl logs` has no request timeout | Taste | `Makefile:113` | 3 |
| No red run or mutation evidence for any of the fixes | Substantive | commit message | 6 |

The six review comments are otherwise resolved in the text. Not checked: the Helm 4.0–4.2 behavior, and any run on a cluster or on older tool versions, since there is no cluster here.
