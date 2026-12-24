# Final review: `58316ca..HEAD` (four commits)

**Inputs.** There was no separate task statement, so the claimed cases come from the four commit messages and the Go test comments. No pull request title or description was handed over, so the pull-request reading of item 2 is skipped. I loaded `english-developer-style` and `test-authoring` from the given skills directory. `change-description-authoring`, `godoc-authoring`, `root-cause-fix` and `apm-authoring` were not read: the first three are not needed for these findings, and `apm-authoring` applies only to a skill or an instruction file, which this change is not.

**Drift script.** `comment-drift.py 58316ca HEAD` and `--history` both printed nothing, because the script does not parse Go, Makefile, YAML or Markdown. Item 1 is therefore read by hand over `main.go`, `main_test.go`, `helpers.go`, the Makefile comments, and the chart and README text.

**Runs.** `gofmt -l` and `go vet` are clean, and `go test` for `test/integration/pipstub` passes. I copied the chart into scratch with generated `files/` and ran `helm lint` on both value files, which passed. `helm template` renders both stands, and the realm checksum annotation changes when a realm file changes. Local Helm is v4.3.0 and there is no cluster, so nothing that needs a cluster was run.

## Item 1: Comments consistent with the code and with each other

1. **The `e2e-harness` row of the step table in `docs/local-integration-tests.md` (about line 104) is false.** It says the target installs "the suite Job" and "waits until they are Ready". The Job is a `helm test` hook that `helm install` does not create, and `test/k8s/README.md` says so. Change the row to match the `test/k8s/README.md` row, which omits the Job. The Makefile comment above `e2e-harness` ("and the runtime suite Job, which e2e-suite runs") needs the same fix. If this is declined, a reader expects a Job object after the harness and looks for it in the wrong place. **Substantive.**
2. **The comment above `E2E_SUITE_TIMEOUT` and the Makefile `$(4)` comment omit a limit.** "A suite that runs longer raises this together with `suite.activeDeadlineSeconds`" names two limits, but the suite args also pass `-test.timeout 600s` (both `test-stand-values.yaml` files, and the chart default). The README line "keep that at least as long as `suite.activeDeadlineSeconds`" has the same gap. Covered under item 3, Limits, below. **Substantive.**
3. **`callRecord.RequestURI` comment (`main.go`, about line 74).** "so that a caller that encodes a value in the path differently from one that does not can be told apart" is a stacked relative with a dropped pronoun, which a reader has to parse twice (`english-developer-style` §4, table). Suggested rewrite: "The request target exactly as it arrived, before the path is decoded and the query is split off. A test can then check how a caller encoded a value in the path." **Substantive.**
4. **Terms the change coins: none.** `default route`, `defaultRoute` and `unrouted` are defined once, in the package comment of `main.go`. The Makefile `run-suite` comment defines `$(1)` to `$(4)`.
5. **Inline-comment and callee check: none.** The `main.go` comments give reasons specific to the call site. The "No request path is `*`" claim holds, because `ServeMux` answers `OPTIONS *` with 400 before the handler runs.
6. **Taste: `values.yaml` top comment.** The comment says `tenant-manager` takes "the release version" as its tag, but the release does not publish that image. This is true only for a stand that names its own repository, and the `tenantManager` block says so. Say "the tag you pass in `TAG`" instead, which removes the apparent contradiction.
7. **Taste: the `run-suite` comment does not say why the Makefile runs `delete job` before `helm test`.** The hook already has `before-hook-creation`. The Makefile delete keeps `wait --for=create` and `logs` from matching the previous run's Job. One sentence says this.

## Item 2: Claimed cases covered

| Claim (commit) | Test | Verdict |
| --- | --- | --- |
| A stub with `*` answers every unrouted path (3) | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths`, case "an unrouted path gets the default answer" | covered |
| A routed path keeps its own answer (3) | the same test, case "a routed path keeps its own answer" | covered |
| An unconfigured stub answers 404 as before (3) | the same test, case "an unrouted path without a default route is 404" | covered |
| A route with no responses falls through to the default route (3) | the same test, case "a routed path with no responses gets the default answer" | covered |
| A route with no responses falls through "or to 404" (3) | none | **finding** |
| A route with no responses "indexed its sequence at -1" (3) | none | **finding**, same gap |
| The default route is served in sequence (3) | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` | covered |
| The call record keeps the request target as sent (3) | `TestHandlePIP_RecordsTheRequestTargetAsSent` | covered |
| `/pip-stub/configure` takes the path `*` (3) | none; the tests write `routes[...]` directly and bypass `handleConfigure` | **finding** |
| Rules still come first, and `*` "never shadows a real route" (3, package comment) | none: no case has a matching rule and a default route | **finding** |
| `pip-mock` and `entitlements-mock` behave as before (3) | only the no-default-route case | partial; see the findings below |
| Every Pod runs non-root with RuntimeDefault seccomp; every container drops all capabilities and cannot escalate; every container but Keycloak has a read-only root; the suite Job has an emptyDir `/tmp` (2) | none: only `helm lint` runs on the chart, and `test-chart-render.sh` renders only the agent chart | **finding** |
| The stand can start in a namespace that enforces `restricted` (2) | none: no namespace label, no render assertion | same finding |
| `app.kubernetes.io` labels and `helm.sh/chart` on every object; selectors keep `app` (2) | none | same finding |
| `make e2e-suite` and `make parity-suite` wait as long as `*_SUITE_TIMEOUT` says (4) | none; no run | see item 3, Limits |
| `helm test --logs` prints nothing under Helm 4.3.1 and fails under Helm 3.22.1 with `unable to get pod logs for parity-suite` (4) | none | unverified here (local Helm is 4.3.0, no cluster); needs a run |
| `kubectl logs job/<suite.name>` after `helm test` reads the log (4) | the Makefile `run-suite` runs `kubectl logs` on the same Job | covered |
| `make e2e-down` once clears `exists and cannot be imported into the current release: invalid ownership metadata` (4) | none | **finding**, see item 3 |
| Realm and stub files are generated by the `chart-files` stage; the parity realm merges user files, none so far (1) | the `jq -e` uniqueness checks run at build time; CI lint renders the chart | covered for the generation, but `testdata/realm/` is empty, so the `profile.jq` fill-in is unexercised |
| The parity realm gains a second tenant realm, `parity-mt-b` (1) | the parity job imports it at startup; nothing reads it in this range | partial, see below |
| The release publishes three more images (1) | `.qubership/docker.cfg` and `docker-dev-config.json` agree | covered; no run |

Findings from the table:

- **Default-route cases.**
  - **Gap.** The commit claims "falls through to the default route, or to 404", but only the "falls through to the default route" half is tested. There is no case for a routed path with an empty response list and no default route. That is the exact input where the old code indexed `-1`. Add `{"a routed path with no responses and no default route is 404", "/routed", []pipResponse{}, nil, 404, ...}`.
  - **Configure and rule precedence.** One test should `PUT` `[{"path":"*","responses":[...]}]` through `handleConfigure` and then request an unrouted path. One case should have a matching rule plus a default route and expect the rule's answer.
  - **If declined.** The next change to `handlePIP` can break the empty-responses path, or the `PUT *` path, with no test failing. **Substantive.**
- **PSS claims.** Add render assertions to `test/scripts/test-chart-render.sh` that run `helm template` on both value files and check `runAsNonRoot`, `seccompProfile`, `allowPrivilegeEscalation: false`, `drop: [ALL]`, `readOnlyRootFilesystem` (false only for Keycloak), and the labels. That is an in-process, offline test (item 3a). A stronger check labels the kind namespace `pod-security.kubernetes.io/enforce=restricted` in `e2e-harness`. If declined, the headline claim of commit 2 has no failing test. **Substantive.**
- **`parity-mt-b` realm and the new `ROLE_MT_*` roles.** The realm descriptions name tenant cases (`TestTenantScopedDecisions`) that are not in this range, and commit 1 claims the realm. Name the test that uses it, or say in the message that the cases follow, as commit 3 does for the stub. **Taste**, since the import is exercised by the parity job.

**Command lines the change tells someone to run.**

| Command | Where | Runner | Verdict |
| --- | --- | --- | --- |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` | chart README, step 3 | `run-suite` in the Makefile; the CI jobs `e2e` and `parity` call it | covered, but the outcome depends on a Job-hook log under Helm 3, which CI does not run |
| `make e2e-down` once, then `make e2e` | `test/k8s/README.md`, docs troubleshooting row | none | see item 3 |
| `helm ... upgrade authz-test-stand helm-templates/authz-test-stand --reuse-values --set suite.env.RUNTIME_SUITE_RUN='^TestRuntimeSuite$/^TestCheckResource$' --set-string suite.env.FULL_RUNTIME_SUITE=false` | `docs/local-integration-tests.md`, "A subset" | none | **finding** |
| `make test-stand-files`, `make e2e-suite`, `make parity-suite` | docs, READMEs | CI | covered |

The "A subset" command rests on how `--reuse-values` merges the nested `suite.env` map and on a required `files/` directory that must exist at upgrade time. Both are properties of this chart's configuration. Nothing in CI runs the form, and I could not show the outcome for every Helm version the change supports. Request: run it once on kind, under Helm 4.3.1 (the CI pin), and put the result in the commit. If declined, the documented subset run may silently reset `suite.env`. **Substantive.**

**Claims read the other way (hunks no sentence claims):**
- The `.github/workflows/integration-tests.yaml` step "Generate the test-stand files" and the two new lint lines are tests of the claimed chart, so they are claimed with it.
- I found no unclaimed behavior hunks. The `testify/Dockerfile` and `helpers.go` comment edits are comment-only.

## Item 3: Boundaries, partitions, and the negative control

- **Default route.** The cases give partitions: unrouted with and without a default route, routed with its own answer, routed with no responses, and an empty default. The control (no default route) is present. Missing: a routed path with an empty response list and no default route (reported under item 2). The empty-string path and `"*"` as a literal request path are not partitions the specification names.
- **Pre-existing state.** Commit 4 names it: a cluster set up by the older `make e2e` holds `kubectl apply` objects that Helm will not adopt. The remedy is `make e2e-down` (`kind delete cluster`). No run starts from that state, so the remedy was not run on it. Run it once: apply the base commit's manifests on kind, run `make e2e-harness`, observe the ownership error, run `make e2e-down` and `make e2e`, and record the outcome. If declined, the error text and the remedy are unverified. **Substantive.**
- **Values users already pass.** `TAG` and `IMAGE_PULL_POLICY` are read by `authz-agent`, `authz-policy-admin` and now `authz-test-stand`. The documented example is `E2E_HELM_ARGS='--set IMAGE_PULL_POLICY=Never'`. The new consumer gets that value too, and both value files already set it to `Never`, so the example behaves the same. Commit 4's README text says `E2E_HELM_ARGS` now reaches the test stand. A value meant for the agent charts, such as `--set TAG=<released>`, reaches the stand and asks for `local/pip-stub:<released>`, which nothing builds, and `Never` then gives `ErrImageNeverPull`. Request: the stand takes its own tag key, for example `TEST_STAND_TAG`, or the README says `E2E_HELM_ARGS` must not set `TAG`. I found no user of `TAG` through `E2E_HELM_ARGS` in this repository, so the label is **taste**.
- **Replaced mechanism (the Job wait).** The old `e2e-suite` and `parity-suite` did `wait --for=condition=Ready pod --timeout=3m`, then `logs -f`, then `wait Complete --timeout=1m`. The troubleshooting table's most frequent fault is `ErrImageNeverPull`, where the Pod never becomes Ready, so the old target failed after 3 minutes with `timed out waiting for the condition`.
  The new `run-suite` runs `helm test --timeout 15m` in the background. `kubectl wait --for=create` waits up to 2 minutes. The log-polling loop runs up to 3 minutes (90 × 2 s, each `logs` call with no timeout of its own). `logs -f` then fails at once, and `wait $helm_pid` blocks until helm gives up. A Pod that cannot pull its image keeps the Job from completing, so helm waits until its `--timeout` (15 minutes) or the Job's `activeDeadlineSeconds` (900 seconds) runs out, whichever fires first. That is about 18 minutes against 3, printing a `logs` error followed by helm's timeout.
  No sentence in the change accepts the later failure. Request: bound the whole wait at 3 minutes or so for the "Pod never starts" fault, for example `kubectl wait --for=condition=PodScheduled`/Ready on the Job's Pod before streaming, or kill helm when the log loop gives up. Then run the `ErrImageNeverPull` fault and state the duration and output in the commit. **Substantive.**
- **Limits on the same work.**

  | Limit | Where it is set | Value |
  | --- | --- | --- |
  | `helm test --timeout` | `E2E_SUITE_TIMEOUT`, `PARITY_SUITE_TIMEOUT` | 15m (900 s) |
  | Job `activeDeadlineSeconds` | chart default | 900 s |
  | `-test.timeout` | suite args in both `test-stand-values.yaml` files and the chart default | 600 s |

  At the defaults the inner limit (`-test.timeout`, 600 s) fires first, which is right.
  - **Raising the Job deadline has no effect.** If someone raises `activeDeadlineSeconds` and `*_SUITE_TIMEOUT` to 30 minutes, as the Makefile comment instructs, the suite still dies at 600 seconds. The commit's stated defect, "a suite given a longer deadline in its values still failed after 15 minutes", is only moved: it now fails after 10 minutes unless the args are also changed.
  - **At equal values helm fires first.** Helm's timeout starts before the Job starts, so with the two at 900 s helm times out a little before the deadline, which does not match "no shorter than".
  - **Request.** Derive the three from one setting. For example, the chart sets `-test.timeout` from `suite.activeDeadlineSeconds` minus a margin, and the Makefile reads `suite.activeDeadlineSeconds` from the values instead of carrying a second variable. **Substantive.**

## Item 3a: Level, placement, and the environment

- **Pipstub tests.** The tests are in-process Go tests next to the existing ones and use `resetState`. The new `serve` helper is shared by the three tests.
- **Chart tests.** The change adds only `helm lint` and no render assertions, although `helm template` is offline and in-process. See item 2, PSS finding.
- **`kubectl wait --for=create` and kubectl versions.** The flag needs a recent kubectl (1.31 or later, from memory; I could not check it here). The prerequisites table in `docs/local-integration-tests.md` names no kubectl version, and an older client fails with an unrecognized condition. Taste: state the minimum kubectl version in the prerequisites.
- **Skips.** The new tests have no optional prerequisites.

## Item 4: Names by content, not by position

None. The test names and case ids say their content ("an unrouted path gets the default answer"). There are no ordinals.

## Item 5: The failure report

None. Each mismatch message prints the operands: method, path, got and want status and body for the table test; `got` and `want` for the sequence test; `requestUri` and `path` for the record test. Table cases carry string names, not indexes.

## Item 6: What the writer says it verified

No commit message states a red run on the base commit or a mutation result, so none is stated. The new pipstub tests cannot be shown red from the commits. The empty-response case at `-1` (the original defect) is the one most worth seeing fail on the base commit. The Helm and kind claims of commit 4 (Helm 4.3.1 and 3.22.1 output, the ownership error text) carry no run evidence either. I did not run the suite to supply it.

## Item 7: Siblings of the change

- **Image lists.** The root `README.md` text before the edited paragraph still says "CI builds both via `.github/docker-dev-config.json` and publishes them as `...agent` and `...policy-admin`". The file now lists five images, and the same README adds a sentence further down about the other three. The leading "both" now contradicts the file it names. Fix: "builds the images it lists" and drop the "both" line. **Substantive** (a sentence that counts the set as before). The `.agents/skills/qubership-actions-guide/docker.md` "two images" is an example in a skill, not a sibling.
- **Other places that name both services:** `.github/docker-dev-config.json`, `.qubership/docker.cfg` and the `docker-release.yaml` header agree. `components/authz-policy-admin/README.md` and `test/scripts/test-chart-render.sh` reference the image name only.
- **Deleted files.** `git grep` for the removed manifests (`runtime-suite-job.yaml`, `runtime-suite-rbac.yaml`, `keycloak.yaml`, the `parity/*.yaml` ones, `keycloak-realms`, `parity-realms`, `pip-mock-config`, `E2E_AUTHN`, `PARITY_SEED`) finds no remaining reference at HEAD.
- **Restart lists.** `E2E_LOCAL_DEPLOYMENTS` and `PARITY_LOCAL_DEPLOYMENTS` name the Deployments the chart creates (`pip-stub`, `entitlements-mock`, `tenant-manager`, `pip-mock`).
- **`make e2e-down` row.** The ownership-error note is in `test/k8s/README.md` and the docs troubleshooting table. `test/parity/README.md` lists `parity-harness` but carries no note, and its table row covers the parity namespace only. The troubleshooting row names both targets, so this is fine.

## Item 8: Cases added at one site

None. The drift script's `--history` printed nothing because it does not parse Go or Makefiles, so I used `git log` over the range instead. `handlePIP` and the `Makefile` each changed in at most 3 of the 4 commits, with unrelated reasons, and `handlePIP` itself changed once. No member has two or more commits that each add a case to one decision, so the screen stops them all. The default route is one change, not a list of instances.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `helm test` fails 18 minutes after an `ErrImageNeverPull`, where the old target failed in 3 | Substantive | Makefile `run-suite` (about lines 98-113), commit 1 | 3 |
| `helm test` timeout, `activeDeadlineSeconds` and `-test.timeout 600s` are three independent limits, and the Makefile comment names only two | Substantive | Makefile `E2E_SUITE_TIMEOUT`, both `test-stand-values.yaml`, chart README (commit 4) | 3 and 1 |
| No test for a routed path with no responses and no default route (404 and the original `-1`) | Substantive | `main_test.go`, commit 3 | 2 |
| No test that `/pip-stub/configure` accepts `*`, and none that a rule beats the default route | Substantive | `main_test.go`, commit 3 | 2 |
| No render or run test for the restricted Pod Security claims or the labels | Substantive | `test-chart-render.sh`, CI lint only (commit 2) | 2 and 3a |
| `make e2e-down` remedy for the ownership error was not run on inherited state | Substantive | commit 4, `test/k8s/README.md`, docs troubleshooting | 3 |
| The "A subset" `helm upgrade --reuse-values` form has no runner and no run | Substantive | `docs/local-integration-tests.md` (commit 1) | 2 |
| The `e2e-harness` docs row says the target installs the suite Job and waits for it | Substantive | `docs/local-integration-tests.md` step table; Makefile comment above `e2e-harness` | 1 |
| The `RequestURI` comment has a stacked relative clause | Substantive | `main.go` `callRecord` (about line 74) | 1 |
| README still says "CI builds both" for a five-image file | Substantive | `README.md` (about line 59) | 7 |
| No red run or mutation result stated for the new tests; Helm 3 and 4 output claims unrun | Substantive | commits 3 and 4 | 6 |
| `TAG` is shared with the agent charts, so `E2E_HELM_ARGS='--set TAG=…'` reaches the stand | Taste | Makefile `E2E_HELM_ARGS`, `values.yaml` | 3 |
| kubectl version for `wait --for=create` is not stated | Taste | docs prerequisites | 3a |
| `values.yaml` says the tenant-manager tag is "the release version" | Taste | `values.yaml` top comment | 1 |
| The `run-suite` comment does not say why the Makefile deletes the Job first | Taste | Makefile | 1 |
| `parity-mt-b` realm and `ROLE_MT_*` roles have no consumer in the range | Taste | commit 1 | 2 |

Not done: nothing could be run against a cluster. The Helm 3 and 4 `--logs` behavior, the ownership error, the Pod Security enforcement and the `ErrImageNeverPull` timing are all unverified in this environment, and each appears above as a request for a run rather than as an observed failure.
