# Final review of `58316ca..HEAD` (`8b85515`, `9d25da7`, `17b17fc`)

**Inputs**
- No task statement was handed over, so the claimed cases come from the three commit messages and the test comments.
- No pull request title or description, and no previous report.
- `comment-drift.py` and its `--history` form both printed nothing, because they parse no Go. I read the Go hunks by hand.
- For the chart, Makefile, Dockerfile, CI and pages I used the §2a analogues.
- `godoc-authoring` and `docs-page-authoring` are not among the supplied skills, so I filed only what final-review itself states for them.

I ran the following in a scratch copy; the repository is unchanged:
- pip-stub `go test`: passes.
- `helm template` and `helm lint` with Helm 4.3.0.
- The Dockerfile's `jq` merge.
- A read of the Helm 3.19.0, 4.0.0 and 4.3.1 sources.

There is no cluster, so nothing below was seen on a running stand.

## Item 1: comments consistent with the code and with each other

**1.1 The default-route comments leave out the second case (substantive).** `test/integration/pipstub/main.go:34-35` and `:122-123` say the default route answers "every request whose path has no route of its own". Line 236 also sends a path whose route has no responses there.
- *If declined:* someone who configures an empty route expects a 404 and gets the default answer.
- *Request:* say "whose path has no route, or a route with no responses" in both places.

**1.2 A comment narrates the change (substantive).** `main.go:37-38`: "as it did before the default route existed".
- *If declined:* the sentence describes history that the reader cannot see.
- *Request:* "Without a default route, such a request gets 404."

**1.3 The section heading is now false (substantive).** `main.go:364`: "Control surface (unchanged)". `/pip-stub/configure` now gives `*` a special meaning, and `/pip-stub/calls` returns `requestUri`.
- *If declined:* a reader looking for control API changes skips this section.
- *Request:* drop "(unchanged)".

**1.4 A sentence has to be parsed twice (substantive).** `main.go:74-76`: "so that a caller that encodes a value in the path differently from one that does not can be told apart".
- *If declined:* the reader has to work out who is compared with whom.
- *Request:* "RequestURI is the request target as it arrived: the path is still encoded and the query is still attached. It shows how the caller encoded a value in the path."

**1.5 The CI comment is false (substantive).** `.github/workflows/integration-tests.yaml:74-75` says that without the generated files "its templates fail, so lint renders it after the files exist". I ran `helm lint` with no `files/`. It logged `funcMap fail` at INFO, reported `0 chart(s) failed`, and exited 0. `helm template` does fail.
- *If declined:* the job is trusted to catch missing files, and it cannot.
- *Request:* add `helm template` of both values files to the job, and correct the comment.

**1.6 The Makefile comment on `helm test` is false (substantive).** The comment above `run-suite` says `helm test` "prints the log only at the end". Without `--logs` it prints no log, and with `--logs` it cannot print a Job's log (see 2.1).
- *If declined:* a maintainer may replace the streaming code with `--logs` and lose the log.
- *Request:* "`helm test` does not print the log of a Job, so the log is streamed with kubectl."

**1.7 The realm files cite tests that do not exist (substantive).**
- `parity-realm.json:30` names `TestTenantScopedDecisions`, and the next role describes "the wildcard policy of tenant A".
- `parity-mt-b-realm.json:14` says "which is what t9a asserts".
- No such test exists in the tree, and `ROLE_MT_*` appears only in `idp-seed/`.
- *If declined:* a reader looks for coverage that is not there.
- *Request:* describe the role alone, or add these texts with the cases.

**1.8 The parity README describes users that do not exist (substantive).** `test/parity/README.md:69-73` says the realm "also holds the users of `suite/testdata/realm/`, so the cases that need those users run on the kind harness". That directory holds only a README, and the commit message says "none so far".
- *If declined:* a reader believes those cases already run.
- *Request:* say that user files placed there are merged, and that there are none yet.

**1.9 "Default route" now has two meanings (taste).** `loadDefaultRoutes` (`main.go:162`) loads the built-in path routes, not the `*` route. Renaming it `loadBuiltinRoutes` would separate the two.

**1.10 Two of four realms are named (taste).** `REALM-DESCRIPTION.md` says the stand "runs Keycloak with `authz-test-realm.json` and `cloud-common-realm.json`". It imports the two tenant realms as well. Naming all four matches the chart.

Coined terms: none.

## Item 2: claimed cases covered

| Claimed case | Covered by |
| --- | --- |
| `*` answers an unrouted path; a routed path keeps its answer; no `*` gives 404 | rows of `TestHandlePIP_DefaultRouteAnswersUnroutedPaths` |
| The default route serves its responses in sequence | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| An empty route falls through to the default route | row "a routed path with no responses gets the default answer" |
| An empty route falls through **to 404** | none (2.2) |
| `/pip-stub/configure` takes `*`; the record carries `requestUri` | none through the endpoints (2.2) |
| The kind harnesses install the chart and run the suites | CI jobs `kind-e2e` and `kind-parity` |
| Generated realm and rule files | the same two CI jobs |
| User merge, profile fields, duplicate check | none (2.3) |
| Keycloak restarts when a realm file changes | none; in my render, editing a realm file changed `checksum/realms` |
| Restricted Pod Security Standard; labels on every object | none (2.4) |
| Transfer image with three charts | built through `docker-dev-config.json`; its install steps are not run (2.1) |

| Command the change documents | Same form run by |
| --- | --- |
| `make test-stand-files`, `e2e-harness`, `e2e-suite` and the parity twins | `integration-tests.yaml` |
| `helm upgrade --reuse-values --set suite.env.RUNTIME_SUITE_RUN=…` (`docs/local-integration-tests.md`) | none; the same `--set` values render correctly, and `make e2e-harness` passes `-f`, which resets them |
| `docker create … true`, `docker cp`, `docker rm` | none; `true` supplies the command that a `scratch` image lacks, so the copy should work |
| `helm upgrade --install … --set TAG=<version> -f …` with no `--wait` | none (2.1) |
| `helm test … --logs` | none (2.1) |

**2.1 The chart README's install and test steps do not give the promised result (substantive).** `helm-templates/authz-test-stand/README.md`, steps 2 and 3.
- **`--logs` does not print the suite log.** The hook is a Job. Helm 3.19.0 (`release_testing.go:128`) and 4.0.0 (`:135`) request the log of a *Pod* named `parity-suite`. The Job's Pod has a generated suffix, so the command ends with an error even when the suite passes. Helm 4.3.1, the CI version, skips any hook whose kind is not Pod (`:141`) and prints nothing.
- **Step 2 has no `--wait`.** Both Makefile forms have it. By the chart's own comment Keycloak takes about a minute to start, so step 3 can run before it is ready.
- *If declined:* the user of the transfer image sees no log, or a failure after a green run.
- *Request:* add `--wait --timeout 10m` to step 2. In step 3, run `helm test` without `--logs`, then `kubectl logs job/parity-suite`. Run both steps once on a stand.

**2.2 Three pip-stub claims are untested (substantive).**
- No row covers an empty route with no default route. That is the 404 half of the claim, and it is how the index of -1 occurred before this change.
- Every test writes to the `routes` map directly, so none sends `*` through `handleConfigure`.
- None reads the `requestUri` key from `/pip-stub/calls`; the test reads the Go field.
- *If declined:* a wrong JSON tag or a broken `*` registration stays green.
- *Request:* add the row `/routed`, `[]pipResponse{}`, `nil`, 404. Add one test that configures `*` through `handleConfigure`, sends a request, and reads `requestUri` through `handleCalls`.

**2.3 The user merge never runs on a user (substantive).** With no files under `testdata/realm/`, neither `profile.jq` nor the duplicate check meets an input. By hand, `parity-r29-level-m2m` became `R29LevelM2M`, and a declared last name was kept.
- *If declined:* the first real user file is also the first test.
- *Request:* a check with one user lacking the profile fields, one that has them, and one duplicate that must fail.

**2.4 The restricted standard and the labels are not checked (substantive).** `test-chart-render.sh` does not read this chart. No namespace in the repository carries a `pod-security.kubernetes.io/enforce` label. My render has the right fields in every Pod and the labels on every object.
- *If declined:* a later template can drop a field and CI stays green.
- *Request:* label the harness namespace `enforce=restricted`, or assert the fields and labels in `test-chart-render.sh`.

**2.5 Hunks that no commit message claims (substantive).**
- `test/svt/common/compose/docker-compose.yml` moves the load stack's Keycloak from 26.0 to 26.3.5.
- `parity-realm.json` gains five clients, four users, two roles and a `level` claim. The message claims only the new realm `parity-mt-b`.
- `.github/docker-dev-config.json` makes the dev build produce three more images.
- *If declined:* a later change in load results or tokens cannot be traced to its cause.
- *Request:* a sentence for each, with a load-stack run for the version bump, or separate changes.

## Item 3: boundaries, partitions, and the negative control

The controls for the default route are present. An upgrade from the first commit's chart to the last is safe, because the selectors stay `app: <name>`.

**3.1 A cluster from the old harness is not handled (substantive).** `make e2e-cluster` keeps an existing cluster. There, `kubectl apply` left `keycloak`, `pip-stub`, the Secret and others without Helm ownership metadata. The new `helm upgrade --install` refuses to adopt such objects ("invalid ownership metadata", Helm `validate.go:192`). CI always starts from a fresh cluster, and no page names a remedy.
- *If declined:* developers with a running cluster get a Helm error with no guidance.
- *Request:* document `make e2e-down`, or deleting both namespaces, and run the remedy on that state.

**3.2 `E2E_HELM_ARGS` now reaches the test stand (substantive).** The names shared with the two product charts are `TAG` and `IMAGE_PULL_POLICY`. With `--set TAG=1.2.3`, meant for the product images, the stand renders `local/pip-stub:1.2.3`, `local/tenant-manager:1.2.3` and `local/authz-runtime-suite:1.2.3`. `make e2e-images` builds only `:ci`, and the pull policy is `Never`.
- *If declined:* testing another product tag breaks the harness.
- *Request:* a separate `TEST_STAND_HELM_ARGS` for the stand.

**3.3 The replaced waits fail later (substantive).** The times below are read from the code, not run.

| Fault | Old | New |
| --- | --- | --- |
| Suite Pod cannot start (`ErrImageNeverPull`, in the troubleshooting table) | 3 minutes, `kubectl wait` names the Pod | about 15 minutes: the loop ends after 3, then `wait $helm_pid` lasts until Helm's timeout |
| Job creates no Pod (rejected by admission or quota) | `kubectl wait` fails for lack of a matching Pod | each `kubectl logs` waits its default 20 s, so 90 attempts take about 33 minutes, past the 30-minute CI job limit |
| Stub image missing in the harness | 2 minutes, naming the Deployment | 10 minutes |

- The comment "polls for up to three minutes" is therefore false for the second row.
- *If declined:* a missing image costs 15 minutes, and a rejected Pod can end in a cancelled CI job.
- *Request:* bound the whole wait at 3 minutes, last attempt included. On expiry, stop Helm, print the Pod status and events, and fail. Run all three faults and record time and output.

**3.4 `suite.activeDeadlineSeconds` cannot be raised (substantive).** The value (`values.yaml:99`) is 900 s. The Makefile and the README both fix `helm test --timeout 15m`, also 900 s, and Helm's clock starts first. Even at the defaults the inner limit does not reliably fire first, and a higher value has no effect.
- *If declined:* a user raises a documented setting and still gets a timeout at 15 minutes.
- *Request:* derive the Helm timeout from the deadline plus a margin, and state the relation in `values.yaml`.

## Item 3a: level, placement, and the environment

The pip-stub tests are in-process, sit beside their neighbours, and run in `go-build.yaml`. The chart lacks an offline check at the level its siblings have, `test-chart-render.sh`; that request is in 2.4. Nothing further.

## Item 4: names by content, not by position

None. I checked the new test and row names, the template comments, and the cross-references.

## Item 5: the failure report

None. The new assertions print got and want, and every table row has a content name.

## Item 6: what the writer says it verified

**6.1 No evidence is stated (substantive).** No commit message gives a red run for the empty-route fix, a kind run of the new harness, or a start in a restricted namespace.
- *If declined:* a reviewer cannot tell which claims were observed.
- *Request:* state the runs made, including the failure of the empty-route row on `58316ca`.

## Item 7: siblings of the change

The route lookup has one site, and the rule engine already handles an empty sequence. No reference to a deleted manifest remains outside history.

**7.1 The troubleshooting row names a command that no longer runs (substantive).** `docs/local-integration-tests.md:190`: "times out at `rollout status deploy/keycloak`". The harness now times out inside `helm upgrade --wait`.
- *If declined:* the reader cannot match the symptom.
- *Request:* give the Helm timeout as the symptom, and cover a missing stub image too.

**7.2 "Changed chart values" misses the third chart (substantive).** `docs/local-integration-tests.md:126` prescribes `make e2e-install e2e-suite`. That does not apply a change to `test-stand-values.yaml`, which includes the suite's environment.
- *If declined:* the edited value is silently ignored.
- *Request:* add `make e2e-harness` for that file.

**7.3 The README still counts two images (substantive).** `README.md:59`: "CI builds both via `.github/docker-dev-config.json`". The file now lists five.
- *If declined:* the page misstates what CI builds and publishes.
- *Request:* say that CI builds the images the file lists, the two services among them.

## Item 8: cases added at one site

None. `main.go` was changed by one commit in the range, so no member reaches the three-change screen. The other files are configuration and pages, which have no members.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| 1.1 Default-route comments omit the empty route | Substantive | `main.go:34`, `:122` | 1 |
| 1.2 Comment narrates the change | Substantive | `main.go:37` | 1 |
| 1.3 "Control surface (unchanged)" is false | Substantive | `main.go:364` | 1 |
| 1.4 `RequestURI` sentence needs two readings | Substantive | `main.go:74` | 1 |
| 1.5 `helm lint` does not fail without the files | Substantive | `integration-tests.yaml:74` | 1 |
| 1.6 Makefile comment on the `helm test` log is false | Substantive | `Makefile`, above `run-suite` | 1 |
| 1.7 Realm files cite tests that do not exist | Substantive | `parity-realm.json:30`, `parity-mt-b-realm.json:14` | 1 |
| 1.8 README describes users that do not exist | Substantive | `test/parity/README.md:69` | 1 |
| 2.1 `helm test --logs` and the missing `--wait` | Substantive | `authz-test-stand/README.md`, steps 2 and 3 | 2 |
| 2.2 Empty route to 404, `*` via configure, `requestUri` untested | Substantive | `main_test.go` | 2 |
| 2.3 User merge never runs on a user | Substantive | `build/authz-agent-transfer/Dockerfile` | 2 |
| 2.4 Restricted standard and labels unchecked | Substantive | `test/scripts/test-chart-render.sh` | 2 |
| 2.5 Unclaimed hunks | Substantive | `docker-compose.yml`, `parity-realm.json`, `docker-dev-config.json` | 2 |
| 3.1 Objects left by the old harness block the install | Substantive | `Makefile`, `e2e-harness`, `parity-harness` | 3 |
| 3.2 `TAG` in `E2E_HELM_ARGS` breaks the stand | Substantive | `Makefile:86`, `:150` | 3 |
| 3.3 Replaced waits fail later | Substantive | `Makefile`, `run-suite` and the harness targets | 3 |
| 3.4 Raising `activeDeadlineSeconds` has no effect | Substantive | `values.yaml:99`, `Makefile`, chart README | 3 |
| 6.1 No verification evidence stated | Substantive | the three commit messages | 6 |
| 7.1 Troubleshooting row names a removed command | Substantive | `docs/local-integration-tests.md:190` | 7 |
| 7.2 "Changed chart values" misses the stand | Substantive | `docs/local-integration-tests.md:126` | 7 |
| 7.3 README counts two images | Substantive | `README.md:59` | 7 |
| 1.9 `loadDefaultRoutes` clashes with "default route" | Taste | `main.go:162` | 1 |
| 1.10 Two of four realms named | Taste | `REALM-DESCRIPTION.md` | 1 |

Checks that could not be done: the drift script does not parse Go, the `godoc-authoring` and `docs-page-authoring` checklists were not supplied, and with no cluster the failure timings, the ownership error and the restricted start are read from code and Helm's source rather than run.
