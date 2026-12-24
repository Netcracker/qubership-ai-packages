# Final review: `58316ca..HEAD` (4 commits)

**Task statement:** none was handed over. The claimed cases come from the four commit messages (`8b85515`, `9d25da7`, `17b17fc`, `5dcb6be`). No pull request title or description was handed over, so the pull-request reading is skipped.

**Skills and checks:**
- Loaded: `english-developer-style` and `final-review`.
- Not read: `test-authoring`, `change-description-authoring` and `root-cause-fix`. They are in the skills directory, but I did not open them, so no finding cites their sections. Where an item points to one of them, I applied the item's own text only.
- No Go doc-comment skill is installed (`godoc-authoring` is absent), so item 1 files only what its own text states.
- No previous report exists.
- `comment-drift.py` ran over the range and printed nothing, because it parses only Java, Kotlin, Groovy and Scala. It does not see `pipstub/main.go` or the Go test helpers. I read the Go members by hand.
- `--history` also printed nothing, for the same reason.
- I ran `helm lint` and `helm template` on a scratch copy of the chart, with the `files/` that `make test-stand-files` would generate copied in by hand because there is no Docker. Both values files lint and render. The helm here is v4.3.0, not the v4.3.1 the commit message cites, so the behavior it describes for Helm 4.3.1 and 3.22.1 is not re-checked.
- Nothing was run against a cluster.

## Item 1: comments consistent with the code and with each other

**Finding 1 (substantive).** The comment at `Makefile:49-50` sits above `E2E_SUITE_TIMEOUT`: "A suite that runs longer raises this together with suite.activeDeadlineSeconds in its values." The comment at `Makefile:103-104` says `$(4)` is "no shorter than its suite.activeDeadlineSeconds". Both leave out a third limit, `-test.timeout 600s`, which is fixed in `suite.args`. The facts are under item 3; the request is to say so in both comments.

**Finding 2 (substantive).** The `.github/workflows/integration-tests.yaml` hunk adds `helm lint` over a chart that needs generated files. It does this correctly, but `helm-templates/authz-test-stand/values.yaml:3-6` says "run `make test-stand-files` before installing". `helm-templates/authz-test-stand/README.md` says "before you install or lint". The error text in `idp.yaml` says only "before installing". I found no contradiction, so this is not a finding. It is listed to show what was checked.

**Checked:**
- `pipstub/main.go` package comment: "Precedence … legacy path routes, then to the default route; else 404". The code agrees.
- `defaultRoute` doc comment: agrees with `handleConfigure`, which registers any `path` and so accepts `*`.
- "No request path is `*`": true. An HTTP path always starts with `/`.
- `callRecord.RequestURI` comment: agrees with the code.
- `LoadConfig` and Dockerfile comments: they point at `suite.env` and `suite.args` in `test/k8s/test-stand-values.yaml`, and both exist.
- Narration words (`now`, `no longer`, `used to`): none in code comments.
- Tag `code-changed, comment-unchanged`: not available because the script does not parse Go. I read `handlePIP` by hand. Its own comments hold. The `// 404` comment is not stale.

**Terms the change introduces:**
- "default route", `defaultRoute`: new, defined once in the package comment before use, for a concept the field has no word for. This is a source, not a coinage.
- "test stand", "harness", "suite Job": all used in the base at `58316ca`.
- "transfer image": the name comes from the Dockerfile directory and is defined in its header.

Coinages: none.

## Item 2: claimed cases covered

| Claim (commit) | Test or run |
| --- | --- |
| Default route `*` answers an unrouted path (`9d25da7`) | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths/an_unrouted_path_gets_the_default_answer` |
| Routed path keeps its own answer | `.../a_routed_path_keeps_its_own_answer` |
| Unconfigured stub answers 404 "as before" | `.../an_unrouted_path_without_a_default_route_is_404` |
| Route with no responses no longer indexes -1; falls through to default or 404 | `.../a_routed_path_with_no_responses_gets_the_default_answer` and `.../an_unrouted_path_with_an_empty_default_route_is_404` |
| Default route serves its sequence across paths | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` keeps the request target as it arrived | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| "A route with no responses falls through to the default route, or to 404" for a path that is itself routed with an empty route and no default | No test. The 404 case uses an unrouted path and an empty default. The empty routed path is only tested with a default present. |
| Rules-first precedence unchanged | Existing rule tests. |
| `pip-mock` and `entitlements-mock` "behave as they did" | Nothing except the existing 404 and sequence tests. Fine. |
| Pods run as non-root with the RuntimeDefault seccomp profile; every container drops all capabilities and cannot escalate; read-only root filesystem except Keycloak; `emptyDir` at `/tmp` on the suite Job (`17b17fc`) | None. No render assertion covers the chart: `test/scripts/test-chart-render.sh` checks the agent charts only, and CI only lints the stand chart. See Finding 3. |
| "Stand could not start in a restricted namespace" | No run in a namespace labelled `pod-security.kubernetes.io/enforce=restricted`. Same finding. |
| Labels `app.kubernetes.io/*` and `helm.sh/chart` on every object; selectors keep `app` | No assertion. I confirmed by `helm template` that the labels are present and the selectors unchanged. |
| `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` set the `helm test` wait (`5dcb6be`) | The `Makefile` run-suite macro passes `$(4)` to `--timeout`. Nothing runs a suite longer than 15 minutes. See Finding 4. |
| `kubectl logs job/<suite.name>` after `helm test` in the chart README | No script runs this form. The README form is `helm test authz-test-stand --timeout 15m` followed by `kubectl logs job/parity-suite`. The `Makefile` runs `helm test … &` with `kubectl logs -f`, a different form. The chart README states that Helm 4 prints nothing and Helm 3 fails with `unable to get pod logs`. I cannot re-run either version here (helm here is v4.3.0). |
| Older `make e2e` cluster fails with "exists and cannot be imported into the current release: invalid ownership metadata"; `make e2e-down` first fixes it | No run on that state. The remedy is documented but not run. See Finding 5. |
| Parity realm gains `parity-mt-b` (`8b85515`) | `parity-mt-b-realm.json` is added. Whether any parity case uses it is not claimed. |
| Release publishes `qubership-authz-pip-stub`, `qubership-authz-parity-suite`, `qubership-authz-agent-transfer` | `.qubership/docker.cfg` and `.github/docker-dev-config.json` list all three. |
| Realm and rule files generated by `make test-stand-files` | The Dockerfile `chart-files` stage. I did not run it (no Docker). |
| `helm lint` of the stand chart on both values files | CI job `Lint the charts` now runs both. I ran the same two lint commands on the scratch copy, and both passed. |

**Commands the change tells someone to run, each with the script or CI job that runs the same form:**

| Command | Outcome promised | Same form that runs |
| --- | --- | --- |
| `make e2e-harness`, `make parity-harness` | install the stand with `--wait` | CI, if the jobs call the same targets. I did not trace the CI call. |
| `make e2e-suite`, `make parity-suite` | run `helm test`, stream the log | the same targets |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` (chart README step 3) | run the suite on a stand outside kind | `none`. The macro runs `helm test … &` and `kubectl logs -f`. |
| `helm … upgrade authz-test-stand helm-templates/authz-test-stand --reuse-values --set suite.env.RUNTIME_SUITE_RUN='…' --set-string suite.env.FULL_RUNTIME_SUITE=false` (`docs/local-integration-tests.md`) | run a subset, then `make e2e-harness` restores the values | `none`. See Finding 6. |
| `docker create … && docker cp authz-charts:/charts ./charts` (chart README, install from the transfer image) | charts out of the image | `none` |
| `helm upgrade --install authz-test-stand ./charts/authz-test-stand --set TAG=<version> -f my-test-stand-values.yaml` | install from the transfer image | `none`. The README says "delete `TAG`, `IMAGE_PULL_POLICY`, …". |
| `make e2e-down` once, then `make e2e` | clears objects that `kubectl apply` created | `none` |

For each `none`:
- **`helm test … --timeout 15m` then `kubectl logs job/parity-suite`:** the property is that the suite is a Job with a hook annotation, not a Pod. The commit says what Helm 3 and 4 do with that, and I could not check it here.
- **Subset form:** the property that matters is `--reuse-values` after a `-f` install. Helm applies `--set` over the stored values and merges the chart's default `suite.env`. This is not run, and Finding 6 gives the risk.
- **Transfer-image install:** the property is that `files/` is already generated in the image. The Dockerfile is the only evidence, and I did not build it.

**Hunks that no commit message claims:**

**Finding 7 (substantive).** `test/svt/common/compose/docker-compose.yml` moves Keycloak from `quay.io/keycloak/keycloak:26.0` to `26.3.5@sha256:…`. No commit message mentions it. It is a version bump in a file the change otherwise does not touch, and it changes the SVT stack's identity provider. The request is a sentence in the commit that claims it, with a run that checks it, or the hunk moved to its own change. If the writer declines, an SVT run on a different Keycloak minor version, with new startup and realm-import behavior, reaches the repository unannounced.

Other hunks checked and claimed:
- `README.md`, `docs/local-integration-tests.md`, `test/k8s/README.md` and `test/parity/README.md` are claimed by the move to the chart.
- `.dockerignore` and `.gitignore` are claimed by the generated files.
- `test/integration/testify/Dockerfile` and `test/integration/testify/helpers.go` comments only follow the renamed paths.

## Item 3: boundaries, partitions, and the negative control

**Pip-stub default route.**
- Boundary values present: unrouted with a default, routed with its own answer, empty routed with a default, no default, empty default.
- Not tested: a routed path with an empty response list and no default route at all. By reading `handlePIP`, it gives 404 (`!ok || len(route.Responses)==0` on both lookups), which matches the commit message.
- Not tested: a request for the literal path `*`. HTTP paths start with `/`, so the comment is right, and a `*`-path request cannot arrive through `net/http`.
- The sequence test covers clamping to the last answer for three requests across two paths.
- Negative control: the "stub nobody configures" case stays at 404, as it did on the base.

**Finding 4 (substantive), a limit set elsewhere on the same work.** The commit says "a suite given a longer deadline in its values still failed after 15 minutes while its Job kept running."
- That sentence describes one limit, the `--timeout 15m`.
- The work also has `-test.timeout 600s` in `suite.args`. It is set in the chart defaults (`helm-templates/authz-test-stand/values.yaml:93-98`) and in `test/k8s/test-stand-values.yaml:53-58`. It is an enclosing-or-equal bound that fires first at 10 minutes.
- A suite that raises `suite.activeDeadlineSeconds` and `E2E_SUITE_TIMEOUT` past 15 minutes still ends at 600 seconds with a Go test timeout panic, unless `-test.timeout` is raised too. The Makefile comment and the chart README name two limits and leave this third one out.
- At the defaults, the Job deadline (900s) and the `helm test` timeout (15m) are equal, but the `helm` clock starts before the Job exists. `helm test` can time out first, so the output is `timed out waiting for the condition` rather than the Job's `DeadlineExceeded`.
- Request: name the three limits in the Makefile comment and the README. Also either derive `-test.timeout` from `activeDeadlineSeconds` in the chart, or state that all three go up together. Run a suite with a 20-minute deadline and the three raised, and say what the user sees.
- If declined, the commit's headline claim, that a suite can outlast 15 minutes, still fails at 10.

**Finding 3 (substantive), pre-existing state and level.** The restricted-PSS claim has no test.
- Level: this is observable in one process. A render assertion over `helm template` output (`runAsNonRoot`, `seccompProfile`, `allowPrivilegeEscalation: false`, `capabilities.drop: [ALL]`, `readOnlyRootFilesystem` true except Keycloak, `emptyDir` at `/tmp` on the Job) would hold it.
- `test/scripts/test-chart-render.sh` already holds such assertions for the agent chart, around lines 828-834, and CI runs it. The stand chart has none.
- Request: add the stand chart to the render script. Better still, label the kind namespace `pod-security.kubernetes.io/enforce=restricted` in one run.
- If declined, a later template change can drop the contexts with no job failing. The kind run proves only that the stubs and the suite work on a read-only filesystem, not that admission accepts them.

**Finding 5 (substantive), pre-existing state.** The new install meets a cluster that an older `make e2e` set up.
- The change documents the failure and the remedy (`make e2e-down` once). Neither a test nor a run starts from that state.
- The remedy is also narrower than the symptom. It names `make e2e` and `make parity`, but the table row in `docs/local-integration-tests.md` names the error for `e2e-harness` and `parity-harness` only after `e2e-down`. `e2e-down` deletes the whole kind cluster, so the parity namespace goes too.
- Request: a run of `make e2e-harness` on a cluster set up by the base commit's `make e2e-harness`, and the remedy run on it.

**Finding 8 (substantive), values users already pass.** `E2E_HELM_ARGS` now reaches the stand's install as well as the two chart installs (`Makefile` `e2e-harness`, `parity-harness`).
- Names both consumers read: `TAG` and `IMAGE_PULL_POLICY`. The agent chart defines both (`helm-templates/authz-agent/values.yaml:5,88`). The stand chart defines both, and its images are `local/pip-stub`, `local/tenant-manager`, `local/authz-runtime-suite` and `local/authz-parity-suite`, built only as `:ci`.
- A user who passes `E2E_HELM_ARGS='--set TAG=dev'` for the agent also moves the stand's images to a tag that `e2e-images` never built. With `IMAGE_PULL_POLICY: Never`, the Pods fail with `ErrImageNeverPull`.
- The documented example is `--set IMAGE_PULL_POLICY=Never`, which is harmless here.
- Request: a stand-specific setting, for example a separate `E2E_STAND_HELM_ARGS`, or a run of the `TAG` value through the stand. If declined, `E2E_HELM_ARGS='--set TAG=…'` breaks the stand with an error that does not point at the argument.

**Mechanism replaced.** The old harness waited with `kubectl rollout status` and `kubectl wait --for=condition=Complete job/… --timeout=1m`. The new one uses `helm upgrade --install --wait --timeout 10m` and `helm test`.
- Old fault met most often: Keycloak still pulling or importing. The old wait was `rollout status deploy/keycloak --timeout=10m`, so it failed at 10 minutes, printing the rollout status.
- New: `helm --wait --timeout 10m` fails at 10 minutes and prints `context deadline exceeded` or `timed out waiting for the condition`.
- The old Job outcome wait was 1 minute after the log stream ended. The new one waits for `helm test`, which is bounded by `E2E_SUITE_TIMEOUT`.
- The troubleshooting row for the 10-minute wait was updated to match.
- Longest-wait fault in the new loop: `kubectl wait --for=create … --timeout=2m` plus the 90-iteration, 2-second log poll (3 minutes). If the Job is created and the Pod never starts, the macro waits up to 5 minutes before `kubectl logs -f`. That is bounded, and the macro does not ignore `helm`'s exit status. None of this is a finding.

**Partitions of the Dockerfile `profile.jq`:** the `testdata/realm/` directory contains only a README now, so `find users -name '*.json'` returns nothing. Behavior with zero user files is the default and the only one exercised. With user files, the check "user declared twice" and the profile function are covered only by the comment. Nothing exercises them in the tree.

## Item 3a: level, placement, and the environment

- **Pip-stub tests:** in-process (`httptest`), beside the existing `TestHandlePIP_*`. They reuse `resetState()`. `serve()` is a new helper in the same file. Fine.
- **Table-driven cases** have names by content and each is its own `t.Run`.
- **Chart behavior:** covered only by lint and a kind run (see Finding 3).
- **`go test` with `-test.timeout 600s` against a Job deadline of 900s:** see Finding 4 for the timeout rule. `helm test --timeout` and the Job deadline are the budgets named there.
- **Skip policy:** no test here depends on an optional service.

## Item 4: names by content, not by position

None. Test names, `t.Run` names and Makefile macro comments name things by content. The Makefile macro documents `$(1)` to `$(4)` by position, which is the macro's own interface and not a name for a thing with content.

## Item 5: the failure report

None. The new Go tests use `t.Errorf` with both operands (`GET %s = %d %s, want %d %s`, `statuses … = %v, want %v`, `requestUri %q, path %q, want %q and %q`). Parameterized case ids are text, not indexes.

## Item 6: what the writer says it verified

None of the four commit messages states a red run on the base commit or a mutation verdict. The pip-stub tests could be checked that way, since the 404 cases fail on the base and the default-route cases cannot compile there. That is the writer's to state, so I did not run it.

## Item 7: siblings of the change

- **Members added to sets:**
  - A new chart (`authz-test-stand`) added to the charts the transfer image carries.
  - Three images added to `.qubership/docker.cfg` and `.github/docker-dev-config.json`.
  - I searched for two existing members by name (`qubership-authz-agent`, `qubership-authz-policy-admin`) and read every file naming both. The files are `.qubership/docker.cfg`, `.github/docker-dev-config.json`, the `docker-release.yaml` header, `README.md`, and the Dockerfile header. All were updated.
  - Old-size prose: `README.md` said "the two Docker images"; the hunk changes it to "the images". The `docker-release.yaml` header said "the two Docker images"; it is changed. I searched for `the two` and `both` over `docs/`, `test/k8s/` and `helm-templates/`. The remaining hits are about the stub chart or the two suites and do not count the images.
- **Old behavior stated as current:**
  - `docs/local-integration-tests.md`: the harness list and target table are updated. The sentence "Every target is a Service name" still holds.
  - `Makefile` `e2e-restart` comment: updated for Keycloak.
  - `test/parity/README.md`: the target table is updated.
  - `test/k8s/authn/REALM-DESCRIPTION.md` changed in the commit.
  - **Finding 9 (taste).** `test/k8s/parity/idp-seed/README.md` says "stock Keycloak 26.6.4" while the chart and the SVT compose now pin 26.3.5. That sentence is pre-existing history and the hunk did not touch it. Mentioned so the writer is not surprised. No request.
- **Fix to a symptom (log reading in `5dcb6be`):** the symptom is `helm test --logs` printing nothing for a Job. The paths it names are Helm 3 and Helm 4. The chart README now has both under one `kubectl logs` step. The `docs/local-integration-tests.md` troubleshooting rows do not mention `helm test --logs`. The remedy brings both paths back to the promised state.
- **Subset form in `docs/local-integration-tests.md`:**

**Finding 6 (substantive).**
  - The change replaced "edit `RUNTIME_SUITE_RUN` in the Job manifest" with `helm upgrade … --reuse-values --set …`. It says `make e2e-harness` restores the values.
  - A `--reuse-values` upgrade after a `-f` install keeps the stored values, so the subset is applied and then reverted by the next `make e2e-harness`. That reads correctly.
  - I could not run the form, and no script runs it. The `$` in `'^TestRuntimeSuite$/^TestCheckResource$'` is quoted. `-test.run` splits a regular expression on `/` into per-level patterns. The default is `^TestRuntimeSuite$`, so the subset form matches the old edit.
  - Request: run the form once, or put it in a Makefile variable. If declined, a mistake in the documented command shows up for the first user who tries it.
- **Helper call sites:** `handlePIP` is the only reader of `routes` and `counters`. `handleReset` should clear both; I did not check that it clears the default route. Reading `main.go`: `handleReset` resets `routes`, `counters` and `calls`, so the default route also goes with it. I did not run it. There is no test for "reset removes the default route", and the other cases would not catch a regression there. This is taste.

## Item 8: cases added at one site

None. The `--history` script lists members only in JVM languages, so `pipstub/main.go` is not covered. I read `handlePIP` by hand: one commit in the range changed it (`9d25da7`), so it does not reach three changes. Other collected members: none. The drift script printed no members, and no previous report names any. Docs pages and configuration have no members.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The suite cannot outlast 15 minutes: `-test.timeout 600s` in `suite.args` fires at 10 minutes. The Makefile comments and the chart README name two limits, not three. | Substantive | `Makefile:49-50`, `Makefile:103-104`, `helm-templates/authz-test-stand/values.yaml:93-99`, `test/k8s/test-stand-values.yaml:53-58`, commit `5dcb6be` | 3 (1) |
| The restricted-PSS claim and the new labels have no assertion. Neither a render check nor a run in a labelled namespace covers the stand chart. | Substantive | `helm-templates/authz-test-stand/templates/*.yaml`, `test/scripts/test-chart-render.sh`, commit `17b17fc` | 2, 3a |
| `E2E_HELM_ARGS` now reaches the stand. `--set TAG=…` points the stand's locally built images at a tag nobody built. | Substantive | `Makefile` `e2e-harness`, `parity-harness`, `test/k8s/README.md` | 3 |
| The remedy for the old-cluster ownership error is documented but never run on that state, and it deletes the whole kind cluster. | Substantive | `docs/local-integration-tests.md` troubleshooting table, `test/k8s/README.md` "Run", commit `5dcb6be` | 3 |
| Keycloak `26.0` becomes `26.3.5@sha256:…` in the SVT compose file, claimed by no commit. | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| The documented `--reuse-values` subset command is run by no script and no CI job. | Substantive | `docs/local-integration-tests.md`, section "A subset" | 2, 7 |
| `kubectl logs job/<suite.name>` after `helm test` is the form no script runs. It depends on Helm 3 and 4 behavior not re-checked here. | Substantive | `helm-templates/authz-test-stand/README.md` step 3, commit `5dcb6be` | 2 |
| A routed path with an empty response list and no default route has no test. | Taste | `test/integration/pipstub/main_test.go` | 2 |
| `parity-realm.json` pre-existing prose says Keycloak 26.6.4 while the chart pins 26.3.5. | Taste | `test/k8s/parity/idp-seed/README.md` | 7 |

**Could not be done:**
- The drift script does not parse Go.
- Docker was unavailable, so `make test-stand-files` and the transfer image were not built.
- No cluster was available.
- The Helm 3.22.1 and 4.3.1 behaviors cited in the commit message could not be re-run.
- Evidence of a red run or mutation verdict was not stated by the writer (item 6).
