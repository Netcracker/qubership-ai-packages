# Final review: `58316ca..HEAD` (three commits)

**Inputs.** There was no task statement, so the claimed cases come from the three commit messages: `8b85515`, `9d25da7` and `17b17fc`. They also come from the class comments and the docs the change edits.

**Drift script.** I ran `comment-drift.py 58316ca HEAD` and it printed nothing. It parses only Java, Kotlin, Groovy and Scala, and this change is Go, YAML, Helm templates, Makefile, Dockerfile and Markdown. I read the changed Go comments directly (`pipstub/main.go`, `testify/helpers.go`). The configuration and docs parts are filled through the §2a analogues, stated under each item.

**Checks I ran.** `go test` in `test/integration/pipstub` passes. `helm lint` and `helm template` pass for both harness value files. I rendered from a copy of the chart in the scratchpad, with `files/` rebuilt by hand because the harness target needs Docker. The render shows these:
- Five containers have `readOnlyRootFilesystem: true`. Keycloak has `false`.
- All 5 Pods carry `runAsNonRoot` and `RuntimeDefault` seccomp.
- The `/tmp` emptyDir and the `app.kubernetes.io/*` and `helm.sh/chart` labels are present.
- A `--set suite.env.RUNTIME_SUITE_RUN=…` override reaches the Job, which is what the documented subset command relies on.

I ran no cluster, Docker build or `make` target.

## Item 1: Comments consistent with the code and with each other

Analogue used: statements one changed file makes about another file or the repository, plus the Go comments.

**Finding 1 (substantive).** `docs/local-integration-tests.md`, the `e2e-harness` row, says the target installs the chart with "the suite Job" and "waits until they are Ready". The Job is a `helm test` hook. `test/k8s/README.md` says "installing the stand does not start it", and the render shows `helm.sh/hook: test`. A reader would look for the Job after `make e2e-harness`. Remove "and the suite Job" from that row. The Makefile comment above `e2e-harness` also says the chart contains "the runtime suite Job, which e2e-suite runs"; that one is accurate.

**Finding 2 (taste).** `main_test.go` (`TestHandlePIP_DefaultRouteAnswersUnroutedPaths`) has a comment that retells the five row names. `test-authoring` §7 says the comment above a test should not restate the rows. I'd delete it, but either reading is fine.

Everything else checked is none:
- The `main.go` header comment, the `defaultRoute` comment, the `RequestURI` field comment and the `handlePIP` step 2 comment agree with the code.
- "No request path is `*`" holds, because Go answers `OPTIONS *` before the mux.
- The `LoadConfig` and `testify/Dockerfile` comments now point at `suite.env` and `suite.args` in `test/k8s/test-stand-values.yaml`, and both keys exist there.
- Section and count claims in the chart README, `test/k8s/README.md`, `REALM-DESCRIPTION.md` and the parity README match the files.
- No comment narrates the change outside the commit messages.
- No coined terms. "Default route" is defined once, in the `main.go` header, before other comments use it. "Transfer image", "test stand" and "suite Job" are used consistently.
- No inline comment restates what its callee does, and no unexplained cast or constant.

## Item 2: Claimed cases covered

**Claims of `9d25da7` (pip-stub)**

| Claim | Test |
| --- | --- |
| `*` answers an unrouted path | `DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` |
| A routed path keeps its own answer | `…/a routed path keeps its own answer` |
| No `*` route gives 404 as before | `…/an unrouted path without a default route is 404` |
| A route with no responses falls through to the default route | `…/a routed path with no responses gets the default answer` |
| A route with no responses falls through to 404 | **none** (see Finding 3) |
| The default route is served in sequence | `DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` keeps the request target as it arrived | `RecordsTheRequestTargetAsSent` |
| `/pip-stub/configure` accepts `*` | **none** (see Finding 4) |
| Rules and legacy routes come before the default route | **none** (see Finding 4) |

**Finding 3 (substantive), `main_test.go`.** The case from the commit message, "a route configured with no responses indexed its sequence at -1", is never run in its original form: a routed path with empty `Responses` and no default route. The `…empty default route is 404` row covers `*` being empty, not a normal route. Add a row with `routedResponses: []`, `defaultResponses: nil`, want 404. That is the rule's own symptom, and it takes no new test.

**Finding 4 (substantive), `main_test.go`.** The tests write `routes[defaultRoute]` directly. Nothing goes through `handleConfigure` with `{"path":"*"}`, which is the claimed entry point. Nothing shows that a matching rule still beats the default route, which the header comment states as the precedence. Request one test that PUTs `*` through `handleConfigure`, and one with a rule plus a `*` route where the rule wins.

**Claims of `8b85515` and `17b17fc` (chart and harness)**

| Claim | Covered by |
| --- | --- |
| The chart renders for both harnesses | CI `helm lint` of both value files, which this change adds (rendered here too) |
| Keycloak restarts when a realm file changes (`checksum/realms`) | **none** (see Finding 5) |
| The `profile.jq` fill-in (`R29LevelM2M`, and failing on duplicate users) | **none** (see Finding 6) |
| Every Pod is restricted-PSS compliant; Keycloak is the only writable root filesystem; `/tmp` emptyDir; labels | Only my render here. CI has `test-chart-render.sh` for the other charts, but nothing for the test stand, and no run in a namespace labeled `pod-security.kubernetes.io/enforce=restricted` (see Finding 5) |
| The release publishes pip-stub, parity-suite and transfer images | `.qubership/docker.cfg` and `docker-dev-config.json` list them. No build ran here |

**Finding 5 (substantive).** Two claims of the commits have no test or run:
- **Restricted PSS.** The claim is that the stand "starts in a namespace that enforces restricted". Request a render assertion for the test-stand chart in `test/scripts/test-chart-render.sh`: `runAsNonRoot`, seccomp, `allowPrivilegeEscalation: false`, dropped capabilities, and the read-only filesystem on every container but Keycloak. Better, add the `enforce=restricted` label to the harness namespace so the kind job exercises it.
- **Restart on a changed realm file.** Request a render check that the `checksum/realms` annotation differs when a realm file differs.

**Finding 6 (substantive).** `build/authz-agent-transfer/profile.jq` and the jq merge step (`.[0].users += …`, the two `jq -e` uniqueness checks) have no input. `testdata/realm/` holds only a README, and the commit says "none so far". The claimed outputs, such as `R29LevelM2M`, `parity-r29-level-m2m@example.test` and "the build fails if a user is declared twice", have never run. Request a fixture user file used by a check, either in the CI lint step or beside `profile.jq`: a user with no profile fields, one that declares them, and a duplicate that must fail. The `jq -e` expressions would also pass on an input they should reject if `.users` were missing, so the fixture matters.

**Commands the change tells someone to run**

| Command | Script or job that runs it |
| --- | --- |
| `make test-stand-files`, `e2e-harness`, `e2e-install`, `e2e-suite`, `parity-*` | CI jobs of `integration-tests.yaml` |
| `helm lint helm-templates/authz-test-stand -f …` | CI lint job |
| `helm upgrade … --reuse-values --set suite.env.RUNTIME_SUITE_RUN=… --set-string …FULL_RUNTIME_SUITE=false`, then `make e2e-suite` (docs) | none |
| `docker create … true`, `docker cp`, `helm upgrade --install ./charts/…`, `helm test … --logs` (chart README) | none |

For the two `none` rows:
- **Subset command.** The outcome depends on `helm upgrade` reusing the stored values and on `files/` being present. I rendered the `--set` form and the values reach the Job, but no run does the upgrade and `helm test`. Acceptable, but the doc names no helm version.
- **Transfer-image recipe.** It depends on the `FROM scratch` image having no command, which `docker create … true` supplies, and on `helm test --logs` existing in the supported helm versions. Nothing runs it.

Request a CI step that builds the transfer image and runs the recipe's steps against it, or an acknowledgement in the PR that this is untested.

**Finding 7 (substantive), the `kubectl wait --for=create` form in the `run-suite` macro.** `--for=create` needs kubectl 1.31 or newer. The prerequisites table in `docs/local-integration-tests.md` says only "`kubectl version --client`". CI is not at risk if it uses a current kubectl, but a local user with 1.30 gets `unrecognized condition`. The recipe then skips the log loop, because the `&&` chain is short-circuited, and the failure surfaces only as a missing log. Request a minimum kubectl version in the doc, or a form that works without it.

**Claims read the other way (hunks no sentence claims)**

**Finding 8 (substantive), `test/svt/common/compose/docker-compose.yml`.** The change moves the SVT Keycloak image from `26.0` to `26.3.5@sha256:…`. That is a version bump in a file the change otherwise doesn't touch, and no commit message claims it. The SVT stack is not run by this change's checks. Move it to its own change, or add a sentence claiming it with the SVT run that checks it.

**Finding 9 (taste).** `parity-realm.json` grew from 192 to 510 lines (tenant A and B clients and service accounts, `parity-r29-scope`, `parity-r30-scope`, `mt-a`, `mt-a-admin`). The commit message claims only "a second tenant realm, `parity-mt-b`". The idp-seed README now documents these, so the hunk looks intended, but the message should say the parity realm itself gained clients and users. I can't tell from the diff whether `parity` goldens depend on them.

## Item 3: Boundaries, partitions, and the negative control

Analogue used: partitions are the modes the change claims (e2e, parity, default-on or off parts, `*` or routed), and the control is what stays as before.

**Pip-stub partitions:** unrouted with and without a default route, routed with an empty route, an empty default route, sequence clamping, and a recorded `requestUri` with an encoded path are all present. The routed-empty-with-no-default partition is missing (Finding 3). The previously existing tests are the control for "pip-mock and entitlements-mock behave as before".

**Inherited state. Finding 10 (substantive).** The change replaces `kubectl apply` of loose manifests with a Helm release that reuses the same object names: the Deployments `keycloak`, `pip-stub`, `entitlements-mock`, `tenant-manager`, `pip-mock` and `idp`, their Services, the Secret `authz-agent-client-credentials`, the ConfigMaps `keycloak-realms`, `parity-realms` and `pip-mock-config`, and the ServiceAccount `runtime-suite`. On a kind cluster and namespace left by the previous version, `helm upgrade --install` refuses with "exists and cannot be imported into the current release". `make e2e-harness` is the documented re-run command. No test, run or doc names a remedy; `docs/local-integration-tests.md` says only to re-run `e2e-harness`. CI always starts clean. Request one of these:
- a run of `e2e-harness` on a namespace created by the previous commit's `e2e-harness`;
- a documented remedy, such as deleting the namespace, or adopting the objects with the `meta.helm.sh/release-name` annotations and the `app.kubernetes.io/managed-by: Helm` label, run on that state.

**Values users already pass.** `TAG` and `IMAGE_PULL_POLICY` are keys both the agent chart and the test-stand chart read, and `E2E_HELM_ARGS` now reaches both. Both consumers use them to mean the image tag and pull policy, so a value such as `--set IMAGE_PULL_POLICY=Never` means the same to both. The agent chart's other keys, such as `idp` and `suite`, don't appear in the stand's chart. None.

**Replaced mechanism (the suite step).**

| | Old (`kubectl apply`, `wait Ready` 3m, `logs -f`, `wait Complete` 1m) | New (`helm test --timeout 15m` in the background, `wait --for=create` 2m, then a poll of up to 180s, then `logs -f`) |
| --- | --- | --- |
| Most common fault: the suite image cannot start (`ErrImageNeverPull` after `e2e-images`, or `ImagePullBackOff`) | Fails after about 3m with `timed out waiting for the condition on pods/…` | The log poll gives up after about 3m, `logs -f` errors at once, and then `wait $helm_pid` blocks until `helm test` times out. That happens about 15m after it started or when `activeDeadlineSeconds: 900` runs out, whichever comes first. The output in between is nothing |

**Finding 11 (substantive), the `run-suite` macro in the Makefile.** A start fault now fails about 5 times later and prints less than before. No sentence in the change accepts it. Request that fault run on the new mechanism with its duration and output, and a bound on the whole wait at the old time to fail: for example `helm test --timeout 4m` for the pod to start, or stop the wait when the Pod has not started after 3m, and echo what Kubernetes reports.

**Other limits on the same work.**

| Limit | Set in |
| --- | --- |
| `-test.timeout 600s` | `suite.args` (documented) |
| `activeDeadlineSeconds: 900` | `suite.activeDeadlineSeconds` (documented) |
| `helm test --timeout 15m` | the Makefile (fixed, 900s) |
| CI job `timeout-minutes: 30` | the workflow |

**Finding 12 (substantive).** At the defaults `activeDeadlineSeconds` and the helm timeout are both 900s, and helm's clock starts before the Job exists. So the helm timeout, not the Job's deadline, fires first. Raise `suite.activeDeadlineSeconds` to 1200 (documented) and the fixed 15m in the Makefile still fires first, so the raised value has no effect. Request that the Makefile derive its timeout from `suite.activeDeadlineSeconds` plus a margin, or that the deadline be at least a minute below the helm timeout.

**Bug-fix rule (pip-stub).** The rule is that a request is answered from its route's responses, or 404 where there is none. The axes are an unrouted path, a routed path with no responses, and the default route being empty or absent. The remaining owed case is the one in Finding 3.

## Item 3a: Level, placement, and the environment

- **Level and placement.** The pip-stub tests are in-process, beside the existing `TestHandlePIP_*` tests, and reuse `resetState`. The new `serve` helper is the only one that builds a request, so there's no duplicated helper. The helm checks are config-level and sit in CI lint plus a render script that this change doesn't extend (Finding 5).
- **Placement note.** The e2e and parity suites exercise the stand with the real Keycloak, which an in-process test can't, so those runs are correctly at the CI level.
- **Skip policy.** Nothing skips.

## Item 4: Names by content, not by position

Analogue used: headings, cross-references and case names. None. The row names in the new Go test, such as `a routed path keeps its own answer`, name content. The chart and docs refer to files and keys by name. I found no `case 3`, `see below` or ordinal references. The Makefile comment "The stub first" predates this change.

## Item 5: The failure report

None.
- `t.Errorf("GET %s = %d %s, want %d %s", …)` prints the operands.
- `statuses of /a, /b, /a = %v, want %v` prints both.
- `requestUri %q, path %q, want %q and %q` prints all four.
- Cases are named by content, not by index.
- There are no bare boolean assertions.
- One check compares two fields in one `if`. A failure prints both pairs, so the report stays readable.

## Item 6: What the writer says it verified

Neither the commits nor the report carry a red run on the base commit or a mutation verdict. For the pip-stub tests, a red run on `9d25da7^` would show the 404 and the `-1` index. For the chart there is no negative evidence at all: the claimed restricted-PSS behavior has no failing example. I did not run the base commit, per the form.

## Item 7: Siblings of the change

- **`handlePIP` and route lookup.** The key `key` replaces `r.URL.Path` in `counters[…]` at both uses; there is no other reader of `counters` (`git grep -n counters`).
- **Set members.** The new members are the three release images and the new chart. Lists that name the other members:
  - `.github/docker-dev-config.json`, `.qubership/docker.cfg`, `README.md` and the release workflow header all name them.
  - `E2E_LOCAL_DEPLOYMENTS` and `PARITY_LOCAL_DEPLOYMENTS` keep names that still match the chart's Deployments.
- **Old counts.** The prose that counted the images as "the two" is updated (`both images` becomes `every image`). `docker-release.yaml` still says "both" nowhere. Remaining "both" hits in the tree concern the two realms, not the images.
- **Removed files.** `git grep` finds no reference left to any deleted manifest (`keycloak.yaml`, `runtime-suite-job.yaml`, `m2m-credentials` and the rest), apart from the `Makefile` comment changes already made.
- **The same symptom on other paths.** `compose` SVT has a Keycloak of its own (Finding 8). The `docker-compose` parity stack isn't touched.
- **Remedy rows.** The docs' troubleshooting for the Keycloak-restart case names both the agent and Keycloak steps, as before.

## Added instructions

The change adds no skill or instruction file. The §2a table does not apply.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `e2e-harness` row says the chart installs the suite Job, which is a `helm test` hook | Substantive | `docs/local-integration-tests.md` (the `e2e-harness` row) | 1 |
| Comment above the default-route test restates its rows | Taste | `test/integration/pipstub/main_test.go` (above `TestHandlePIP_DefaultRouteAnswersUnroutedPaths`) | 1 |
| The routed-path-with-no-responses and no-default-route case is missing | Substantive | `test/integration/pipstub/main_test.go` (table of `DefaultRouteAnswersUnroutedPaths`) | 2 |
| No test through `handleConfigure` with `*`, and none that a rule beats the default route | Substantive | `test/integration/pipstub/main.go:385` | 2 |
| No test or run for restricted PSS or the `checksum/realms` restart | Substantive | `helm-templates/authz-test-stand/templates/_helpers.tpl`, `idp.yaml`, `test/scripts/test-chart-render.sh` | 2 |
| `profile.jq` and the jq merge and uniqueness steps have no input and no check | Substantive | `build/authz-agent-transfer/profile.jq`, `Dockerfile` | 2 |
| `kubectl wait --for=create` needs kubectl 1.31 or newer, and no minimum is documented | Substantive | `Makefile` (`run-suite`), `docs/local-integration-tests.md` | 2 |
| SVT Keycloak bump from 26.0 to 26.3.5 is unclaimed | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| `parity-realm.json` gained clients and users beyond the claimed second tenant realm | Taste | `test/k8s/parity/idp-seed/parity-realm.json` | 2 |
| Re-running `e2e-harness` on a previous stand fails on objects not owned by Helm, and no remedy is documented | Substantive | `Makefile` (`e2e-harness`, `parity-harness`), `docs/local-integration-tests.md` | 3 |
| A suite Pod that cannot start now fails after about 15m with no output, versus about 3m before | Substantive | `Makefile` (`run-suite`) | 3 |
| `helm test --timeout 15m` fires before a raised `suite.activeDeadlineSeconds`, and is not below it at the defaults | Substantive | `Makefile` (`run-suite`), `helm-templates/authz-test-stand/values.yaml` (`suite`) | 3 |

Not done: no cluster, so the restricted-PSS admission and the Pod start were not observed. No Docker build ran, so `make test-stand-files` and the transfer image were not exercised. The drift script does not parse Go or YAML, so it listed nothing.
