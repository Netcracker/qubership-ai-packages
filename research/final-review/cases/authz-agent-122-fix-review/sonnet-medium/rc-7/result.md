**Final review of `17b17fc..HEAD` (commit `5dcb6be`)**

I read the whole diff, the commit message, the three review comments, `suite.yaml`, the chart `values.yaml`, both test-stand values files, and the docs that name the suite and the stand. I loaded `english-developer-style`. `test-authoring` was not needed: the change has no test code.

The change touches only a Makefile, three docs pages and a README, so I filled the form through the §2a analogues. The drift script ran with exit 0 and no output, because it has no code members to parse.

I ran no cluster command. The only tool checks were `make -n` and `git grep`. Local Helm is v4.3.0, so the two Helm behaviors the commit message states (v4.3.1 prints nothing, v3.22.1 fails with "unable to get pod logs for parity-suite") could not be reproduced here.

## Item 1: Comments consistent with the code and with each other

Analogue used: every statement a changed file makes about another file, a default, or a tool.

Two statements checked out. The new `Makefile` comment on `run-suite` argument `$(4)` ("no shorter than its `suite.activeDeadlineSeconds`") matches the README's "at least as long as `suite.activeDeadlineSeconds`". Both agree on the `15m` default that equals `activeDeadlineSeconds: 900` (`values.yaml:99`). `suite.name` does name the Job (`suite.yaml:19`).

**Finding 1.1 (substantive), `Makefile:49-52` and `helm-templates/authz-test-stand/README.md:69-70`.**
- The new comment says a longer suite "raises this together with suite.activeDeadlineSeconds in its values". The README says to keep `--timeout` at least as long as `suite.activeDeadlineSeconds`.
- Both name two limits. A third one fires first. `helm-templates/authz-test-stand/values.yaml:95-96` and `test/k8s/test-stand-values.yaml:55-56` pass `-test.timeout 600s` to the suite binary. That is 10 minutes, shorter than the 15-minute deadline.
- A reader who raises only the two documented limits still has the suite killed at 10 minutes by `go test`.
- Request: name `-test.timeout` in `suite.args` in both places (see 3.1).

**Finding 1.2 (substantive), `README.md:61-62` (the chart README).**
- It says "Helm 4 prints nothing for it, and Helm 3 fails with `unable to get pod logs`".
- The commit message names the exact versions and the full text (`unable to get pod logs for parity-suite`).
- The README states the behavior for every Helm 3 and every Helm 4 release, and I could not verify that here. Request: either name the versions the behavior was seen on, as the commit message does, or limit the sentence to "does not print the Job's log".

**Finding 1.3 (substantive), `docs/local-integration-tests.md:190`.**
- The remedy reads "Run `make e2e-down` once, then `make e2e`".
- The row's symptom also names `make parity-harness`. A reader who hit the error on `parity-harness` is sent to `make e2e` rather than `make parity`.
- `e2e-down` deletes the whole kind cluster, so the parity stand is wiped too. The remedy works, but the follow-up command is wrong for half the row.
- Request: "then rerun `make e2e` or `make parity`".

**Taste, `helm-templates/authz-test-stand/README.md:65-66`.** The two commands use `--timeout 15m` and `job/parity-suite`. The `parity-suite` name is the chart default and `15m` is the default deadline. One sentence ("with the default `suite.name`") would stop a reader copying them literally into a stand with another name. Expect this to be declined.

No comment narrates the change. The "Terms the change introduces" check found no coined terms: `ownership metadata`, `test hook` and `suite Job` all come from Helm or from the code.

## Item 2: Claimed cases covered

Claimed cases come from the three review comments and the commit message. The change adds no test code, so the cover is the command or file that makes each claim true.

| Claim | Covered by |
| --- | --- |
| Comment 1 / message: `make e2e-down` is needed once on an old stand | Documented in `test/k8s/README.md:47-49` and the `docs/local-integration-tests.md:190` row. No run of the failing install on an old stand is shown. |
| Comment 1: `parity-harness` fails the same way | Named in the docs row; the `test/k8s/README.md` text says "older `make e2e` or `make parity`". |
| Comment 2 / message: `kubectl logs job/<suite.name>` prints the log | Documented. `make -n` shows the Makefile does the same with `kubectl logs -f job/<name>`, but nothing runs the README's exact `helm test … ; kubectl logs job/parity-suite` pair. |
| Comment 3 / message: `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` set the wait | `make -n parity-suite PARITY_SUITE_TIMEOUT=30m` prints `--timeout 30m`. The default prints `15m`. |
| Message: "let a suite outlast 15 minutes" | **Not reachable through the two knobs.** See 3.1. |

Command lines the change adds or edits, with the form that runs the same command:

| Command | Runs as |
| --- | --- |
| `helm test authz-test-stand --timeout 15m` (README) | `make e2e-suite` and `make parity-suite` run `helm test authz-test-stand --timeout $(4)`, with `--kube-context` and `-n` added. The form matches. |
| `kubectl logs job/parity-suite` (README) | The Makefile runs `kubectl logs -f job/<name>` during the run. The post-run form is `none`. |
| `make e2e-down` (docs) | An existing target. |

- For the `none` entry, the property the outcome depends on is that the Job still exists after `helm test`. `suite.yaml:12-13` says it is kept, and `hook-delete-policy: before-hook-creation` deletes it only before the next run. So `kubectl logs job/<suite.name>` should print the log. A `none` is not owed a finding here, since the Makefile's own `logs job/` call shows the form works on that object kind.

**Finding 2.1 (substantive), `docs/local-integration-tests.md:191`.**
- The row for the first-run Keycloak wait was rewritten.
- Before: "times out at `rollout status deploy/keycloak`". After: "runs out of its 10-minute wait".
- No sentence in the commit message claims it, and the three comments don't ask for it.
- It is likely correct, since the harness is now `helm … --wait --timeout 10m` (`Makefile:76`). But it is a behavior-description hunk that belongs to an earlier change.
- Request: add a sentence to the commit message that claims the rewrite, or move it to its own change.

## Item 3: Boundaries, partitions, and the negative control

Analogue used: a configuration whose answer lies in another file. Partitions are the old-stand state, the two suites and the timeout values. The negative control is the fresh cluster.

**Finding 3.1 (substantive), `Makefile:49-52`, `Makefile:103-104`, `helm-templates/authz-test-stand/values.yaml:95-99`, `test/k8s/test-stand-values.yaml:55-56`.**
- The other limits on the same work are as follows:

| Limit | Set by | Value |
| --- | --- | --- |
| `go test -test.timeout` | `values.yaml:95` and `test/k8s/test-stand-values.yaml:55` | 600s |
| `activeDeadlineSeconds` | `values.yaml:99` | 900s |
| `helm test --timeout` | the Makefile | 15m, now overridable |

- The inner limit does not fire first at the defaults. The Job deadline (900s) and the helm timeout (15m) are equal. `helm test` starts its clock before the Job is created. After the `helm test` call starts, the Job is created, and the hook then waits for the container to start. So `helm test` times out first, with a Helm timeout error rather than the Job's `DeadlineExceeded`.
- The "no shorter than" rule in the `$(4)` comment is satisfied by equality, which lets this race happen.
- Raising `E2E_SUITE_TIMEOUT` and `activeDeadlineSeconds` just past 15 minutes has no effect on a suite that runs past 10 minutes, because `-test.timeout 600s` kills it first.
- Request: derive one limit from the other. The Makefile could pass `--set suite.activeDeadlineSeconds=<seconds>` computed from the variable, and set `-test.timeout` below the deadline. Or state in both docs the three values to raise together, with the order (`-test.timeout` < deadline < helm timeout).
- Request: run the raised case (a suite given 1800s in all three) to show it works.

**Finding 3.2 (substantive), the old-stand state, `Makefile:76`, `Makefile:163` (the harness targets).**
- The commit chose the documented remedy (comment 1's second option). That is acceptable, but the remedy has not been run on the state it targets.
- Nothing in the change shows `make e2e-down` followed by `make e2e` working from a cluster set up by the old harness. CI starts fresh.
- The error text quoted in the docs, `exists and cannot be imported into the current release: invalid ownership metadata`, matches comment 1 and comes from Helm. I can't verify it here.
- Request: one run of the old-stand path, or a sentence in the commit message stating it was not run.

**Finding 3.3 (substantive), the docs remedy against the objects the comment lists.**
- Comment 1 lists the affected objects. `test/k8s/README.md:47-49` says "the harness objects that `kubectl apply` created" without naming them, and the troubleshooting row does the same. This is a docs wording gap rather than a behavior fault.
- The detail that matters: the remedy deletes the whole cluster. A reader with other work in it loses it. The alternative, `kubectl delete` of those objects, is not offered.
- Request: either name the objects, or add that `make e2e-down` deletes the cluster, namespaces and images included.

Not a finding: the boundary values of `--timeout` (`15m` against `900`) are covered by 3.1. The parity and runtime suites are both threaded through `run-suite`'s argument `$(4)`. Both defaults print correctly under `make -n`.

## Item 3a: Level, placement, and the environment

Analogue: which file holds each rule. The timeout variable sits with the other `E2E_*` variables, and its comment is in the same block as `E2E_HELM_ARGS`. The old-stand note is in `test/k8s/README.md` and in the troubleshooting table of `docs/local-integration-tests.md`, as comment 1 asked. **none.** No gate for these files runs offline.

## Item 4: Names by content, not by position

**none.** I checked the added text for ordinals. The only position words are "first run" in the troubleshooting row, and "before the first run of the test-stand chart", which names an event rather than a place in a list.

## Item 5: The failure report

Analogue: what a rule tells the reader to look at when it fails. The new troubleshooting row names the exact error string, the command that shows its cause, and the remedy. **none** otherwise.

## Item 6: What the writer says it verified

The commit message states no run, red or green, for any of the three fixes. No reproduction of the old-stand failure, no `helm test --logs` output, no run with a raised timeout. The Helm 4.3.1 and 3.22.1 behavior is presented as observed, but the commit has no record of it.

## Item 7: Siblings of the change

**Finding 7.1 (substantive), `test/k8s/README.md:66-70`.**
- This paragraph lists the Makefile's overrides: `KIND_CLUSTER`, `E2E_NAMESPACE`, `PARITY_NAMESPACE`, `E2E_ARTIFACTS`, `E2E_HELM_ARGS`, `E2E_BASE_URL`, `PARITY_AC_BASE_URL`. The two new variables, `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`, are not in it.
- It is the one place that documents the set, and the new members are only in the Makefile comment. Nothing in the prose counts the set, so no old size to fix.
- Request: add both, with the note that they must move together with `suite.activeDeadlineSeconds` and `-test.timeout`.

**Finding 7.2 (substantive), `test/parity/README.md:61` and `docs/local-integration-tests.md` (`e2e-down` mentions).**
- The remedy "run `make e2e-down` once" is stated in two places. Other places that tell a reader to bring up the stand (`README.md:125`, the parity README's targets table) do not carry it.
- The symptom names two targets, `e2e-harness` and `parity-harness`. The docs row covers both, but `test/parity/README.md` has no note, and it is where a parity-only user reads.
- Request: one sentence in `test/parity/README.md`, or a link to the row.

**Sibling of comment 2.** Other places that print the suite log through Helm: `git grep "helm test"` finds `docs/local-integration-tests.md:106` and `test/k8s/README.md:59`. Both say the Makefile streams the log and not `--logs`. Not affected. The Makefile's own `run-suite` does not use `--logs`.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The timeout text names two limits, and `-test.timeout 600s` is a third that fires first | Substantive | `Makefile:49`, `helm-templates/authz-test-stand/README.md:69` | 1 |
| README states Helm 3/4 log behavior without a version | Substantive | `helm-templates/authz-test-stand/README.md:61` | 1 |
| Remedy says "then `make e2e`" for a `parity-harness` failure too | Substantive | `docs/local-integration-tests.md:190` | 1 |
| Rewritten Keycloak-wait row is not claimed by the commit message | Substantive | `docs/local-integration-tests.md:191` | 2 |
| Raised deadline cannot take effect (`-test.timeout 600s` first; helm and Job deadlines equal) | Substantive | `Makefile:103`, `values.yaml:95-99`, `test-stand-values.yaml:55` | 3 |
| The old-stand remedy was never run on an old stand | Substantive | `Makefile:76` | 3 |
| Remedy does not name the objects or say it deletes the cluster | Substantive | `test/k8s/README.md:47` | 3 |
| Commit states no red run or mutation evidence | Substantive | commit message | 6 |
| New variables missing from the overrides paragraph | Substantive | `test/k8s/README.md:66` | 7 |
| `test/parity/README.md` has no old-stand note | Substantive | `test/parity/README.md:61` | 7 |
| README commands hardcode `parity-suite` and `15m` | Taste | `helm-templates/authz-test-stand/README.md:65` | 1 |
