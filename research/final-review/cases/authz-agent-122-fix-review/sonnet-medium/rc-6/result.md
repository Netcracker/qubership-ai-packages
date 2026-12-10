# Final review of `17b17fc..HEAD` (commit `5dcb6be`)

The change touches only `Makefile` and three docs pages, so the form is filled through the no-code analogues of §2a. The drift script printed nothing, because it does not parse Makefiles or Markdown. I loaded `final-review`, `english-developer-style`, and `test-authoring` (§§0–4 and §7 read; the part from line 540 on was not). `docs-page-authoring` is not in the three skills I was given, so page conventions are not checked. No cluster is available, so every Helm and kubectl behavior below comes from the repository's files, `make -n`, and the commit message. Helm 3 behavior could not be checked at all, and the only Helm here is v4.3.0.

## Item 1: comments consistent with the code and with each other

Analogue: every statement a changed file makes about another file, about Helm, or about the other limits.

1. **`Makefile:100` contradicts the new README.** The unchanged comment above `run-suite` says `helm test` "prints the log only at the end, so the log is streamed while it runs". The command has no `--logs`. The commit message and `helm-templates/authz-test-stand/README.md:61` say `helm test` prints no suite log at all: Helm 4 skips the Job, and Helm 3 fails. A reader of the Makefile learns that a log exists at the end. Substantive. The request is a comment that says the streaming is the only log, because `helm test` prints none for a Job.
2. **The limits sentences leave out the Go test timeout.** `Makefile:49-50` reads "A suite that runs longer raises this together with suite.activeDeadlineSeconds in its values." `Makefile:104` says "no shorter than its suite.activeDeadlineSeconds". README `:69` says "keep that at least as long as". Both suite values files pass `-test.timeout 600s` in `suite.args` (`values.yaml:93-96`, `test/k8s/test-stand-values.yaml:50-54`, and the same default for parity). So the test binary ends a run at 10 minutes, below the 15-minute helm timeout and the 900-second Job deadline. Raising the two limits the comments name does not let a suite outlast 15 minutes. Substantive, and it is also item 3's limits finding. The request is that every sentence names the third limit.
3. **A sentence that needs two readings.** `Makefile:49-50`, "A suite that runs longer raises this", gives the action to the suite, which is the wrong actor (`english-developer-style` §4, *Give the action to the component that performs it*). Substantive. The request is "To run a suite longer than this, raise this variable, `suite.activeDeadlineSeconds`, and `-test.timeout` in `suite.args` together."
4. **"No shorter than" and "at least as long as" are not enough.** At the defaults the helm timeout is 15m and the Job deadline is 900 s, which are equal. Helm's clock starts before the Job exists, so at the defaults helm gives up before the Job's own deadline fires. The comments should say "longer by the time helm spends before the Job starts". The same finding covers `Makefile:104` and README `:69`.

Terms the change introduces: none coined. `suite.name`, `suite.activeDeadlineSeconds`, and `test hook` are the chart's and Helm's own words.

## Item 2: claimed cases covered

Claims come from the three review comments and the commit message.

| Claim | Covered by |
| --- | --- |
| `make e2e-suite` and `make parity-suite` take their timeout from `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`, both defaulting to 15m | `make -n e2e-suite E2E_SUITE_TIMEOUT=30m` prints `--timeout 30m`, and `make -n parity-suite PARITY_SUITE_TIMEOUT=40m` prints `--timeout 40m`. The default 15m is visible in the diff. There is no committed check. |
| "a suite given a longer deadline in its values" now outlasts 15 minutes | None. Finding 1 below. |
| `helm test --logs` prints nothing under Helm 4.3.1 and fails under Helm 3.22.1 with `unable to get pod logs for parity-suite` | None here. Helm 3 is not installed, and v4.3.0 is not the 4.3.1 in the commit message. I cannot check the claim and the commit does not record a run. |
| `kubectl logs job/<suite.name>` after `helm test` prints the log | `suite.yaml:12-13,21` sets `before-hook-creation` only, so the Job is kept and the log stays readable. `run-suite` runs the same `kubectl logs job/<name>` as `-f` in parallel. |
| An old cluster fails with `exists and cannot be imported ... invalid ownership metadata`, and `make e2e-down` fixes it | The old harness `kubectl apply` is visible in `git show 8b85515`. There is no run of the remedy on a stand from the older commit. |

Command lines the change adds, each with its outcome:

| Command line | Runs in |
| --- | --- |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` (README `:64-66`) | Differs from the Makefile form by `-n`, the kube context, and `logs -f` running while `helm test` runs. Not run sequentially anywhere. |
| `make e2e-down` then `make e2e` (docs table) | None. |
| `make e2e-down` (`test/k8s/README.md:49`) | None. |

For `make e2e-down`, the property the outcome depends on is that `kind delete cluster` removes every object of both namespaces, so the Helm ownership error cannot recur. That follows from the target body (`Makefile:131`). It is a clear case, so the missing run is a request, not a blocker.

Claims read the other way: the troubleshooting row `make e2e-harness runs out of its 10-minute wait` replaces `times out at rollout status deploy/keycloak`. The commit title says it fixes the run notes, and the row matches `--wait --timeout 10m` at `Makefile:90`. No finding.

**Finding 1 (substantive).** The title "let a suite outlast 15 minutes" is not demonstrated. No file in the change, and no run, sets the three limits above 15 minutes and shows a suite that does. The request is a `make -n` or a values render that sets `E2E_SUITE_TIMEOUT`, `suite.activeDeadlineSeconds`, and `-test.timeout` together and shows all three, or the title and message narrowed to "the helm wait is now a variable".

## Item 3: boundaries, partitions, and the negative control

**Inherited state (finding 2, substantive for the remedy only).** The change is a documented remedy for state an earlier version left. The state is the objects `kubectl apply` created, named in the review comment. The remedy has not been run on that state. The commit does not claim it was. The request is one run: `make e2e` on the older commit, then `make e2e-down` and `make e2e` on this one.

The remedy does fit the symptom: an old stand in either namespace holds un-owned objects, and deleting the whole cluster clears both. `test/parity/README.md:60` shows a lighter option for parity: `kubectl delete namespace authz-parity`. That is taste, because the whole-cluster form is the simpler instruction.

**Limits on the same work (finding 3, substantive).** The other limits on the suite, with where each is set:

| Limit | Value | Where set |
| --- | --- | --- |
| `go test -test.timeout` | 600 s | `values.yaml:93-96` and both stand values files, in `suite.args` |
| Job `activeDeadlineSeconds` | 900 s | `values.yaml:99`, rendered at `suite.yaml:25` |
| `helm test --timeout` | 15m | new `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` |
| `kubectl wait --for=create` | 2m | `Makefile:108`, inside the work |
| Log-polling loop | about 3 min | `Makefile:109`, inside the work |

Raise the helm variable and the deadline just past 900 s, and the 600 s Go timeout still fires first. At the defaults the order is right: 600 s, then 900 s, then helm's 15 minutes, although helm's start-up time makes its limit fire a few seconds before the Job's own deadline. Neither the variable, nor the comments, nor a check derives the three from one value. The request is either a `-test.timeout` computed from `suite.activeDeadlineSeconds` in the chart, or a sentence naming all three. No run reaches the case with limits raised.

**Mechanism replaced.** The change replaces a fixed `--timeout 15m` with a variable. At the default the behavior is identical to the old one, so there is no later or quieter failure.

**Pass-through values.** `E2E_HELM_ARGS` still reaches only installs, and the new variables reach `helm test` only. No existing setting now reaches a new consumer.

## Item 3a: level, placement, and the environment

None. The change is Makefile variables and docs, with no unit behavior to test at a smaller level. The CI jobs `make e2e-suite` and `make parity-suite` (`integration-tests.yaml:151,197`) run the changed `run-suite` at the defaults.

## Item 4: names by content, not by position

None. The change adds no ordinal or position-only reference. Its new sentences refer to `suite.name`, `E2E_SUITE_TIMEOUT`, and `make e2e-down` by content.

## Item 5: the failure report

None. The change adds no assertion. An analogue check shows `helm test` waits report only Helm's generic timeout error. The Makefile does not say which suite, which limit, or the last observed state when `wait $helm_pid` fails. That predates the commit and is not a request.

## Item 6: what the writer says it verified

The commit message carries no red run or mutation verdict. It states Helm versions, 4.3.1 and 3.22.1, for the `--logs` claim, but no output. It states no run of `make e2e-down` on an old stand, and no run with a raised timeout. The two limits above and the README `--logs` claim have no evidence in the change.

## Item 7: siblings of the change

Callers of `run-suite`: two (`e2e-suite`, `parity-suite`), both updated.

Sets that gain a member (the new variables):

- **Finding 4 (substantive).** `test/k8s/README.md:66-71` lists the Makefile variables a reader may override: `KIND_CLUSTER`, `E2E_NAMESPACE`, `PARITY_NAMESPACE`, `E2E_ARTIFACTS`, `E2E_HELM_ARGS`, `E2E_BASE_URL`, `PARITY_AC_BASE_URL`. It does not list `E2E_SUITE_TIMEOUT` or `PARITY_SUITE_TIMEOUT`. The paragraph also says `E2E_BASE_URL` and `PARITY_AC_BASE_URL` take effect at the harness step, so the reader needs to be told that the timeouts take effect at the suite step. The commit's whole point, comment 3, is that a later change raises both limits. The request is to add both variables there, with the note that they act at `e2e-suite` and `parity-suite`.
- `docs/local-integration-tests.md` and `test/parity/README.md` list no override variables, so they need nothing.

Symptom and remedy paths:

- **Finding 5 (substantive).** The troubleshooting row at `docs/local-integration-tests.md:190` names two targets, `make e2e-harness` and `make parity-harness`. Its action ends "Run `make e2e-down` once, then `make e2e`". A user who hit the error on `make parity-harness` is told to run the e2e flow, which does not recreate the parity stand. The request is "then `make e2e` or `make parity`, whichever failed". `test/k8s/README.md:47` names both `make e2e` and `make parity`, but its action sentence "before the first run of the test-stand chart" is fine.
- `test/parity/README.md`, the page a parity user reads, has no note on the older-cluster failure. Taste: its Teardown section already shows both removal forms, and a one-line pointer would help.

No sentence counts the old set size.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `Makefile:100` says `helm test` prints the log at the end, against the README and commit message | Substantive | `Makefile:100` | 1 |
| Limit sentences name two limits and omit `-test.timeout 600s` in `suite.args` | Substantive | `Makefile:49-50,104`, `helm-templates/authz-test-stand/README.md:69` | 1, 3 |
| "A suite ... raises this" gives the action to the wrong actor | Substantive | `Makefile:49-50` | 1 |
| "No shorter than" and "at least as long as" ignore helm's earlier start; at the defaults helm and the Job deadline are equal | Substantive | `Makefile:104`, README `:69` | 1, 3 |
| Finding 1: "outlast 15 minutes" is never shown with all three limits raised | Substantive | commit message | 2 |
| Finding 2: the `make e2e-down` remedy is not run on an old stand | Substantive | `docs/local-integration-tests.md:190`, `test/k8s/README.md:47-49` | 3 |
| Finding 3: raising the helm timeout and the deadline leaves the 600 s Go test timeout firing first | Substantive | `Makefile:51-52`, `values.yaml:93-99` | 3 |
| No evidence for the Helm 3 and Helm 4 `--logs` claims or the red run | Substantive | commit message, README `:61-62` | 2, 6 |
| Finding 4: override list in `test/k8s/README.md` omits both new variables | Substantive | `test/k8s/README.md:66-71` | 7 |
| Finding 5: row names two targets, action names `make e2e` only | Substantive | `docs/local-integration-tests.md:190` | 7 |
| Namespace-only removal and a parity README pointer | Taste | `test/parity/README.md:60` | 3, 7 |

The checks I could not do: Helm 3 behavior, Helm 4.3.1 against the 4.3.0 installed, and any run on a real or inherited cluster.
