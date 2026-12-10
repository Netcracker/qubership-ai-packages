I've read the diff and the skills and checked the Makefile, the chart and the values. Now I'm writing the report.

# Final review: `17b17fc..HEAD` (5dcb6be)

Inputs: the three review comments, the commit message, and the diff. The drift script printed nothing, because the change has no code members. Under §2a the form uses the analogues for the Makefile, the chart README and the two docs pages. I loaded `english-developer-style` and `test-authoring` (the first 539 lines).

## Item 1: comments consistent with the code and with each other

**Finding A (substantive).** `Makefile:49-52` and `Makefile:103-104`, and `helm-templates/authz-test-stand/README.md:69-70`, all say the `helm test` timeout must be "no shorter than" `suite.activeDeadlineSeconds`.
- The chart default is 900 s (`values.yaml:99`), which is the same 15 m as `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`.
- `helm test` starts its clock before the Job exists, so at equal values helm's timeout fires first. The user sees helm's timeout error, not the Job's `DeadlineExceeded`.
- "At least as long" is therefore the wrong bound. It should be "longer than, by the time the Job takes to start".
- Request: say "longer than" and give the margin.

**Finding B (substantive).** The same three comments imply that raising the Make variable and `suite.activeDeadlineSeconds` is enough to let a suite outlast 15 minutes. It is not.
- Both harness values files pass `-test.timeout 600s` in `suite.args` (`test/k8s/test-stand-values.yaml:~52`, and the chart default `values.yaml:~93` that the parity stand inherits).
- The Go test binary stops at 10 minutes, below both limits.
- Request: name `-test.timeout` in the comments as a third value to raise, or derive it from the deadline.

**Finding C (taste).** The row in `docs/local-integration-tests.md` about `rollout status deploy/keycloak` was rewritten to "10-minute wait". The old text was already stale, because `e2e-harness` uses `helm --wait --timeout 10m`. No sentence in the commit message claims the edit. It is correct, so I leave it as is.

No narration words (`now`, `no longer`) appear in the added comments. Terms (`suite`, `Job`, `stand`) all come from the chart. No coinages.

## Item 2: claimed cases covered

| Claim | Covered by |
| --- | --- |
| `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` set the wait | `make -n e2e-suite E2E_SUITE_TIMEOUT=40m` shows `--timeout 40m`. I ran it. For `parity-suite`, the call at `Makefile:163` is identical in form and I did not run it. |
| Default stays 15m | Visible in the Makefile. No run. |
| `--logs` prints nothing in Helm 4 and fails in Helm 3 with `unable to get pod logs for parity-suite` | No test or run. The commit names Helm 4.3.1 and 3.22.1. The local Helm is 4.3.0, and there is no cluster. I could not check this. |
| `kubectl logs job/<suite.name>` prints the log after `helm test` | The Job keeps its pod after the run (`suite.yaml:12`, `before-hook-creation` only). The `make` target runs the same sequence, but with `logs -f` and with the helm test in the background. |
| An older `make e2e` left objects Helm cannot import | The remedy (`make e2e-down`) was not run on such a state. No cluster, and CI starts fresh. |

The `helm test authz-test-stand --timeout 15m` line in the README matches the `--timeout` form the Make target runs. The README's `kubectl logs` and the Makefile's `logs -f` differ only by the follow flag.

Unclaimed behavior hunks: none beyond Finding C.

## Item 3: boundaries, partitions, negative control

- **Inherited state (substantive, unverifiable here).** The change documents a remedy for existing clusters but runs it on no inherited state. I could not run it without a cluster, so the report states it as unrun. Request: one run of `make e2e` on a cluster from the previous commit, then `make e2e-down` and `make e2e`.
- **Limits on the same work.**
  - Inner limit at defaults: the Job deadline does not fire before helm's timeout (Finding A).
  - A raised setting without the others has no effect: raising only the deadline is capped by the 15 m helm timeout, raising only the Make variable is capped by the 900 s deadline, and raising both is capped by `-test.timeout 600s` (Finding B).
  - The comment asks for variables that "let a later change raise both limits together". They are still independent values with no derivation. Request: derive the deadline from the variable, or add a check that compares them.
- **The control.** The default value stays 15m, so a run without the override is the control. Present.
- **Mechanism replaced:** none.

## Item 3a: level, placement, environment

None. The change has no code or test. The behavior sits in a Makefile and a chart that need a cluster, so there is no in-process level. CI runs `make e2e-suite` and `make parity-suite` (`integration-tests.yaml:151,197`), which exercise the default `--timeout 15m` path.

## Item 4: names by content

None. I checked the headings and the row text for ordinals.

## Item 5: failure report

None. There are no assertions. The one printed diagnostic is quoted as a literal (`exists and cannot be imported into the current release: invalid ownership metadata`).

## Item 6: what the writer says it verified

The commit message states no run on the base commit, no `make -n`, and no check of the Helm behavior it describes. Nothing in the report states evidence either.

## Item 7: siblings

**Finding D (substantive).** `docs/local-integration-tests.md:190` has a symptom naming two targets, `make e2e-harness` or `make parity-harness`, and an action naming one: "Run `make e2e-down` once, then `make e2e`". After a `parity-harness` failure, the next step should be `make parity`. Request: name both, or write "then rerun the target that failed".

**Finding E (substantive).** `test/k8s/README.md:66-71` lists the Make overrides: `KIND_CLUSTER`, `E2E_NAMESPACE`, `PARITY_NAMESPACE`, `E2E_ARTIFACTS`, `E2E_HELM_ARGS`, `E2E_BASE_URL`, `PARITY_AC_BASE_URL`. It does not list `E2E_SUITE_TIMEOUT` or `PARITY_SUITE_TIMEOUT`.
- It also says which target each override takes effect at. These two take effect at `e2e-suite` and `parity-suite`, while the deadline they pair with takes effect at the harness install.
- No other file lists these variables (`git grep` found only this file).
- Request: add both, with the target at which each applies.

**Finding F (taste).** `README.md:61-66` shows the literal `kubectl logs job/parity-suite` after a sentence that says the name comes from `suite.name`. A reader whose stand sets another name copies the wrong line. Writing `job/<suite.name>` would match the commit message.

Remedy coverage: the `make e2e-down` remedy deletes the whole kind cluster, so it covers both namespaces. The README note in `test/k8s/README.md:47-49` mentions both `make e2e` and `make parity`. The troubleshooting row is the one that misses the parity case (Finding D).

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| "No shorter than" is the wrong bound: at equal values helm's timeout fires before the Job's deadline | Substantive | `Makefile:50,104`; `helm-templates/authz-test-stand/README.md:69-70` | 1 (A), 3 |
| Raising both limits still leaves `-test.timeout 600s` in the suite args at 10 minutes | Substantive | `test/k8s/test-stand-values.yaml:~52`; `helm-templates/authz-test-stand/values.yaml:~93` | 1 (B), 3 |
| The old-cluster remedy was never run on an inherited state | Substantive | `docs/local-integration-tests.md:190`; `test/k8s/README.md:47-49` | 3 |
| The parity symptom gets the `make e2e` remedy | Substantive | `docs/local-integration-tests.md:190` | 7 (D) |
| The new variables are missing from the override list | Substantive | `test/k8s/README.md:66-71` | 7 (E) |
| Helm 3 and 4 `--logs` behavior has no test or run behind it | Substantive | `helm-templates/authz-test-stand/README.md:61-62` | 2 |
| Keycloak row rewritten without a claim | Taste | `docs/local-integration-tests.md:191` | 1 (C) |
| Literal `parity-suite` against `suite.name` | Taste | `helm-templates/authz-test-stand/README.md:66` | 7 (F) |

Checks not done: I did not run `helm test`, `kubectl`, or either harness, since there is no cluster. I did not verify the Helm 3.22.1 and 4.3.1 behavior the commit message describes; the local Helm is 4.3.0. I did not run `make -n parity-suite`, and I did not run the drift script's output through a code-member check, since it printed nothing for these files.
