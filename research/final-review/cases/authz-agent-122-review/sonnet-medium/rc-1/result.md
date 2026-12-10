# Final review: `58316ca..HEAD` (8b85515, 9d25da7, 17b17fc)

**Claim sources.** There was no task statement, so I took the claimed cases from the three commit messages, the package comment of `pipstub/main.go`, and the READMEs and docs the change edits. Item 2 is answered from those alone.

**Skills and drift script.** I loaded `test-authoring` and `english-developer-style` from the given directory. `comment-drift.py` parses only Java, Kotlin, Groovy and Scala, so it printed nothing for this Go, Helm and Make change. I read the Go members by hand: `callRecord`, `defaultRoute`, `handlePIP`, and the package comment.

**Runs.**
- `go test` in `pipstub` passes.
- `helm lint` and `helm template` pass for both values files. I ran them on a copy in the scratchpad, with `files/` filled by `cp` instead of Docker.
- I ran `profile.jq` and the duplicate check by hand.
- The realm checksum changes when a realm file changes.
- No cluster was available, so none of the kind targets ran.

## Item 1: comments consistent with the code and with each other

- **Package comment, `pipstub/main.go:35`.** It says the default route answers "in sequence like any other route". The next sentence says a route is served "sequentially per path". The code keeps one counter under `*`, shared by all unrouted paths (`main.go:246`, `counters[key]`). The test comment says "across every unrouted path". A reader of the package comment would expect a sequence per unrouted path. Request: "its responses are served in one sequence shared by all unrouted paths, clamped to the last."
  - Substantive.
- **`profile.jq:1-3`.** It says "each part capitalized", but the code upper-cases a part matching `[a-z][0-9]+` or `m2m`. For `m2m` that gives `M2M`, where "capitalized" gives `M2m`. The example shows `M2M`, so the sentence and the example disagree. Request: "each part capitalized, except a part of the form letter-digits or `m2m`, which is upper-cased."
  - Substantive.
- **Other comments:**
  - The `labels`, `podSecurityContext` and `containerSecurityContext` helper comments match their bodies.
  - I found no sentence that narrates the change.
  - The edited references in `testify/Dockerfile` and `helpers.go` point at real keys.
  - The Keycloak probe comment ("about a minute … allows five") matches 60 × 5 s.
- **Terms.** None coined. "Test stand" is defined by the chart README's first sentence, and "transfer image" by the Dockerfile header.

## Item 2: claimed cases covered

| Claimed case | Test or run |
|---|---|
| Unrouted path gets the default answer | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` |
| Routed path keeps its answer | `…/a routed path keeps its own answer` |
| Route with no responses falls through to the default | `…/a routed path with no responses gets the default answer` |
| Unconfigured stub answers 404 as before | `…/an unrouted path without a default route is 404` |
| Empty default route answers 404 | `…/an unrouted path with an empty default route is 404` |
| Default route answers in sequence | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` kept as sent | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| Rules are tried before the default route (package comment) | **none** |
| A route with no responses falls through "to 404" when there is no default | **none** |
| `/pip-stub/configure` takes `*` | **none**. Tests write `routes[]` directly and never call `handleConfigure`. |
| Stand starts under the restricted Pod Security Standard (17b17fc) | **none**. Nothing enforces `restricted` on the namespace, and `test-chart-render.sh` does not cover this chart. |
| `profile.jq` fills names, keeps declared ones; duplicates fail the build (8b85515) | **none** in the repository. `testdata/realm/` holds only a README, so the merge runs on zero user files. |
| Realm change restarts Keycloak | No test. I confirmed the checksum changes on a changed file; the restart needs a cluster. |
| `helm lint` of both values files | CI job `chart`, added by the change |
| `make e2e-harness`, `e2e-suite`, `parity-harness`, `parity-suite` | CI jobs, each running that make target |

**Findings**
- **The pipstub claims with no test** are the rules-before-default precedence and the 404 for a route with no responses and no default. The second is the case that used to index at -1. Request: two cases in the table test, with the rule engine loaded and a default route set. Also one test that PUTs `[{"path":"*", …}]` through `handleConfigure`.
  - Substantive.
- **The restricted-PSS claim is untested.** The commit's whole point has no test or run. Request: add a render assertion that every container has `runAsNonRoot`, `drop: [ALL]` and `allowPrivilegeEscalation: false`, and that `readOnlyRootFilesystem` is true except Keycloak. Alternatively, label the harness namespace `pod-security.kubernetes.io/enforce=restricted` and run the stand. The agent chart's Pods would need to pass that label too.
  - Substantive.
- **`profile.jq` and the duplicate check have no test.** I ran them by hand. The profile fills names, keeps declared ones, and handles an empty set. A duplicate username fails `jq -e`. None of this is in the repository. Request: a fixture directory, or a `make` check, with a user lacking names, one declaring them, and a duplicate.
  - Substantive.
- **Commands the change tells someone to run, and the job that runs them:**
  - `make test-stand-files` and the four harness targets: the CI jobs above.
  - The README `docker create … true`, `docker cp`, `helm upgrade --install … --set TAG` and `helm test --logs` sequence: **none**.
  - The `helm upgrade --reuse-values --set suite.env.RUNTIME_SUITE_RUN=…` subset recipe in `docs/local-integration-tests.md`: **none**.
  - For the subset recipe, the outcome depends on `helm test` rendering the hook from the stored release values, so a `--reuse-values` upgrade must reach the Job. I did not show that. Request: run it once on kind, or drop it for the one-line `--set` on `e2e-harness`.
  - Substantive.
- **Unclaimed hunks.** Nothing beyond what the messages claim. One edit I'd flag: the Keycloak image in `test/svt/common/compose/docker-compose.yml` goes from `26.0` to `26.3.5@sha256:…`. No sentence claims it, and the compose stack has no run recorded. Request: a sentence in the message plus a compose run, or move it to its own change.
  - Substantive.

## Item 3: boundaries, partitions, negative control

- **Go.** The control exists: an unconfigured stub still answers 404. The empty-responses partition is covered for the default route and the routed route, but not for a routed empty route with no default (see Item 2).
- **Pre-existing state.** Every harness run starts from a fresh kind cluster. A developer who ran the base `make e2e-harness` has Deployments, Services, the `keycloak-realms` ConfigMap and the `authz-agent-client-credentials` Secret created by `kubectl apply`. The new `helm upgrade --install` meets objects without Helm ownership metadata and fails with "cannot be imported into the current release". The docs say nothing, and the old "Re-running `e2e-harness`" advice is rewritten as if Helm had always owned them. Request: state the remedy (`make e2e-down`, or deleting the namespace) in `docs/local-integration-tests.md` and `test/k8s/README.md`, and run it once from an old stand.
  - Substantive.
- **Replaced mechanism (`run-suite`).**
  - The old mechanism's usual fault is a Job Pod that never becomes Ready, such as `ErrImageNeverPull` for a missing local image. The old `kubectl wait --for=condition=Ready --timeout=3m` failed in 3 minutes with a timeout message.
  - The new one polls `kubectl logs` for 180 s, then `logs -f` fails, then `wait $helm_pid` blocks until `helm test --timeout 15m` gives up. That is 15 minutes, five times longer, and the log polling prints nothing meanwhile.
  - No sentence in the change accepts this. Request: bound the whole wait at the old 3 minutes for the Pod to start (for example `kubectl wait --for=condition=Ready`, or kill `$helm_pid`), and run that fault with its duration and output.
  - Substantive.
- **Other limits on the same work.** `helm test --timeout 15m` (`Makefile`) equals `suite.activeDeadlineSeconds: 900`. The suite's own `-test.timeout 600s` sits in `suite.args`. Raising `suite.activeDeadlineSeconds` past 900 has no effect, because `helm test` stops first, and with equal values the two limits race. Request: derive the `helm test` timeout from the deadline, for example deadline plus a margin, or document the pair.
  - Substantive.
- **Values users already pass.** `E2E_HELM_ARGS` now reaches the stand chart. Both charts read `TAG` and `IMAGE_PULL_POLICY`. In the kind values every image is local, so `--set TAG=x` retags all of them consistently. No finding.

## Item 3a: level, placement, environment

None. The Go tests are in-process, sit beside the existing tests, and share `resetState`. The chart behavior needs a cluster, and CI provides it; the render and lint steps run offline.

## Item 4: names by content, not by position

None. Case names (`a routed path keeps its own answer`) name content. I found no `case 3` or `see below`.

## Item 5: the failure report

None. Every assertion prints its operands (`GET %s = %d %s, want …`; `statuses of /a, /b, /a = %v, want %v`). Subtest ids are text.

## Item 6: what the writer says it verified

The three commit messages carry no red run on the base commit and no mutation verdict. I did not supply one.

## Item 7: siblings of the change

- **`README.md:61`.** "CI builds both via `.github/docker-dev-config.json` and publishes them as … agent … policy-admin". `docker-dev-config.json` now lists five images, and the paragraph after it was updated. This sentence still counts the old two. Request: say it builds the images the file lists.
  - Substantive.
- **Deleted paths.** `git grep` for the deleted manifests and variables (`keycloak.yaml`, `runtime-suite-job`, `m2m-credentials`, `E2E_AUTHN`, `PARITY_SEED` and others) finds no remaining reference.
- **`callRecord` consumers.** The new JSON field is additive.
- **`E2E_LOCAL_DEPLOYMENTS` and `PARITY_LOCAL_DEPLOYMENTS`.** The names still match the rendered Deployments.

## Index of findings

| Finding | Label | File and line | Item |
|---|---|---|---|
| Default-route sequence is shared across paths, but the package comment says "like any other route" next to "per path" | Substantive | `test/integration/pipstub/main.go:35` | 1 |
| `profile.jq` says "capitalized" but upper-cases `r29` and `m2m` parts | Substantive | `build/authz-agent-transfer/profile.jq:1` | 1 |
| No test for rules-before-default precedence, for 404 on an empty routed route without a default, or for `*` through `handleConfigure` | Substantive | `test/integration/pipstub/main_test.go:216` | 2 |
| Restricted-PSS claim has no test or run | Substantive | `helm-templates/authz-test-stand/templates/_helpers.tpl:22` | 2 |
| `profile.jq` merge, fill-in and duplicate failure never run in the repository | Substantive | `build/authz-agent-transfer/Dockerfile:34` | 2 |
| README transfer-image and `--reuse-values` subset commands have no runner | Substantive | `helm-templates/authz-test-stand/README.md`, `docs/local-integration-tests.md` | 2 |
| Keycloak image bump in the SVT compose file is claimed by no sentence | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| Upgrade from a stand installed by `kubectl apply` fails on Helm ownership, with no remedy | Substantive | `Makefile:84`, `docs/local-integration-tests.md` | 3 |
| Stuck-Pod fault now fails after 15 minutes, up from 3, with no output | Substantive | `Makefile:100` | 3 |
| `helm test --timeout 15m` is fixed beside `suite.activeDeadlineSeconds: 900` | Substantive | `Makefile:101`, `values.yaml` | 3 |
| README still says CI builds "both" images | Substantive | `README.md:61` | 7 |

**Checks not done.**
- The drift script does not parse Go or Helm files.
- No cluster, so the Keycloak restart, the restricted-PSS admission and `run-suite` timings are derived from the code, not run.
