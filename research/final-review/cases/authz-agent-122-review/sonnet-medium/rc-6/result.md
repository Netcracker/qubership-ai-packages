# Final review of `58316ca..HEAD` (commits 8b85515, 9d25da7, 17b17fc)

**Inputs.** No separate task statement was handed over. The claimed cases come from the three commit messages, the chart README, and the Go test comments. The drift script was run. It parses only Java, Kotlin, Groovy, and Scala, so it printed nothing for this change, which is Go, Helm templates, a Makefile, a Dockerfile, YAML, and Markdown. This is a mixed change, so I used the §2a analogues for the chart, Makefile, Dockerfile, and docs, and the literal form for `pipstub/main.go` and `main_test.go`. I loaded `test-authoring` and `english-developer-style`. `godoc-authoring` is not in the skills directory, so Go comments were checked against the other two. I read the first 539 of 987 lines of `test-authoring` and did not read the rest, including the end of §4 (the stopping rule). I ran `go test` for pipstub (passes), and `helm lint` and `helm template` for both values files. They ran on a scratchpad copy of the chart with the generated files hand-copied in, not through `make test-stand-files`. `docker` and `kubectl` were not run.

## Item 1: Comments consistent with the code and with each other

Analogue used: statements one changed file makes about another, plus the Go doc comments.

- **None for the `pipstub/main.go` comments.** I checked the package comment on precedence, the `defaultRoute` comment, the `RequestURI` field comment, and the "2." comment in `handlePIP`. All match the new body.
- **None for the Helm, Makefile, and Dockerfile comments** I could check against the files they cite. The `jq` profile comment matches: `profile.jq` yields `Parity`, `R29LevelM2M`, `parity-r29-level-m2m@example.test` for `parity-r29-level-m2m`.
- **Terms.** The change coins no term. `default route` is defined once in the package comment, before use.
- **Taste, `main_test.go` comment above `TestHandlePIP_DefaultRouteAnswersUnroutedPaths`.** It retells the five case names (`test-authoring` §7, comment column). Delete it.

## Item 2: Claimed cases covered

Claims taken from the commit messages only. Commands the change tells someone to run are listed with the job that runs the same form.

| Claim | Test or job |
| --- | --- |
| Unrouted path gets the default answer | `…DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` |
| Routed path keeps its own answer | `…/a routed path keeps its own answer` |
| Unconfigured stub answers 404 as before | `…/an unrouted path without a default route is 404` |
| Empty default route answers 404 | `…/an unrouted path with an empty default route is 404` |
| Route with no responses falls through to the default | `…/a routed path with no responses gets the default answer` |
| Route with no responses and no default answers 404 | **no test** |
| `/pip-stub/configure` accepts `*` | **no test.** Every case writes `routes[defaultRoute]` directly and never goes through `handleConfigure`. |
| Default route serves its sequence across paths | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` keeps the encoded target | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| Every Pod is non-root with the RuntimeDefault seccomp profile, and containers drop all capabilities and cannot escalate | Rendered by hand: both values files render and lint. No CI job asserts the `securityContext` fields. |
| Every container but Keycloak has a read-only root filesystem, and the suite Job gets `/tmp` | Same: rendered, not asserted. Nothing runs the pods under a `restricted` Pod Security Standard namespace. |
| Keycloak restarts when a realm file changes | **none.** The `checksum/realms` annotation exists. No render shows it changing. |
| Release publishes the three new images | `.qubership/docker.cfg` and `docker-dev-config.json`. No job checks that the three Dockerfiles build. |

| Command | Outcome promised | Job that runs it |
| --- | --- | --- |
| `make e2e-harness`, `parity-harness`, `e2e-suite`, `parity-suite` | Stand installed, suite run | The CI targets named in `docs/local-integration-tests.md`; I could not run them here. |
| `helm lint` on the chart with each values file | Clean | `integration-tests.yaml`, which now generates the files first. I ran the same and it is clean. |
| `helm upgrade authz-test-stand … --reuse-values --set suite.env.RUNTIME_SUITE_RUN=… --set-string …FULL_RUNTIME_SUITE=false` (`docs/local-integration-tests.md`) | Runs a subset | **none** |
| `docker create … true`, `docker cp`, then `helm upgrade --install ./charts/authz-test-stand --set TAG=<version> -f my-test-stand-values.yaml` (chart README) | Stand installed from the transfer image | **none** |
| `helm test authz-test-stand --timeout 15m --logs` (chart README) | Suite log printed | **none.** The Makefile streams the log with `kubectl logs -f` and does not pass `--logs`. |

- **Substantive: the subset command.** `--reuse-values` pins every earlier value, so a chart default added later never reaches the release. The command also needs the generated `files/` present. No version of `helm` is stated.
- **Substantive: the transfer-image install and `helm test --logs`.** They are documented forms that nothing runs. Request a run, or drop the forms nothing runs.
- **Reverse reading, substantive:** `test/svt/common/compose/docker-compose.yml` moves Keycloak from `26.0` to `26.3.5@sha256:…`. No commit message claims it. Either claim it with a run of the SVT compose stack, or move it to its own change.
- **Reverse reading, substantive:** `parity-realm.json` grows from 192 to 510 lines. It gains the `parity-m2m-tenant-{a,b,unknown,empty}` and `parity-end-user-tenant-a` clients, the `parity-r29-scope` and `parity-r30-scope` users, and `mt-a` and `mt-a-admin`. Commit 8b85515 claims only `parity-mt-b`. Claim the additions, or move them to their own change.

## Item 3: Boundaries, partitions, and the negative control

Analogue used for the chart, Makefile, and Dockerfile: the literal questions, answered from the other files.

- **Substantive: a route with no responses and no default route is untested.** This is the `-1` index the commit message names. A route with no responses and no default route would still fall through the new code to the 404 branch. Nothing asserts it, and the old code panicked there. Request a case in `…DefaultRouteAnswersUnroutedPaths`: `routedResponses: []pipResponse{}`, no default, path `/routed`, want 404 with `{"error":"no rule or route for /routed"}`. I also flag that `*` through `/pip-stub/configure` is the entry point the commit claims, and no test uses it.
- **Substantive: inherited state.** `e2e-cluster` reuses an existing kind cluster, so a developer who ran the old `make e2e-harness` has objects created by `kubectl apply` in `authz-e2e` and `authz-parity`. They include the Deployments and Services `keycloak`, `pip-stub`, `entitlements-mock`, `tenant-manager`, `idp`, and `pip-mock`, the ConfigMaps `keycloak-realms`, `parity-realms`, and `pip-mock-config`, the Secret `authz-agent-client-credentials`, and the ServiceAccount `runtime-suite`. Helm refuses to adopt objects without its ownership metadata. The first `make e2e-harness` on that cluster fails with "rendered manifests contain a resource that already exists". Neither README nor the docs name the remedy. They list `make e2e-down` only as "delete the cluster". Request a run from that state, or a documented remedy: delete the two namespaces, or run `make e2e-down`.
- **Substantive: replacing the suite mechanism.** The old target waited for the pod to be Ready for 3 minutes and printed the `kubectl` error. The most common fault is an image that cannot start (`ErrImageNeverPull` under `IMAGE_PULL_POLICY: Never`, or a missing `kind load`). The new `run-suite` fails later and prints less, as follows. `helm test` waits up to its 15-minute `--timeout`. The `for` loop gives up after about 3 minutes, `kubectl logs -f` fails once, and `wait $helm_pid` then blocks for the rest of the 15 minutes. The failure line is Helm's timeout message, not the pod's waiting reason. The loop's `kubectl wait --for=create` also needs kubectl 1.31 or newer, and no version is stated. No sentence in the change accepts the slower failure. Request a run of that fault, and a deadline for the whole wait: after the log loop, check the pod phase and print `kubectl describe pod` and the reason.
- **Substantive: limits on the same work.**
  - `suite.activeDeadlineSeconds` (default 900) is the only documented knob for the Job's duration.
  - The Makefile hardcodes `helm test --timeout 15m`, and the README repeats it. Raising `activeDeadlineSeconds` past 900 has no effect, because Helm gives up first.
  - `-test.timeout 600s` sits in `suite.args`. It is under both at the defaults, so the inner limit fires first as intended.
  - Request deriving the Helm timeout from `suite.activeDeadlineSeconds` plus a margin, or a comment in `values.yaml` that the two must move together.
- **Pass-through settings.** I checked this and the finding is none. `TAG` and `IMAGE_PULL_POLICY` are read by both the agent charts and the stand, and `E2E_HELM_ARGS` now reaches the stand. `--set IMAGE_PULL_POLICY=Never` is applied to the stub, tenant-manager, and suite images, which are loaded into kind. Keycloak reads `idp.imagePullPolicy` and keeps `IfNotPresent`, so it is not broken by that value. `--set TAG=<v>` breaks the `local/…:ci` images in the same way it already broke the agent chart.
- **The negative control for the bug fix** is the "an unrouted path without a default route is 404" case.

**Item 3a: level, placement, and the environment.**
- **None for placement and level.** The pipstub tests are in-process, beside the existing tests, and reuse `resetState`. I ran `go test ./...` and it passes.
- **Taste: the chart has no render assertions.** The `securityContext` fields and the checksum annotation are only linted. A `test/scripts/test-chart-render.sh` check for them would let CI catch a regression to a pod that does not meet the `restricted` Pod Security Standard.

## Item 4: Names by content, not by position

None. The case names and test names describe content. The parity values refer to `parity-mt-b` by name, not by position.

## Item 5: The failure report

None. Each assertion prints the operands and the path (`GET %s = %d %s, want %d %s`; `statuses of /a, /b, /a = %v, want %v`). The case ids are content names.

## Item 6: What the writer says it verified

Neither the commit messages nor anything else in the change states a red run on the base commit or a mutation verdict for the three new Go tests. The `-1` index case in 9d25da7 has no stated run either. Say so. I did not run the suite on the base commit.

## Item 7: Siblings of the change

- **Callers of `handlePIP`'s route lookup.** `routes[...]` and `counters[...]` are used only in the touched block (`git grep` of both names in `pipstub/main.go`). Nothing else reads `routes` by request path.
- **Stale references.** Searching the repo for every deleted manifest, ConfigMap, and Secret name finds no remaining mention. The `Dockerfile` and `helpers.go` comments were updated.
- **Added members.** `pip-stub`, `authz-parity-suite`, and `agent-transfer` are listed in `docker.cfg`, `docker-dev-config.json`, and the release workflow header. The README's old count ("both", "the two images") was updated.
- **Taste: `docs/local-integration-tests.md` still says the Job runs "inside that cluster … Go 1.24+".** I did not verify the Go version claim, and it is outside this change.

## Added instructions

Not applicable. No skill or instruction file was changed.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment above `TestHandlePIP_DefaultRouteAnswersUnroutedPaths` retells the five case names | Taste | `test/integration/pipstub/main_test.go:223` | 1 |
| Subset command (`--reuse-values`, needs generated files) is not run by any job | Substantive | `docs/local-integration-tests.md` | 2 |
| Transfer-image install and `helm test --logs` forms are not run by any job | Substantive | `helm-templates/authz-test-stand/README.md` | 2 |
| Keycloak bump in the SVT compose file is not claimed | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| Parity realm growth (tenant clients, `r29`/`r30` users, `mt-a`) is not claimed | Substantive | `test/k8s/parity/idp-seed/parity-realm.json` | 2 |
| No test for a route with no responses and no default route (the `-1` index), and none through `/pip-stub/configure` | Substantive | `test/integration/pipstub/main_test.go:223` | 3 |
| Existing kind namespaces hold objects Helm will not adopt, and no remedy is documented | Substantive | `Makefile` (`e2e-harness`, `parity-harness`) | 3 |
| `run-suite` fails after 15 minutes instead of 3 on a pod that cannot start, and prints less | Substantive | `Makefile` (`run-suite`) | 3 |
| `helm test --timeout 15m` is fixed while `suite.activeDeadlineSeconds` is configurable | Substantive | `Makefile` (`run-suite`), `values.yaml` (`suite`) | 3 |
| No render assertions for the `securityContext` fields or the realm checksum | Taste | `test/scripts/test-chart-render.sh` | 3a |
| No red-run or mutation evidence for the new Go tests | Substantive | commit messages | 6 |

**Checks not done.** `godoc-authoring` is not in the skills directory, so Go comments were not checked against a doc-comment skill. I did not run `docker` or `kubectl` (`make test-stand-files` and every `make` target), so the chart-files stage, the log-streaming loop, and the failure timings above come from reading the files, not from a run. I read only the first 539 of 987 lines of `test-authoring`, which stops before the §4 stopping rule that Item 3's bug-fix check cites.
