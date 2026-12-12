I read `final-review/SKILL.md` and the `english-developer-style` skill. I did not load `test-authoring`, because the change has no test code. I ran no cluster and no `helm test`. `comment-drift.py` was not run: the change is a Makefile and Markdown pages, which it does not parse. The merge base was not handed over, so I read the change as the single commit. No previous report exists. The writer handed over no checks of its own.

The task statement is the three review comments, plus the commit message. I used the "change with no code" analogues of §2a for each item.

## Item 1: comments consistent with the code and with each other
Analogue: every statement one file makes about another, such as counts, referenced values and named targets.

- **Substantive:** `Makefile:49-50` says a longer suite "raises this together with `suite.activeDeadlineSeconds` in its values". `Makefile:103-104` says the helm wait is "no shorter than" that value. Both leave out a third limit. Both values files pass `-test.timeout 600s` to the test binary (`test/k8s/test-stand-values.yaml:55`, chart default `values.yaml:94`). A suite longer than 10 minutes is killed by Go's test timeout regardless of the other two settings. The same omission is in the chart README's last paragraph (`helm-templates/authz-test-stand/README.md:69-70`). The request is to name `-test.timeout` as the third value to raise, in the Makefile comment and in that README paragraph.
- **Substantive:** the new troubleshooting row at `docs/local-integration-tests.md:190` names two failing targets, `e2e-harness` and `parity-harness`. Its remedy ends "then `make e2e`", which does not rerun a failed parity install. See Item 7.
- Narration: none. The README's "Helm 4 prints nothing, Helm 3 fails" generalizes from the commit message's single version per major (4.3.1 and 3.22.1). I could not check it, because the local helm is 4.3.0. This is **taste**: say "Helm 4.3.1" and "Helm 3.22.1", or the versions you tested.
- Terms the change introduces: none coined. `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` follow the existing `PARITY_` and `E2E_` prefixes.
- Dense sentences: none that need a second pass.

## Item 2: claimed cases covered

| Claim | Command or check | Covered by |
| --- | --- | --- |
| A longer suite deadline needs a longer helm wait | `make e2e-suite E2E_SUITE_TIMEOUT=30m` | I ran `make -n`. It prints `--timeout 30m`, and `make -n parity-suite` prints `15m`. No CI job or script sets either variable, so the override is not run anywhere. |
| An older cluster fails with `invalid ownership metadata` and `make e2e-down` fixes it | the remedy, as documented | none (no cluster here) |
| `helm test --logs` prints nothing or fails for a Job | `helm test authz-test-stand --timeout 15m`, then `kubectl logs job/parity-suite` | CI runs the Makefile's `kubectl logs -f job/…` form. The README's two-line form is not run by any target. |

- The ownership error text and the Helm 3 `unable to get pod logs` text come from the commit message. Nothing in the repository checks them, and the diff alone cannot confirm them. The remedy has the same gap: nothing runs `make e2e-down` and then the install on an old-state cluster.
- Reading the claims the other way: `docs/local-integration-tests.md:191` rewrites the Keycloak row ("rollout status … on the first run" becomes "runs out of its 10-minute wait"). The 10 minutes matches `--wait --timeout 10m` at `Makefile:97`. The commit message does not mention it. It is a stale-fact correction, so I did not file it.

## Item 3: boundaries, partitions, and the negative control
- **Pre-existing state:** the change documents the remedy but does not run it on old state. No cluster is available here, so the request is a run, by the writer, of an old-state install followed by `make e2e-down` and a fresh install.
- **Substantive (limits on the same work):** the helm wait and the Job's own deadline are both 15 minutes. Helm's clock starts before the Job exists, because it first deletes the previous hook. So at the defaults helm times out first, and the user sees helm's timeout message instead of the Job's `DeadlineExceeded`. The comment's "no shorter than" is met by equality only. The documented setting raised just past `-test.timeout` (item above) has no effect. The request is to derive one limit from the other. For example, set the helm wait to `activeDeadlineSeconds` plus a margin, or document the margin.
- Empty `PARITY_SUITE_TIMEOUT=` makes `--timeout &`, which helm reads as a bad argument. This is minor, and I did not file it.
- Control: `make -n` shows both suites still default to 15m, so the default is unchanged.

## Item 3a: level, placement, and the environment
None. The change is Makefile and docs, and no in-process test is possible. The `kind-e2e` CI jobs (30-minute limit) run `make e2e-suite` and `make parity-suite` with the defaults only.

## Item 4: names by content, not by position
None. I checked the new headings and the troubleshooting row.

## Item 5: the failure report
None. The change has no assertions. The new row quotes the helm error as a literal.

## Item 6: what the writer says it verified
Neither a red run nor a mutation verdict is stated. The commit message reports helm behavior for 4.3.1 and 3.22.1 but no run of the three fixes.

## Item 7: siblings of the change
- **Substantive:** `docs/local-integration-tests.md:190`. The symptom names `make e2e-harness` and `make parity-harness`, and the action says "then `make e2e`". After a parity failure, `make e2e` rebuilds the e2e stand only. The request is "then rerun `make e2e` or `make parity`", or to say that `e2e-down` clears both namespaces. `test/k8s/README.md:47` handles both targets correctly.
- Set-size check: the new variables are not listed in `test/k8s/README.md:66-70`, which names the other overrides (`KIND_CLUSTER`, `E2E_HELM_ARGS`, `E2E_BASE_URL`, and the rest). **Substantive:** that list claims to name the overrides, so the request is to add `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` with the note that they take effect at `e2e-suite` and `parity-suite`.
- Old behavior: `git grep` finds no other `--logs` text and no other 15-minute wait for the suites. `docs/local-integration-tests.md:106` and `test/k8s/README.md:59` describe `e2e-suite` without a timeout, which stays true.

## Item 8: cases added at one site
`--history` is JVM-only, so I read `git log` for the touched files. No file has three or more steps. The Makefile `run-suite` macro was changed once in this commit. Result: none.

## Added instructions
Not applicable (no skill or instruction file). Added instructions: 0, no rows. Not findings: none.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comments name `activeDeadlineSeconds` as the only value to raise, but `-test.timeout 600s` also ends a suite at 10 minutes | Substantive | `Makefile:49`, `Makefile:104`, `helm-templates/authz-test-stand/README.md:69` | 1, 3 |
| Helm wait and Job deadline are both 15 minutes, and helm's clock starts earlier, so helm fires first | Substantive | `Makefile:51`, `helm-templates/authz-test-stand/values.yaml:99` | 3 |
| Remedy and symptom disagree on parity ("then `make e2e`") | Substantive | `docs/local-integration-tests.md:190` | 1, 7 |
| Override list leaves out the two new timeout variables | Substantive | `test/k8s/README.md:66` | 7 |
| The `e2e-down` remedy is documented but not run on an old-state cluster | Substantive | `docs/local-integration-tests.md:190`, `test/k8s/README.md:47` | 2, 3 |
| Helm 3 and Helm 4 behavior is stated per major, from one version each | Taste | `helm-templates/authz-test-stand/README.md:61` | 1 |

I did not check: the Helm 3.22.1 and 4.3.1 behavior (the local helm is 4.3.0), the real ownership error on an old cluster, and a run of the README's two-line `helm test` and `kubectl logs` form.
