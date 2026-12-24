**Final review of `58316ca..HEAD` (4 commits)**

- **Task statement:** none was handed over. Claimed cases come from the four commit messages and the test class comments only.
- **Pull request:** no title, description or merge base was handed over, so the pull-request reading of item 2 was not done.
- **Skills loaded:** `final-review`, `test-authoring` and `english-developer-style`, all from the supplied directory. `test-authoring` was read to line 738. The remaining worked examples were not read.
- **Not installed:** the doc-comment skill for Go (`godoc-authoring`), `change-description-authoring` and `root-cause-fix` are not in the supplied directory. I filed only what `final-review`'s own text states.
- **Drift script:** it ran and printed nothing, as it does for Go. It does not parse Go, Make, Helm or YAML, so I found the changed members by reading the diff.
- **Checks run:**
  - `go test` in `test/integration/pipstub` passes.
  - `helm lint` and `helm template` over a scratch copy of the chart pass for both values files. The copy had `files/` filled from the sources, because `make test-stand-files` needs Docker.
  - Local Helm is 4.3.0, kubectl is 1.33.9, and there is no cluster.
- **Reading used:** this is a change with code, so the code reading applies. Items 1–8 are answered below.

## Item 1: comments consistent with the code and with each other

- **`test/integration/pipstub/main.go`, `callRecord.RequestURI` comment** (substantive). "so that a caller that encodes a value in the path differently from one that does not can be told apart" is a stacked relative with an elided comparison. It has to be read twice. Request: "so that a value encoded in the path (`%2F` against `/`) shows how it was encoded."
- **`Makefile`, comment above `E2E_SUITE_TIMEOUT`** (substantive). It says a longer suite "raises this together with suite.activeDeadlineSeconds". That is false for a suite that must run past 10 minutes. See item 3, where `-test.timeout 600s` in `suite.args` fires first.
- **Makefile `run-suite` comment** (taste). It restates the loop ("polls for up to three minutes"). That is true, since 90 × 2 s is 180 s. It also gives the reason, which is that `logs -f` fails while the container is being created, so it stays.
- **`helm-templates/authz-test-stand/templates/suite.yaml`, `emptyDir.sizeLimit`** (substantive). The expression `.Values.suite.resources.limits | default dict | dig "ephemeral-storage" "256Mi"` has a bare fallback of `256Mi`. The comment above it says only that a test gets `/tmp`. A reader cannot tell why the `emptyDir` limit is tied to the container's `ephemeral-storage` limit, or why `256Mi` is the fallback. The comment must answer that.
- **Comment above `TestHandlePIP_DefaultRouteAnswersUnroutedPaths`** (taste). It retells the rows. `test-authoring` §7 says a comment should not do that.
- **Doc comments on `handlePIP` and `defaultRoute`:** consistent with the code. "No request path is `*`" holds, because `http.ServeMux` answers 400 to `OPTIONS *` before the handler runs.
- **Terms:** "default route", "unrouted", "harness" and "stand" all have sources in the code or the base. No coinage found.
- **Narration:** the `5dcb6be` commit body narrates the old behavior, which is allowed in a commit message. No `now` or `no longer` in the added comments.

## Item 2: claimed cases covered

| Claimed case | Test | Status |
| --- | --- | --- |
| Unrouted path gets the default route | `…DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` | covered |
| Routed path keeps its own answer | `…/a routed path keeps its own answer` | covered |
| No default route answers 404 as before | `…/an unrouted path without a default route is 404` | covered |
| Route with no responses falls through to the default route | `…/a routed path with no responses gets the default answer` | covered |
| Route with no responses falls through "or to 404" | none (routed route with empty responses, no default) | **not covered** |
| Default route serves its sequence across paths, clamped to the last | `…DefaultRouteServesItsSequenceAcrossPaths` | covered |
| Call record keeps `requestUri` as sent | `…RecordsTheRequestTargetAsSent` | covered |
| `/pip-stub/configure` takes `*` | none through `handleConfigure` | taste; `handleConfigure` is unchanged and keys by any path |
| pip-mock and entitlements-mock behave as before | the no-default case | covered |
| Every Pod is non-root with the RuntimeDefault seccomp profile. Every container drops all capabilities and has no privilege escalation. Every container except Keycloak has a read-only root filesystem. | none | **not covered** (see below) |
| Every object carries the `app.kubernetes.io` labels and `helm.sh/chart`. Selectors keep `app: <name>`. | none | **not covered** (see below) |
| `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` set the wait | none | partly; see item 3 |
| The README's `kubectl logs job/<suite.name>` after `helm test` | none | see command table |

- **Security-context and label claims** (substantive). The chart is only linted in CI (`integration-tests.yaml:83-84`). `test/scripts/test-chart-render.sh` renders only `authz-agent` and `authz-policy-admin`. I rendered both values files by hand. Every Deployment and Job carries `runAsNonRoot` and a read-only root, except Keycloak, and every object carries `helm.sh/chart`. That is a one-off check, not a test. Request: add render assertions for the test-stand chart, one per claim and with both values files.
- **Missing 404 case** (substantive). Add a row to the pipstub table: route `/routed` with empty responses and no default route, expecting 404. Before the fix this input indexed `-1` and panicked.

**Commands the change tells someone to run**

| Command | Outcome promised | Script, target or job that runs the same form |
| --- | --- | --- |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` (chart README, step 3) | exits non-zero on failure and leaves the log readable | none. `make e2e-suite` and `make parity-suite` use `& … kubectl wait --for=create … logs -f` instead. |
| `helm test … --logs` prints nothing on Helm 4.3.1, and fails with `unable to get pod logs for parity-suite` on Helm 3.22.1 (`5dcb6be` message, chart README) | claim about Helm's behavior | none. No run is recorded for either version. Local Helm is 4.3.0, and I cannot verify 3.22.1 here. |
| `helm upgrade authz-test-stand helm-templates/authz-test-stand --reuse-values --set suite.env.RUNTIME_SUITE_RUN=… --set-string suite.env.FULL_RUNTIME_SUITE=false`, then `make e2e-suite` (`docs/local-integration-tests.md`) | runs a subset | none |
| `make e2e-down` once before the first run (`test/k8s/README.md`, troubleshooting row) | clears the `invalid ownership metadata` failure | none |

- **Unrun command forms** (substantive). Each of these is a documented form that no script, target or job runs.
  - The README form depends on the Job staying after the hook. The template's `before-hook-creation` keeps it, so that part holds. The Helm-version behavior it cites is unrun.
  - The subset form depends on `--reuse-values` with a chart whose `files/` must already be generated. It also depends on `$(RUNTIME_SUITE_RUN)` expanding in `args`, which Kubernetes does for `env`.
  - Request: one recorded run per form, or the documented form replaced by the one a target runs.

**Hunks no commit message claims** (substantive)

- `test/svt/common/compose/docker-compose.yml`: Keycloak moved from `26.0` to `26.3.5@sha256:…`. This is a version change in a file the change otherwise does not touch. Request: a sentence in `8b85515` with the run that checks it, or move it to its own change.
- `test/k8s/parity/idp-seed/parity-realm.json`: +318 lines, from 6 users and 2 clients to 14 users and 7 clients.
  - The additions are the clients `parity-m2m-tenant-a`, `-b`, `-unknown` and `-empty` and `parity-end-user-tenant-a`, plus the users `mt-a`, `mt-a-admin`, `parity-r29-scope` and `parity-r30-scope`.
  - The commit says only "The parity realm gains a second tenant realm, parity-mt-b". `idp-seed/README.md` documents part of it.
  - `git grep` finds no test that uses these clients or users, so they have no test.
  - Request: claim them in the message, or move them to the change that adds the cases that use them.

## Item 3: boundaries, partitions and the negative control

- **Pipstub:** the invalid and empty partitions are present, as is the control (a routed path keeps its answer). The one missing combination is in item 2.
- **State the earlier version left behind** (substantive). `8b85515` replaces objects that `kubectl apply` created. The names collide, for example the ConfigMap `keycloak-realms` and the ServiceAccount `runtime-suite`. The remedy `make e2e-down` is documented, but no run on an old cluster is recorded, and there is no cluster here. Request: one run of the remedy on a cluster set up by the previous `make e2e`.
- **Setting that now reaches a new consumer** (substantive).
  - `E2E_HELM_ARGS` now also reaches the test-stand install.
  - Names that both charts read: top-level `TAG` and `IMAGE_PULL_POLICY` (`values.yaml:12-13` against the agent's `:5` and `:88`, and the policy-admin's `:5` and `:50`).
  - The documented example `--set IMAGE_PULL_POLICY=Never` means the same thing everywhere. A value meant for the agent chart, such as `--set TAG=<agent version>`, now also sets the tag of the pip-stub, parity-suite and tenant-manager images.
  - No test or run gives the stand a value meant for the agent. Request: say in the Makefile comment that `TAG` applies to the stand too, or give the stand its own key.
- **Replaced mechanism: the old `kubectl wait --for=condition=Ready pod` against the new `run-suite`** (substantive).
  - The old target failed after 3 minutes with kubectl's timeout message. The most common fault is a Pod that never starts, for example `ErrImageNeverPull` with `IMAGE_PULL_POLICY: Never` after a missed `e2e-images`.
  - The new `run-suite` waits up to 2 minutes for the Job to be created. It then polls `logs` for up to 3 minutes, silently. After that `logs -f` fails once, and `wait $helm_pid` waits for `helm test`, which runs to its `--timeout`.
  - Per the skill's rule, that is up to 15 minutes. It also prints less, because the old target named the Pod condition.
  - No sentence in the change accepts this, and no run is recorded.
  - Request: a bounded wait at the old 3 minutes, or a run of this fault with its duration and output.
- **Limits on the same work** (substantive).
  - The chain is `-test.timeout 600s` in `suite.args` (both values files), then `suite.activeDeadlineSeconds` (900, the default in `values.yaml`), then `helm test --timeout 15m` (`E2E_SUITE_TIMEOUT`).
  - Raising the deadline and `E2E_SUITE_TIMEOUT` past 15 minutes, which is the claim of `5dcb6be`, does not let a suite outlast 10 minutes. The inner `-test.timeout` fires first, and `suite.args` is never mentioned.
  - At the defaults, `E2E_SUITE_TIMEOUT` (900 s) equals `activeDeadlineSeconds` (900 s) but starts before the Job exists. `helm test` therefore times out first and reports its own timeout message instead of the Job's deadline.
  - Request: derive `-test.timeout` from `activeDeadlineSeconds` in the chart, and default the Makefile wait to the deadline plus a margin. Add a render check that shows the relation.
- **Findings above this paragraph that touch the same members:** Item 8 does not take over the `run-suite` member or the pipstub member, because each changed once in the range.

## Item 3a: level, placement and the environment

- The pipstub tests are in-process, small, and in `main_test.go` beside the existing `handlePIP` tests. The `serve` helper is new, and no existing helper builds the same thing. None.
- Chart and Makefile behavior needs a cluster, which this review lacks. The only CI job that runs it is `kind-e2e` (and `kind-parity` for the parity values). Neither asserts the security context, labels or the timeout relation. See item 2.
- The new `helm lint` step runs only after `make test-stand-files`, which is correct.

## Item 4: names by content, not by position

None. The test case names are by content and no ordinals appear. The mislabeled "the second tenant realm" in the commit message is a count, not a name.

## Item 5: the failure report

None. Both new multi-field assertions print every operand. A boolean wrapped around a comparison is present, but its `t.Errorf` prints both sides. The table cases are named by content.

## Item 6: what the writer says it verified

No red run on the base commit and no mutation verdict is stated for the pipstub tests. Only the new default-route and `requestUri` tests could have been red-checked. No run is recorded for the chart, the Makefile target, the `run-suite` fault, the `make e2e-down` remedy, or the Helm 3.22.1 and 4.3.1 behavior. I did not run the suite to supply it.

## Item 7: siblings of the change

- **References to removed files:** `git grep` for the deleted manifests, the old ConfigMap names and the old credentials directory finds no remaining reference outside the chart.
- **Helpers:** `handlePIP` has no other caller.
- **Set growth:** the release set is now five images, and the Dockerfile header and README list them. The CI image matrix (`.github/docker-dev-config.json`) and `.qubership/docker.cfg` both add all three. The `docker-release.yaml` header names them.
- **Count of the old size:** the `docker-release.yaml` header now says "every image". README prose says "the two images" nowhere else.
- **Idp seed README** (taste). It says stock Keycloak "26.6.4" does not tolerate `_comment`. The stand pins 26.3.5. That text predates the change, and the change makes the mismatch visible. Request: confirm the intended version, or drop the number.

## Item 8: cases added at one site

None. The drift script's `--history` listed no member, because it parses only JVM languages. By hand, `handlePIP` and the `run-suite` define have one change each in the range, so none reaches the three-change screen.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Parity realm gains 5 clients and 4 users that no commit message or test claims | Substantive | `test/k8s/parity/idp-seed/parity-realm.json`, `8b85515` | 2 |
| Keycloak bumped 26.0 to 26.3.5 in the SVT compose file, unclaimed | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| Security-context and label claims have no render assertion | Substantive | `17b17fc`, `test/scripts/test-chart-render.sh` | 2 |
| Routed-but-empty route with no default route (404) is untested | Substantive | `test/integration/pipstub/main_test.go`, `TestHandlePIP_DefaultRouteAnswersUnroutedPaths` | 2 |
| Four documented command forms are run by no target or job | Substantive | `helm-templates/authz-test-stand/README.md` step 3; `docs/local-integration-tests.md`; `test/k8s/README.md` | 2 |
| `-test.timeout 600s` fires before the raised deadline; `5dcb6be` claim and Makefile comment are incomplete; `helm test` timeout equals the deadline | Substantive | `Makefile` (`E2E_SUITE_TIMEOUT`), `test/k8s/test-stand-values.yaml`, `helm-templates/authz-test-stand/values.yaml` | 3 |
| Replacement of the Pod-Ready wait fails later (up to 15 min against 3 min) and prints less, with no run | Substantive | `Makefile` (`run-suite`) | 3 |
| Remedy for objects left by `kubectl apply` not run on that state | Substantive | `test/k8s/README.md`, `docs/local-integration-tests.md:190` | 3 |
| `E2E_HELM_ARGS` now reaches the stand; shared names `TAG` and `IMAGE_PULL_POLICY` unchecked | Substantive | `Makefile` (`e2e-harness`) | 3 |
| `RequestURI` comment is a stacked relative that needs two reads | Substantive | `test/integration/pipstub/main.go` (`callRecord`) | 1 |
| `emptyDir.sizeLimit` expression and its `256Mi` fallback have no explanation | Substantive | `helm-templates/authz-test-stand/templates/suite.yaml` (volumes) | 1 |
| No red run, mutation verdict or cluster run recorded | Substantive | all four commits | 6 |
| Test comment retells the rows | Taste | `main_test.go`, comment above `…DefaultRouteAnswersUnroutedPaths` | 1 |
| Keycloak version named in the idp-seed README differs from the pinned one | Taste | `test/k8s/parity/idp-seed/README.md` | 7 |

Checks I could not do: the Helm 3.22.1 and 4.3.1 `--logs` behavior (local Helm is 4.3.0), any run on a cluster, `docker build` of the transfer image (no Docker), and the pull-request reading of item 2 (no title, description or merge base). Nothing was changed or committed.
