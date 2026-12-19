I've read all four commits and checked what I could without a cluster. Here is the report.

# Final review: `58316ca..HEAD` (four commits)

**Inputs.** No task statement was handed over, so the claimed cases come from the four commit messages (`8b85515`, `9d25da7`, `17b17fc`, `5dcb6be`) and the Go test comments. Item 2 is answered from those alone. No pull request title or description was handed over, so the pull-request reading is not done. There is no earlier report.

**Skills loaded.** `final-review`, `test-authoring` and `english-developer-style` from the given directory. `godoc-authoring`, `change-description-authoring`, `root-cause-fix` and `apm-authoring` are not installed. The items that would use them file only what their own text states.

**Drift script.** `comment-drift.py 58316ca HEAD` and `--history` both printed nothing. They parse JVM sources only. The doc comments of `pipstub/main.go` and the comments in the chart, Makefile and docs were read by hand.

**What I ran.**
- `go test ./pipstub/` passes.
- `helm lint` and `helm template` pass for both values files. I used a scratch copy of the chart with the realm files copied straight from the repository, because Docker can't run `make test-stand-files` here.
- A default render of the chart produces no objects, so every part is off by default.
- The jq merge step works on a sample user file.
- `make -n` shows the `--timeout` values.

## Item 1: Comments consistent with the code and with each other

I found no false sentence in the doc comments I read.
- The package and `defaultRoute` comments of `main.go` match the code.
- The `RequestURI` field comment is true.
- The chart helper comments match the rendered security contexts: five containers read-only, Keycloak writable.
- The "helm test deletes the previous Job" comment matches the hook-delete-policy.

Terms: "transfer image" is defined once in the Dockerfile and again in the chart README. "Default route" is defined once in the package comment. I found no coinage.

- **Taste:** the base and the rest of the change call the thing "harness", while the new chart README and values call it "test stand". Picking one would save a reader a search. Declining it leaves nothing false.
- **Taste:** the comments above the three new Go tests (`main_test.go:219`, `:253`, `:269`) retell the test names and rows. `test-authoring` §7 asks for no comment unless it answers a question the name leaves open.
- **Taste:** `defaultRoute` says it answers a path "that has no route of its own". The code also uses it for a route with an empty `Responses`, which the commit and a test claim. Adding "or whose route has no responses" would make the comment match.

## Item 2: Claimed cases covered

| Claimed case | Test or run |
| --- | --- |
| An unrouted path gets the default answer | `DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` |
| A routed path keeps its own answer | `.../a routed path keeps its own answer` |
| A route with no responses falls through to the default route | `.../a routed path with no responses gets the default answer` |
| No default route gives 404 (pip-mock and entitlements-mock "behave as they did") | `.../an unrouted path without a default route is 404` |
| An empty default route gives 404 | `.../an unrouted path with an empty default route is 404` |
| The default route serves its sequence across paths | `DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` keeps the target as it arrived | `RecordsTheRequestTargetAsSent` |
| "/pip-stub/configure now takes the path `*`" | No test goes through `handleConfigure`. The tests write `routes[defaultRoute]` directly. |
| A route with no responses used to index at -1 | **Not covered** (finding 8) |
| Chart: every part off by default, realm change restarts Keycloak, pip-stub instances keyed by Service name, tenant map required, Secret, suite as a `test` hook | Only `helm lint` in CI, plus the kind runs |
| Restricted Pod Security Standard | No run in an enforcing namespace (finding 5) |
| The transfer image merges user files, none so far | No fixture and no run (finding 4) |
| `make e2e-suite` and `make parity-suite` wait `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` | `make -n e2e-suite E2E_SUITE_TIMEOUT=30m` shows `--timeout 30m`. Nothing in CI runs it. |

Commands the change tells someone to run:

| Command | Runner on the same configuration |
| --- | --- |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` (chart README) | `none`. The Makefile `run-suite` runs `helm test` with the same flags but streams `logs -f`. The README's published-image, no-kind configuration is not run anywhere. The "Helm 3.22.1 fails with `unable to get pod logs for parity-suite`" claim is not run by CI, which uses Helm v4.3.1 only. Locally I have Helm 4.3.0 and no cluster. |
| `make e2e-down` before the first run (README and troubleshooting row) | `none` |
| `helm … upgrade authz-test-stand … --reuse-values --set suite.env.RUNTIME_SUITE_RUN=… --set-string suite.env.FULL_RUNTIME_SUITE=false` (`docs/local-integration-tests.md`, "A subset") | `none` |

**Unclaimed hunks.**
- `parity-realm.json` gains 318 lines: the roles `ROLE_MT_READER` and `ROLE_MT_ADMIN`, the clients `parity-m2m-tenant-{a,b,unknown,empty}` and `parity-end-user-tenant-a`, and the users `parity-r29-scope`, `parity-r30-scope`, `mt-a` and `mt-a-admin`. The message of `8b85515` says only that "the parity realm gains a second tenant realm parity-mt-b".
- `test/svt/common/compose/docker-compose.yml` moves Keycloak from `26.0` to `26.3.5@sha256…`. No sentence claims it, and the SVT stack is not part of the kind harness.

## Item 3: Boundaries, partitions and the negative control

**Mechanism replaced.** The old `e2e-suite` and `parity-suite` applied the Job, ran `kubectl wait --for=condition=Ready pod` with a 3-minute timeout, streamed the log, then ran `kubectl wait --for=condition=Complete` with a 1-minute timeout. The new `run-suite` runs `helm test --timeout 15m` in the background and waits for it.
- The fault the old mechanism met most often is the one `docs/local-integration-tests.md` lists: "The Job Pod stays `Pending` or reports `ErrImageNeverPull`". The old target failed after 3 minutes with `timed out waiting for the condition`.
- The new target prints nothing useful while it waits. The poll loop is silent and `kubectl logs -f` fails at once. It then waits for helm. With `backoffLimit: 0` and a Pod that never starts, the Job never fails, so `wait $helm_pid` returns at about 15 minutes. That is five times later, and the output is Helm's, not the Pod's reason.
- No sentence in the change accepts this. See finding 1.

**Limits on the same work.**
- Helm waits `--timeout 15m` (`E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`, Makefile). The Job has `activeDeadlineSeconds: 900` (`values.yaml:78`). The suite process has `-test.timeout 600s` (`values.yaml` and `test/k8s/test-stand-values.yaml` `suite.args`).
- At the defaults the 600s limit fires first, which is right. The 15m Helm wait and the 900s deadline are equal. Helm's clock starts before the Job exists, so at the defaults Helm times out first, and the deadline's `DeadlineExceeded` never shows. See finding 2.
- Raising `suite.activeDeadlineSeconds` and `E2E_SUITE_TIMEOUT` together, as the Makefile comment says, still leaves `-test.timeout 600s` aborting the suite at 10 minutes. The commit's claim "let a suite outlast 15 minutes" holds only if the writer also raises `suite.args`.
- Findings 1 and 2 need a run or a derived value.

**State left by an earlier version.** The Helm-adoption failure of ConfigMap `keycloak-realms` and Secret `authz-agent-client-credentials` is plausible, since the chart renders the same names. No run starts from a cluster that `kubectl apply` set up. The documented remedy `make e2e-down` is not shown run on that state, and the quoted error text is unchecked. See finding 6.

**A setting that now reaches another consumer.** `E2E_HELM_ARGS` now reaches the test-stand chart. `TAG` and `IMAGE_PULL_POLICY` are keys that `authz-agent` and `authz-policy-admin` also read (`deployment.yaml:153,154` and `:79,80`) and that this chart reads too (`pip-stub.yaml:40,41`, `suite.yaml:40,41`, `tenant-manager.yaml:34,35`). A value like `E2E_HELM_ARGS='--set TAG=1.4.0'`, meant for the agent, now makes the stubs ask for `local/pip-stub:1.4.0` and `local/authz-parity-suite:1.4.0`, which `e2e-images` never builds. The documented example `IMAGE_PULL_POLICY=Never` means the same everywhere. See finding 7.

**Bug-fix rule (pipstub).** The rule is that a request is answered from a route or the default, and a route with no responses never panics. The axes are: the route exists or not, it has responses or not, the default exists or not, and it has responses or not.
- Five of the eight combinations the table can express are present.
- The input that crashed on the base commit is a routed path with empty `Responses` and no default route. It is not tested. See finding 8.

**Dockerfile user-file merge.** The only fixture-free run is mine. See finding 4.

## Item 3a: Level, placement and the environment

- The Go tests are in-process, sit in `main_test.go` beside the existing pip-stub tests, and use the file's `resetState`. The new `serve` helper is shared by all three. Each case has its own name, so `t.Run` reports it alone. None.
- No test needs an optional service. The only environment-bound check is `helm lint` in CI, which now runs after `make test-stand-files` (`integration-tests.yaml:74`). That is correct, because the chart fails without the generated files.
- **Gap:** there is no render-level test (finding 4), and the kind runs have no enforcing namespace (finding 5).

## Item 4: Names by content

None. The Go case names are by content. The chart and Makefile have no ordinals.

## Item 5: The failure report

None. The Go tests use `t.Errorf` with the method, path, got and want. `TestHandlePIP_RecordsTheRequestTargetAsSent` prints all four operands in one message. The table cases have content names.

## Item 6: What the writer says it verified

No commit states a red run on the base commit or a mutation verdict. This covers the pipstub tests and the Helm adoption error text. The Helm 3 and Helm 4 `--logs` behavior is stated as fact with no run recorded. I did not run the suite to supply it.

## Item 7: Siblings of the change

- **Set grew:** `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are not in the `test/k8s/README.md` sentence "`KIND_CLUSTER`, `E2E_NAMESPACE`, `PARITY_NAMESPACE`, and `E2E_ARTIFACTS` override the defaults. `E2E_HELM_ARGS` … `E2E_BASE_URL` and `PARITY_AC_BASE_URL`…". The commit edits that file for `e2e-down` but not this sentence. See finding 10.
- **Old behavior stated as current:** I searched HEAD for the removed manifest names and for old 404 and unrouted-path statements. The only hits are historic handover documents (`docs/handovers/done/…`, which are past records) and `check_resource_test.go`'s `configure` call, which is unaffected. None.
- **README "two images":** `README.md:66` was updated. `docker.cfg`, `docker-dev-config.json` and `docker-release.yaml` agree on the five images. None.
- **Helper callers:** `handlePIP` has one caller, the mux. The new `requestUri` JSON field is additive for the parity and testify readers of `/pip-stub/calls`. None.

## Item 8: Cases added at one site

`--history` listed no member, so no member had inputs tried. `handlePIP` has one change in the range, below the three-change screen. The other collected members: 0. None.

## Findings

| # | Finding | Label | Where | Item |
| --- | --- | --- | --- | --- |
| 1 | The replaced wait fails at 15 minutes instead of 3 on a Pod that never starts. | Substantive | `Makefile` `run-suite`; `docs/local-integration-tests.md` troubleshooting row | 3 |
| 2 | Three limits, one unnamed: the Helm wait equals the Job deadline, and `-test.timeout 600s` caps a suite whose other two are raised. | Substantive | `Makefile:51-52`, `values.yaml:78`, `suite.args`; commit `5dcb6be` | 3 |
| 3 | Unclaimed hunks: the `parity-realm.json` +318 lines and the SVT Keycloak bump. | Substantive | `test/k8s/parity/idp-seed/parity-realm.json`; `test/svt/common/compose/docker-compose.yml:3` | 2 |
| 4 | Chart claims and the user-file merge have only lint behind them. | Substantive | `.github/workflows/integration-tests.yaml:79-80`; `test/scripts/test-chart-render.sh`; `build/authz-agent-transfer/Dockerfile` | 2, 3a |
| 5 | The restricted Pod Security Standard is never run in an enforcing namespace. | Substantive | commit `17b17fc`; `_helpers.tpl` | 3 |
| 6 | The remedy and the Helm 3 and Helm 4 claims are shown by no run on the inherited state. | Substantive | `test/k8s/README.md` Run section; chart `README.md` step 3 | 2, 3 |
| 7 | `E2E_HELM_ARGS` now also feeds the shared `TAG` and `IMAGE_PULL_POLICY` keys. | Substantive | `Makefile` `E2E_HELM_ARGS`; `pip-stub.yaml:40` | 3 |
| 8 | The input that panicked on the base commit, an empty route with no default, is untested. `configure` with `*` is also untested. | Substantive | `main_test.go:228-240` | 2, 3 |
| 9 | The "A subset" `helm upgrade --reuse-values` command is run by nothing. | Substantive | `docs/local-integration-tests.md` | 2 |
| 10 | The new `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are missing from the override sentence. | Substantive | `test/k8s/README.md:66-72` | 7 |
| 11 | No red run or mutation evidence is stated. | Substantive | commit `9d25da7` | 6 |
| 12 | "Harness" and "test stand" name one thing. | Taste | chart `README.md`, `Makefile` | 1 |
| 13 | The new Go test comments retell the names. | Taste | `main_test.go:219,253,269` | 1 |
| 14 | The `defaultRoute` comment omits the empty-`Responses` fall-through. | Taste | `main.go:122` | 1 |

## Requests behind the substantive findings

1. Run `make e2e-suite` with `IMAGE_PULL_POLICY=Never` and no image loaded, and record the duration and output. Add a deadline at the old 3 minutes for the Pod reaching Running, for example `kubectl wait --for=condition=Ready` before the stream. Or write in the commit that the later failure is accepted.
2. Name the third limit. Either derive `-test.timeout` from `suite.activeDeadlineSeconds`, or document the three together. Make the Helm wait longer than the Job deadline, so the deadline fires first and reports itself.
3. Move the two hunks to their own changes, or add a sentence that claims each with the run that checks it.
4. Add `helm template` assertions to `test/scripts/test-chart-render.sh`. They should cover: nothing rendered by default, the `checksum/realms` annotation changing with a realm file, the `helm.sh/hook: test` annotation, `tenantManager.tenants` required, and a security context on every Pod and container. Add one fixture user file under `testdata/realm/`, or a build-time check, so the merge and the duplicate failure run once.
5. Label the harness namespaces `pod-security.kubernetes.io/enforce=restricted` for one run, or use `kubectl label --dry-run=server` on the rendered objects, and record the outcome.
6. Run `make e2e-down`, then `make e2e` from a cluster set up by the base commit's `make e2e`, and quote the error. Run `helm test --logs` against the Job on both Helm majors, or drop the Helm 3 clause.
7. Give the test stand its own `E2E_STAND_ARGS`, or run `E2E_HELM_ARGS='--set TAG=…'` and show the result.
8. Add the table case `{"a route with no responses and no default route is 404", "/routed", []pipResponse{}, nil, 404, …}`, and one case that sends `*` through `handleConfigure`.
9. Run the subset command once, or replace it with a `make` variable such as `E2E_SUITE_RUN`.
10. Add the two variables to that sentence.
11. State the red run on the base commit for the three new Go tests, or a mutation verdict.

**Checks I could not do.** The kind e2e and parity runs, `make test-stand-files` (it needs Docker), `helm test`, a restricted-PSS namespace, and Helm 3. No cluster was available, and I ran no `gh`, browser or `curl`.
