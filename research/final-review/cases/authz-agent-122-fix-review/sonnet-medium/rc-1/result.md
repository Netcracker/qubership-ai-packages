# Final review: `17b17fc..HEAD` (one commit, 4 files)

The change has no code members, so I used the no-code analogues of §2a. The drift script printed nothing for it, because it parses members and this change touches only a Makefile and docs. I read `english-developer-style` and `test-authoring` as far as line 539 of the latter. I did not load a docs-page skill, because none was provided. I confirmed with `make -n` that `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` reach `--timeout` (default `15m`, and `40m` when overridden). I could not run Helm 3, so the Helm 3 message `unable to get pod logs for parity-suite` is unverified. I have Helm 4.3.0 locally, and the commit message cites 4.3.1.

## Item 1: comments consistent with the code and with each other

Analogue: every statement the changed files make about other files.

**Finding 1 (substantive), `Makefile:51-52`, `helm-templates/authz-test-stand/README.md:69-70`, and the commit message.**
- **What is false:** "A suite that runs longer raises this together with `suite.activeDeadlineSeconds` in its values" is incomplete. The same values files fix `-test.timeout 600s` in `suite.args`. That sits in `helm-templates/authz-test-stand/values.yaml:93-96` and `test/k8s/test-stand-values.yaml`, and the parity stand inherits it.
- **What a reader gets wrong:** the Go test binary kills the suite at 10 minutes, whatever the other two limits say. A reader who raises the variable and the deadline still gets a failure at 10 minutes.
- **The commit message:** "a suite given a longer deadline in its values still failed after 15 minutes" is wrong for the same reason. With `-test.timeout 600s` the suite stops at 10 minutes.
- **Request:** name `-test.timeout` as the third limit in the Makefile comment and in the chart README, or derive it from `suite.activeDeadlineSeconds`.

**Finding 2 (substantive), `docs/local-integration-tests.md:190`.**
- **The gap:** the symptom names `make e2e-harness` and `make parity-harness`, but the fix says only "then `make e2e`".
- **What a reader gets wrong:** a user who hit the failure on `make parity` is told to run a different target.
- **Request:** "then rerun the target that failed (`make e2e` or `make parity`)". The `test/k8s/README.md` text names both targets and has no such gap.

**Finding 3 (taste, not a request), `test/k8s/README.md:49`.** "Before the first run of the test-stand chart" is vague. "Before the first `make e2e` or `make parity` after upgrading" would be clearer.

I found no narrating words (`now`, `no longer`, `used to`) in the added text outside the commit message. The added terms (limit, deadline, timeout, Job, `suite.name`) all appear in the base code, so there are no coinages.

## Item 2: claimed cases covered

Analogue: for each claim, the section or artifact that makes it true.

| Claim | Covered by | Command that runs it |
| --- | --- | --- |
| `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` set the wait, 15m by default | `Makefile` `run-suite` `$(4)` and both callers. `make -n` shows `--timeout 15m` and `--timeout 40m`. | `make e2e-suite`, `make parity-suite`; CI runs both with the default |
| The suite log is read with `kubectl logs job/<suite.name>` after `helm test` | `README.md:61-66` | Equivalent: `run-suite` runs `kubectl logs -f job/$(3)` next to `helm test` without `--logs`. The documented sequential form runs nowhere. |
| `helm test --logs` prints nothing in Helm 4.3.1 and fails in Helm 3.22.1 | Only the commit message, which says it was run. I have no evidence that the repository holds it. | none (no CI job uses `--logs`) |
| A pre-change stand fails with `exists and cannot be imported ... invalid ownership metadata` and `make e2e-down` repairs it | Both docs | none (no job installs the chart over an older stand) |

- **Finding 4 (substantive), the `--logs` claim.** The `--logs` claim was run by the writer, and the README tells the reader to run `helm test` without `--logs`, which the Makefile does too, so I would only ask for the evidence to be stated. The CI jobs `integration-tests.yaml:145,191` start from a fresh cluster. The documented remedy for the old stand was not run on an old stand, and the commit states no such run. Request: say in the PR that `make e2e-down` followed by `make e2e` was run on a cluster set up by the base commit's `make e2e`.
- **Finding 5 (substantive, unclaimed hunk), `docs/local-integration-tests.md:191`.** The row "times out at `rollout status deploy/keycloak`" became "runs out of its 10-minute wait". The commit message claims neither the wording change nor the 10-minute figure. The figure matches `--wait --timeout 10m` in `e2e-harness`. Request: a sentence in the message that claims it, or move the hunk to its own change.

## Item 3: boundaries, partitions, and the negative control

Analogue: partitions of the configuration, inherited state, limits.

- **Inherited state.** The change picks the documented remedy (comment 1's second option). Every CI run is fresh, so the remedy is unrun on the state it targets (see finding 4). `make e2e-down` deletes the whole kind cluster, so it clears the parity namespace too. Both comment-1 symptoms, the `e2e-harness` and `parity-harness` objects, are covered by the one remedy.
- **Limits on the same work.**

| Limit | Where it is set | Default |
| --- | --- | --- |
| `helm test --timeout` | `E2E_SUITE_TIMEOUT` / `PARITY_SUITE_TIMEOUT` | 15m |
| Job `activeDeadlineSeconds` | the values key | 900 s (15m) |
| `go test -test.timeout` | `suite.args`, fixed in all three values files | 600 s |

  The defaults are consistent: the inner limit fires first at 10 minutes, then the Job deadline, then Helm.
- **Raising each setting just past the others.** Raising only the variable has no effect, because the Job deadline stops the Job at 15 minutes. Raising the variable and the deadline has no effect either, because `-test.timeout` stops the suite at 10 minutes (finding 1). Nothing derives one limit from another, and `make` does not reject a variable below the deadline. Request: derive the variable from the values, or at least list all three limits as in finding 1.
- **No-unit values.** `E2E_SUITE_TIMEOUT=900` fails fast in Helm's duration parsing. That is acceptable, and nothing documents it.
- **Failure speed and output.** This change does not replace the mechanism, so there is nothing to compare. The loop and the `kubectl logs` polling are unchanged.

## Item 3a: level, placement, and the environment

- **Level.** There are no tests for this change. Changes to a Makefile variable and docs have a surface that is only observable in a cluster. `make -n` observes the expansion, which I ran, and the repository has no test for Makefile expansion.
- **Placement.** The new text sits beside its siblings (`test/k8s/README.md` and the chart README).
- **Skips.** None apply.

## Item 4: names by content, not by position

None. The added text names the three limits and the targets by content. The headings contain no ordinals.

## Item 5: the failure report

None. The change has no assertions. `run-suite` prints the same output as before.

## Item 6: what the writer says it verified

The commit states the Helm versions' behavior (`4.3.1`, `3.22.1`), and no run is recorded for the `make e2e-down` remedy or for a raised `E2E_SUITE_TIMEOUT` with a suite longer than 15 minutes. The red-run equivalent is the failure on the old stand and the fix on the same stand, and it is not stated.

## Item 7: siblings of the change

- **Finding 6 (substantive), `test/k8s/README.md:66-71`.** This paragraph lists the overrides (`KIND_CLUSTER`, `E2E_NAMESPACE`, `PARITY_NAMESPACE`, `E2E_ARTIFACTS`, `E2E_HELM_ARGS`, `E2E_BASE_URL`, `PARITY_AC_BASE_URL`), and the two new variables are not in it. Request: add `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` to it, with the note that they take effect at `e2e-suite` and `parity-suite`, unlike the base URLs. `docs/local-integration-tests.md` and `test/parity/README.md` do not list the overrides, so no other list is stale.
- **The `15m` in the chart README example.** The README tells readers to keep `--timeout` at least as long as `suite.activeDeadlineSeconds`, but the example line still hardcodes `15m`, which is the same number as the 900 s default. The two read as one limit, which finding 1 contradicts. This is minor and goes with finding 1.
- **The symptom with two paths.** The ownership row names `make e2e-harness` and `make parity-harness`, and its action names `make e2e` (finding 2). `test/parity/README.md:41-61` (the parity targets) carries no note about the older-stand failure, so a user who reads only that page misses it. This is taste, and it is mentioned in the `test/k8s/README.md` text.
- **Where else the log command is wrong.** `git grep -- --logs` finds no other `helm test --logs`, so there is no other site.
- **Callers of `run-suite`.** There are two (`e2e-suite`, `parity-suite`), and both now pass `$(4)`.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The raised variable and deadline still hit the fixed `-test.timeout 600s`, so "raise together with `activeDeadlineSeconds`" and the commit's "still failed after 15 minutes" are incomplete | Substantive | `Makefile:51`, `helm-templates/authz-test-stand/README.md:69`, values `suite.args` | 1 |
| The ownership row's symptom names two targets and its fix names `make e2e` only | Substantive | `docs/local-integration-tests.md:190` | 1 |
| "Before the first run of the test-stand chart" is vague | Taste | `test/k8s/README.md:49` | 1 |
| The `make e2e-down` remedy and the `--logs` behaviors are not shown run on an old stand or with Helm 3 | Substantive | commit message, `docs/local-integration-tests.md:190` | 2 |
| The Keycloak troubleshooting row was reworded and the commit does not claim it | Substantive | `docs/local-integration-tests.md:191` | 2 |
| The three limits on one run are independent and nothing derives one from another | Substantive | `Makefile:51-53` | 3 |
| The new variables are missing from the override list | Substantive | `test/k8s/README.md:66-71` | 7 |

Not done: I ran no Helm 3, no cluster, and no old-stand upgrade (none is available here), so the Helm 3 message and the remedy on a stand from the base commit are unchecked.
