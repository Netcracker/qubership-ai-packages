# Final review of `58316ca..HEAD` (three commits)

**Inputs.** No task statement was handed over, so item 2 uses the claims in the three commit messages, the class comments of the tests, and the chart and doc text. The three commits are 8b85515 (test-stand chart), 9d25da7 (pip-stub default route), and 17b17fc (restricted Pod Security Standard).

I loaded `test-authoring` and `english-developer-style`. No doc-comment skill exists in the supplied set, so the Go comments were read against `english-developer-style` §4, §4a and §5. I did not run the test suite, and there is no cluster here. I did run `helm lint` and `helm template` on a scratch copy of the chart with the generated files filled in. Both values files lint and render, and the Job's `emptyDir` `sizeLimit` renders as 256Mi. The profile function from `profile.jq` gave the expected names with no user files, one user file, and duplicate files. `jq` found the duplicate username. I ran that through `jq -L` rather than `~/.jq`, so the Dockerfile `RUN` itself was not run.

**Drift script.** I ran `comment-drift.py 58316ca HEAD`. It parses only Java, Kotlin, Groovy and Scala, and this change has none, so it printed nothing. I read the Go doc comments and the chart comments by hand.

## Item 1: comments consistent with the code and with each other

Analogues used: the Go comments of `pipstub/main.go`, and the comments of the chart, the Makefile, the Dockerfile and the docs.

- **Coined or overloaded terms (substantive).** One finding lists every place.
  - *Default route.* The base already uses "default route" for the hardcoded path routes. `test/parity/suite/testdata/fixtures/smoke/general-pip-pips.json` says "matches a default route already served by main.go", and the package doc says "or the hardcoded defaults". The change gives the same words a second meaning, the `*` catch-all (`main.go:27-38`, `defaultRoute`, the test names, and the commit message). Use one word for the catch-all, such as "catch-all route", or rename the other one.
  - *Part.* "Part" names idp, pipStub, tenantManager, clientCredentials and suite in `values.yaml:1-2`, `README.md:5`, and `_helpers.tpl:2,4,18,30`. The same helper already calls it `component`, which is the parameter name and the `app.kubernetes.io/component` label. The base has no "part" in this sense. Use `component`, or define "part" once.
- **A sentence read twice, `_helpers.tpl:29-33` (substantive).** "Takes the value of readOnlyRootFilesystem: true for every container except Keycloak" is a garbled sentence. The helper takes the boolean to put in `readOnlyRootFilesystem`. The sentence should say that `true` is passed everywhere except for Keycloak, which gets `false`.
- **A sentence read twice, `values.yaml:9-11` (substantive).** The sentence "Tag and pull policy of the images this repository builds, pip-stub, authz-parity-suite, and tenant-manager: the release version" is an elliptical opener spliced with a colon. The comma list also reads as three more images next to "images this repository builds". It should say that `TAG` and `IMAGE_PULL_POLICY` apply to the pip-stub, parity-suite and tenant-manager images. It should add that `TAG` is the release version.
- **A sentence read twice, `main.go:74-77` (substantive).** The `RequestURI` comment ends "so that a caller that encodes a value in the path differently from one that does not can be told apart". This is a stacked relative with an elided second caller. Say instead that the field records how the caller encoded the path, for example `a%2Fb` against `a/b`.
- **Taste, `main.go:36`.** "No request path is `*`, so it never shadows a real route." The real reason is the lookup order, where the route of the path itself is tried first. The premise is also off, because `OPTIONS *` has path `*`. The result is harmless.
- **Taste, `main_test.go`.** The comments above the new tests restate their rows and names (`test-authoring` §7).
- **Narration.** No comment narrates the change outside the allowed places. The Dockerfile comment "If any, hold no first name…" is mildly ambiguous but readable.

## Item 2: claimed cases covered

Analogue used for the chart and Makefile: each documented command and each claimed behavior against a script, job or test.

| Claim | Covered by |
|---|---|
| Unrouted path is answered by `*` | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths`, row 1 |
| Routed path keeps its own answer | same test, row 2 |
| Route with no responses falls through to the default route | same test, row 3 |
| 404 without a default route | same test, row 4 |
| 404 with an empty default route | same test, row 5 |
| Sequence is shared across paths and clamped | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` recorded as sent | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| pip-mock and entitlements-mock behave as before | row 4 |
| `/pip-stub/configure` takes the path `*` | **no test** |
| Restricted Pod Security Standard (non-root, seccomp, drop ALL, no escalation) | **no test** |
| Read-only root filesystem except Keycloak | **no test** |
| `/tmp` `emptyDir` on the suite Job | **no test** |
| No `runAsUser` | **no test** |
| `app.kubernetes.io/*` labels, `helm.sh/chart`, selectors keep `app` | **no test** |
| Chart renders with both values files | `helm lint` in `integration-tests.yaml:83-84` |
| Realms import, and a changed realm restarts the Pod | `kind-e2e` and `kind-parity` |
| User files merged, profile fields filled in, duplicates fail | **no test** |

**Commands the change tells someone to run.**

| Command | Script or job running the same form |
|---|---|
| `make test-stand-files` | CI `chart` job |
| `make e2e-harness`, `make e2e-suite`, `make parity-harness`, `make parity-suite` | CI `kind-e2e` and `kind-parity` |
| `helm test authz-test-stand --timeout 15m --logs` (chart README) | none: CI runs `helm test --timeout 15m` without `--logs`, in the Makefile |
| `helm upgrade --reuse-values --set suite.env.RUNTIME_SUITE_RUN=… --set-string suite.env.FULL_RUNTIME_SUITE=false`, then `make e2e-suite` (`docs/local-integration-tests.md`) | none |
| `docker create`, `docker cp` from the transfer image (chart README) | none |

**Findings (all substantive):**

1. **`--logs` on a Job hook.** The chart README documents `helm test … --logs`, and no job runs that form. The `helm test --help` text for the installed helm 4.3.0 says it dumps "the logs from test pods". This configuration's test hook is a `Job`, not a `Pod`. Helm's pod-log fetch is built for `Pod` hooks, as far as I know (not checked against source). Unless a run on kind shows the Job's log, the request is to run the documented form on this configuration, or to document `kubectl logs` instead, as the Makefile does. The `--reuse-values` subset command and the transfer-image copy steps also need one run each.
2. **Restricted Pod Security Standard.** The commit message claims the stand "could not start" under the restricted standard and now does. The only evidence is `helm lint`. `test/scripts/test-chart-render.sh` does not render this chart, and no run labels a namespace `pod-security.kubernetes.io/enforce=restricted`. Request: render assertions in that script (or a new `helm template | jq` check) over every Pod. They should check:
   - `runAsNonRoot`, the seccomp profile, `allowPrivilegeEscalation: false`, and dropped capabilities;
   - `readOnlyRootFilesystem` true for every container except Keycloak, with no `runAsUser`;
   - the `/tmp` `emptyDir` on the Job, and the labels with the selector still `app: <name>`.
   Request one kind run in a restricted-enforcing namespace as well. The control is that the Keycloak container is the one with `false`.
3. **User-file merge never exercised.** `testdata/realm/` holds only a README ("none so far"), so CI runs `make test-stand-files` with an empty `[.[1:][][]]`. The claimed merge, the profile defaults, and the duplicate-username failure have no test or run. I checked them with `jq` here, which is not a CI run. Request: a fixture with two small user files run through the `chart-files` stage. It should check the filled fields, and that a duplicate fails the build.
4. **Hunks no sentence claims.**
   - `test/svt/common/compose/docker-compose.yml` moves Keycloak from `26.0` to `26.3.5@sha256:…`. That changes another stack's Keycloak version and is not in any commit message.
   - `.github/docker-dev-config.json` adds three images to the dev builds, while the message claims only the release.
   Request: a sentence that claims each with the run that checks it, or move them to their own commits.
5. **`configure` with `*`.** The message claims "`/pip-stub/configure` now takes the path `*`". All three new tests write `routes[defaultRoute]` directly, so the handler path is untested. Request: PUT `[{"path":"*",…}]` to `handleConfigure`, then GET an unrouted path.

## Item 3: boundaries, partitions, and the negative control

Analogue used: configuration and deployment definitions apply item 3 as written.

- **Pip-stub partitions.** Covered: default route present, absent, and empty; routed and unrouted paths; sequence clamping. No finding.
- **Pre-existing state (substantive).** `e2e-cluster` reuses an existing kind cluster. A developer's `authz-e2e` or `authz-parity` namespace holds objects the old targets applied with `kubectl`, with no Helm ownership. These include `keycloak`, `pip-stub`, `entitlements-mock`, `tenant-manager`, `pip-mock`, `idp`, the `keycloak-realms` ConfigMap, the `authz-agent-client-credentials` Secret, and the `runtime-suite` ServiceAccount. The chart creates objects with the same names. I expect `helm upgrade --install` to refuse them, because they lack the `app.kubernetes.io/managed-by` ownership metadata (not run here). No test, run or documented remedy starts from that state. Request: run `make e2e-harness` on a namespace from the base commit, and document the remedy (delete the namespace, or `make e2e-down`) in `docs/local-integration-tests.md` §8.
- **Replaced mechanism (substantive).**
  - Old: `kubectl wait --for=condition=Ready pod` for 3 minutes. On a Pod that never starts (`ErrImageNeverPull`, which the troubleshooting table lists) it failed at about 3 minutes with `timed out waiting for the condition`.
  - New (`Makefile:95-108`): `helm test --timeout 15m` runs in the background. On the same fault the Job never completes. `kubectl wait --for=create` takes up to 2 minutes, the log loop up to 3 minutes, and the final `wait $helm_pid` blocks until helm gives up.
  - So the failure comes at about 15 minutes, with a helm timeout message instead of the pod state. No sentence accepts this.
  - Request: a run of that fault with its duration and output. Add a deadline for the whole wait at the old 3 minutes, or print the pod state.
  - The second fault, a first-run Keycloak pull, now ends in a Helm `--wait` timeout rather than `rollout status`. The wait is 10 minutes in both, but the output differs.
- **Other limits on the same work (substantive).** The same work is bounded by three limits:
  - `-test.timeout 600s`, in the default `suite.args`;
  - `suite.activeDeadlineSeconds: 900`, a documented setting;
  - `helm test --timeout 15m`, fixed in the Makefile and the README, which is also 900 seconds.
  The helm timeout starts before the Job's deadline, so helm always fires first. Raising `activeDeadlineSeconds` above 900 has no effect under `make`. Request: derive `--timeout` from the deadline, or from a make variable, and add one run just past 900.
- **Values reaching the new consumer.** `E2E_HELM_ARGS` now also reaches the test-stand chart. The names it shares with the other charts are `TAG` and `IMAGE_PULL_POLICY`, and they mean the same thing there (the tag and pull policy of locally built images). None.

## Item 3a: level, placement, and the environment

- The pip-stub tests are in-process and sit beside the existing tests in `main_test.go`, with the shared `resetState`. None.
- The chart has no render-level test. See item 2, finding 2.
- The CI `chart` job needs Docker for `make test-stand-files`, which the runner provides. The `-test.v` flags and the Job inherit the base setup. `kubectl wait --for=create` needs kubectl 1.31 or later, and the prerequisites table names no version. This is taste.

## Item 4: names by content, not by position

None. The test and row names are by content. The `test-stand-values.yaml` comment "A second instance for the entitlements endpoint" names a position, but `entitlements-mock` is its content name. This is taste and not worth a request.

## Item 5: the failure report

None. The table test prints the method, path, status and body, got before want. The record test prints both operands. Case names are by content, and no case id is an index.

## Item 6: what the writer says it verified

No commit message or file states a red run on the base commit or a mutation verdict for the three new Go tests. Nothing states a run of the chart on kind either. For the tests, the report cannot say whether they fail on the base.

## Item 7: siblings of the change

- **The set of published images grew** from two to five. The stale places:
  - `README.md:58` says "CI builds both via `.github/docker-dev-config.json`", but the file now lists five.
  - `docs/local-integration-tests.md:190` has a troubleshooting row about `make e2e-harness` timing out "at `rollout status deploy/keycloak`", which no longer exists.
  - `docs/local-integration-tests.md:104` and the Makefile comment above `e2e-harness` say the harness installs the suite Job, while `test/k8s/README.md` correctly says the Job is a `helm test` hook that the install does not start. The chart does install the `runtime-suite` ServiceAccount, but not the Job.
- **Substantive.** Fix the three places in the same change.
- **Helpers.** `handlePIP` is the only caller of the changed lookup. `authz-test-stand.labels`, `podSecurityContext` and `containerSecurityContext` are used by every template: five deployments or jobs and the three other kinds. Each one includes the security helpers. The Secret and ConfigMaps carry labels only. No sibling is missing a context.
- **Old file names.** `git grep` finds no reference left to the deleted manifests, to `m2m-credentials`, or to `keycloak-realms` outside the chart. The `e2e-restart` list still names the deployments the chart creates.

## Index

| Finding | Label | File and line | Item |
|---|---|---|---|
| "Default route" already names the hardcoded routes in the base; "part" duplicates `component` | Substantive | `pipstub/main.go:34`, `values.yaml:1`, `_helpers.tpl:2` | 1 |
| `containerSecurityContext` comment is garbled | Substantive | `_helpers.tpl:29-33` | 1 |
| `TAG` comment is an elliptical fragment | Substantive | `values.yaml:9-11` | 1 |
| `RequestURI` comment is a dense relative clause | Substantive | `pipstub/main.go:74-77` | 1 |
| Reason "no request path is `*`" is not the real one | Taste | `pipstub/main.go:36` | 1 |
| Test comments restate their rows | Taste | `pipstub/main_test.go` | 1 |
| `helm test --logs` documented for a Job hook, no run; the other two documented commands have no run either | Substantive | `helm-templates/authz-test-stand/README.md:64` | 2 |
| Restricted standard, read-only filesystem and labels have no test | Substantive | `templates/*`, `test-chart-render.sh` | 2 |
| User-file merge never exercised | Substantive | `build/authz-agent-transfer/Dockerfile`, `testdata/realm/` | 2 |
| Unclaimed Keycloak bump and dev-config hunk | Substantive | `test/svt/common/compose/docker-compose.yml:3`, `.github/docker-dev-config.json` | 2 |
| `/pip-stub/configure` with `*` untested | Substantive | `pipstub/main_test.go` | 2 |
| Existing objects from `kubectl apply` meet Helm ownership; no run or remedy | Substantive | `Makefile:85`, `docs/local-integration-tests.md` | 3 |
| Stuck-Pod failure now takes about 15 minutes and prints less | Substantive | `Makefile:95-108` | 3 |
| `activeDeadlineSeconds` above 900 is cut by fixed `--timeout 15m` | Substantive | `Makefile:100-107`, `values.yaml:99` | 3 |
| No red-run or mutation evidence stated | Substantive | commit messages | 6 |
| "Builds both", `rollout status` row and "installs the suite Job" are stale | Substantive | `README.md:58`, `docs/local-integration-tests.md:104,190` | 7 |

I could not do three checks, and no result here covers them. They are a run of the chart on kind, a Pod Security Standard run, and a check of `helm test --logs` against a Job hook. The first two need a cluster. The third needs a run on one, since the help text alone does not settle it.
