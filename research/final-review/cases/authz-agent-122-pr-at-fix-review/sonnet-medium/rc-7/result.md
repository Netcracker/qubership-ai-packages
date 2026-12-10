# Final review of `58316ca..HEAD` (4 commits, 48 files)

I changed no file and made no commit. I ran `git`, `helm lint`, `helm template` and `make -n`. There is no cluster, so nothing that needs Kubernetes ran. I could not run `docker`, so `make test-stand-files` did not run either. For the chart checks I copied the chart to the scratchpad and filled `files/` by hand with the same files the Dockerfile stage copies. I did not run the jq merge step.

**Inputs.** There is no separate task statement. The claimed cases come from the four commit messages, the READMEs and doc pages the change edits, and the comments in `pipstub/main.go` and `main_test.go`. The skill's wording for a missing statement applies: item 2 rests on those sources alone.

**Skills loaded.** I read `final-review/SKILL.md` in full. I opened `test-authoring` and `english-developer-style` from the given copies, but only skimmed them, since the output was truncated. The citations below to `test-authoring` §4 and `english-developer-style` §4 follow the section numbers `final-review` gives for them. I did not read those sections themselves. No Go doc-comment skill is among the three, so the Go comment checks use the `final-review` item 1 questions directly.

**Drift script.** `comment-drift.py 58316ca HEAD` exited 0 and printed nothing, although `main.go`, `main_test.go` and `helpers.go` changed. It lists no members for this change, so I read every changed comment by hand. I did not confirm why it prints nothing.

## Item 1: Comments consistent with the code and with each other

Checked: every changed comment in `pipstub/main.go`, `testify/helpers.go`, `testify/Dockerfile`, the Makefile, the chart templates, `values.yaml`, `_helpers.tpl`, the Dockerfile and `profile.jq`, and the docs and READMEs.

- **1a (substantive).** `pipstub/main.go:31-32` says "When PIP_STUB_CONFIG is unset there are no rules and behaviour is exactly as before." This change breaks that in two ways. Every `/pip-stub/calls` record now carries `requestUri`. A route with an empty `responses` list used to index `-1` and now falls through to 404 or the default route. Request: keep "exactly as before" only for routing, and say that call records gain `requestUri`.
- **1b (substantive, dense sentence).** `pipstub/main.go:74-76`, the `RequestURI` comment, ends "so that a caller that encodes a value in the path differently from one that does not can be told apart". A reader has to parse it twice (`english-developer-style` §4). Request: "so that a caller that percent-encodes a value in the path can be told from one that sends it raw."
- **1c (substantive, false statement).** `docs/local-integration-tests.md`, the `e2e-harness` table row, says the target installs "…the client-credentials Secret, and the suite Job; waits until they are Ready". The Job is a `helm test` hook. `test/k8s/README.md` correctly says "installing the stand does not start it", and `--wait` never waits for it. The row contradicts that README and the Makefile. Request: drop "and the suite Job" from the row.
- **1d (substantive, comment omits a limit).** The `E2E_SUITE_TIMEOUT` comment at `Makefile:49-50` says a longer suite "raises this together with suite.activeDeadlineSeconds". It leaves out `-test.timeout 600s`, which is fixed in `suite.args` of `helm-templates/authz-test-stand/values.yaml:104-109` and `test/k8s/test-stand-values.yaml`. The README text at `helm-templates/authz-test-stand/README.md:71-72`, "keep that at least as long as `suite.activeDeadlineSeconds`", has the same gap. Details are in item 3.
- **No narration.** No added comment narrates the change (`now`, `no longer`, `used to`). The `5dcb6be` commit message is the one place such wording is allowed.
- **Coined terms:** none. "Default route" is defined once, in the package comment of `main.go`, before the code uses it. The other new terms have a source:
  - "request target" is the RFC term for `RequestURI`.
  - "transfer image" is defined in the Dockerfile header.
  - "suite Job" and "test stand" follow the base docs, which already say "stand" and "harness".
- **Callee-restating inline comments:** none found. The comments in `idp.yaml`, `suite.yaml` and `_helpers.tpl` give reasons specific to the call site.

## Item 2: Claimed cases covered

| Claimed case | Test or run |
| --- | --- |
| Unrouted path gets the default answer | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` |
| Routed path keeps its answer | `…/a routed path keeps its own answer` |
| Routed path with no responses falls through to the default route | `…/a routed path with no responses gets the default answer` |
| Unrouted path with no default route is 404 | `…/an unrouted path without a default route is 404` |
| Empty default route is 404 | `…/an unrouted path with an empty default route is 404` |
| Default route serves its sequence across paths | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` kept as sent | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| **A route with no responses falls through "to 404"** (the `-1` bug, with no default route) | **none** (2a) |
| **`/pip-stub/configure` takes the path `*`** | **none** (2b) |
| Restricted Pod Security Standard: non-root, seccomp, dropped capabilities, read-only filesystem except Keycloak, `/tmp` emptyDir | `helm lint` only, which checks none of it. `test-chart-render.sh` covers only the other two charts. No run in a namespace that enforces `restricted` (2c). |
| `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` set the wait | `make -n e2e-suite` shows `--timeout 15m`. No run. |
| An older cluster fails with "invalid ownership metadata", and `make e2e-down` fixes it | Neither runs anywhere. There is no cluster here, and no CI job starts from old state. |
| The `--logs` outcome on Helm 3.22.1 and Helm 4.3.1 | Not runnable here (local Helm is 4.3.0). CI pins 4.3.1. I cannot check the Helm 3.22.1 behavior. |

- **2a (substantive).** The commit says a route with no responses "falls through to the default route, or to 404". Only the default-route half is tested. No case has `/routed` with `Responses: []` and no default route, which is the original `-1` index failure. All the 404 cases use `/users/u-1`, which has no route at all. Request: add `{"a routed path with no responses and no default route is 404", "/routed", []pipResponse{}, nil, 404, <error body for /routed>}`.
- **2b (substantive).** The claim "`/pip-stub/configure` now takes the path `*`" is untested through `handleConfigure`. The tests write `routes[defaultRoute]` directly, so the real entry point is never exercised. Request: PUT `[{"path":"*","responses":[…]}]` to `handleConfigure`, then check that an unrouted request gets the default answer.
- **2c (substantive).** The restricted-PSS claim has no check. Request: add `helm template` assertions to `test/scripts/test-chart-render.sh`, or run the kind stand in a namespace labeled `pod-security.kubernetes.io/enforce=restricted`.

### Command lines the change tells someone to run

| Command | Script or CI job that runs it | Outcome |
| --- | --- | --- |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` (chart README) | `make e2e-suite` and `make parity-suite` run `helm test` with the same flags in the background and stream with `kubectl logs -f`; the README's two-step form has none | Helm 4 prints nothing, so the logs come from kubectl. |
| `make e2e-down`, then `make e2e` (troubleshooting row) | none | Fixes the ownership error. |
| `helm … upgrade authz-test-stand … --reuse-values --set suite.env.RUNTIME_SUITE_RUN=… --set-string suite.env.FULL_RUNTIME_SUITE=false`, then `make e2e-suite` (`docs/local-integration-tests.md`) | none | Runs a subset. |

For the third command, `helm template` with the same `--set` flags renders `RUNTIME_SUITE_RUN` and `FULL_RUNTIME_SUITE: "false"` correctly. The upgrade re-renders the chart from the checkout, so it needs `files/`, which is untracked. A checkout that never ran `make test-stand-files` fails with "no realm files". The doc does not say so. This is a taste-level note: the harness has normally run first.

**Hunks no commit message claims:**

- **2d (substantive).** `test/svt/common/compose/docker-compose.yml` moves Keycloak from `26.0` to `26.3.5@sha256…`. The SVT compose stack is outside everything the four messages describe. Request: a sentence claiming it, with a run of the SVT stack, or move it to its own change.
- **2e (substantive).** `parity-realm.json` gains about 318 lines. They add two roles, a `parity-level-claim` mapper, tenant-A users and a client, while the commit says only "gains a second tenant realm". No test in this change reads them. Request: claim them, naming the cases that use them, or defer them to the change that adds those cases.

## Item 3: Boundaries, partitions, and the negative control

- The Go tests cover these partitions:
  - Routed and unrouted paths.
  - A default route that is absent, empty, or present.
  - The routed-with-no-responses boundary, but only against a present default route (2a).
  - A control that stays green on the base commit: "a routed path keeps its own answer".
  - An encoded path versus its decoded form.
  - A request target with no encoding is absent from `RecordsTheRequestTargetAsSent`. Taste only.
- **3a (substantive, replaced mechanism fails later and prints less).**
  - Old `e2e-suite`: `wait --for=condition=Ready pod --timeout=3m`.
  - New `run-suite`: `helm test --timeout 15m` runs in the background, and the script ends with `wait $helm_pid`.
  - The fault met most often is in the troubleshooting table: `ErrImageNeverPull`, or the Pod staying `Pending`.
  - Old: it fails after 3m with a `kubectl wait` timeout.
  - New: the log poll gives up after about 3m and `logs -f` fails at once. `wait $helm_pid` then blocks until `helm test` times out at 15m, which also equals `activeDeadlineSeconds` (900s). It fails about 12 minutes later and prints only the helm timeout.
  - No sentence in the change accepts this. Request: a run of this fault on the new target with its duration and output. For the later failure, add a deadline that bounds the whole wait, last attempt included, at the old 3m for "pod never started". One way is to kill `helm test` when no Pod became ready.
- **3b (substantive, limits on the same work).**
  - Other limits on the suite: `-test.timeout 600s` in `suite.args` (fixed in values, not derived), `suite.activeDeadlineSeconds: 900`, and helm `--timeout`, which now equals `E2E_SUITE_TIMEOUT` (15m).
  - Raising `suite.activeDeadlineSeconds` to 30m and `E2E_SUITE_TIMEOUT` to 30m, which is the commit's own scenario, leaves the inner 600s limit firing first. The suite dies at 10m with a test panic.
  - At equal values, helm's clock starts before the Job's, so helm times out first with the generic message.
  - Request: derive `-test.timeout` from `activeDeadlineSeconds` in the template, or state both knobs in the comment and the README, and run a value just past 600s.
- **3c (substantive, shared pass-through setting).**
  - `E2E_HELM_ARGS` now reaches the test-stand install too. Both the agent chart and this chart read `TAG` and `IMAGE_PULL_POLICY`.
  - `--set TAG=1.2.3`, meant for the agent chart, now also yields `local/pip-stub:1.2.3` and `local/tenant-manager:1.2.3`, images nothing builds. I confirmed this with `helm template`. The stub images previously stayed at the fixed `local/...:ci`.
  - `--set IMAGE_PULL_POLICY=Never`, the documented example, is harmless.
  - Request: give the new chart its own setting, or run with such a value and document the effect.
- **3d (taste).** The remedy for state left by an older version, `make e2e-down`, deletes the whole cluster although only two namespaces matter. A `kubectl delete ns` would do. It is also untested from old state. No cluster here.
- **Bug-fix rule.** The `-1` index bug is the one defect fixed. Its rule is "a route with an empty response list has no answer". The axis is whether a default route exists. The "no default route" case is owed (2a).

## Item 3a: Level, placement, and the environment

- The pip-stub tests are in-process, in the existing `main_test.go`, and share `resetState`. This is fine.
- The chart has no in-process test. `helm lint` is added to CI for both values files, and `helm template` renders both here. Chart behavior beyond lint is checked only by the kind jobs. Request in 2c.
- CI now runs `make test-stand-files` before lint, which needs Docker on the runner. `ubuntu-latest` has it.

## Item 4: Names by content, not by position

`none`. Case names, headings and cross-references use content: "a routed path keeps its own answer", "the stage chart-files". I found no ordinals.

## Item 5: The failure report

`none`. The `t.Errorf` calls print the operands, for example "GET %s = %d %s, want %d %s" and "statuses of /a, /b, /a = %v, want %v". All cases carry content-based ids.

## Item 6: What the writer says it verified

None of the four commits or their messages states a red run on the base commit or a mutation verdict. Two checks follow, neither a substitute. `helm lint` and `helm template` pass for both values files. I did not run the Go tests, which is the writer's evidence to supply.

## Item 7: Siblings of the change

- **Set members.** `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are new Makefile variables. `test/k8s/README.md:66-68` lists the overrides (`KIND_CLUSTER`, `E2E_NAMESPACE`, `PARITY_NAMESPACE`, `E2E_ARTIFACTS`, `E2E_HELM_ARGS`, `E2E_BASE_URL`, `PARITY_AC_BASE_URL`) and omits both. Both names appear nowhere outside the Makefile. **7a (substantive).** Request: list them with their effect. Searching for the set's old size ("both", "two") found no stale count.
- **`handlePIP` siblings.** The change touched `handlePIP`. Its one other reader of `routes[...]` or `counters[...]` is `handleReset`, which clears `counters` and so also resets the `*` counter. That is correct. `entitlements-mock` and `pip-mock` run the same binary and keep 404.
- **Twin paths.** The ownership-conflict row and the README name `make e2e` and `make parity`. The remedy `make e2e-down` deletes the shared cluster and so covers both.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| "Exactly as before" is no longer true for call records or empty routes | Substantive | `test/integration/pipstub/main.go:31` | 1 (1a) |
| `RequestURI` comment is a dense sentence | Substantive | `test/integration/pipstub/main.go:74` | 1 (1b) |
| `e2e-harness` row says the harness installs the suite Job | Substantive | `docs/local-integration-tests.md` (`e2e-harness` row) | 1 (1c) |
| Timeout comments and README omit the fixed `-test.timeout 600s` | Substantive | `Makefile:49`; `helm-templates/authz-test-stand/README.md:71` | 1 (1d), 3b |
| No test for a routed path with no responses and no default route | Substantive | `test/integration/pipstub/main_test.go:225` | 2 (2a) |
| `/pip-stub/configure` with `*` not exercised through the handler | Substantive | `test/integration/pipstub/main_test.go:225` | 2 (2b) |
| Restricted-PSS claim has no check | Substantive | `helm-templates/authz-test-stand/templates/_helpers.tpl:20`; `test/scripts/test-chart-render.sh` | 2 (2c) |
| Keycloak bump in the SVT compose file is unclaimed | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 (2d) |
| Parity realm content beyond "a second tenant realm" is unclaimed | Substantive | `test/k8s/parity/idp-seed/parity-realm.json` | 2 (2e) |
| Image-pull fault now fails after 15m (was 3m) with less output | Substantive | `Makefile:100-108` (`run-suite`) | 3 (3a) |
| Inner `-test.timeout 600s` fires before a raised deadline; helm and Job deadlines equal | Substantive | `helm-templates/authz-test-stand/values.yaml:104`; `Makefile:51` | 3 (3b) |
| `E2E_HELM_ARGS --set TAG=…` now reaches the stub and emulator images | Substantive | `Makefile:90,155` | 3 (3c) |
| Remedy deletes the whole cluster and is unrun | Taste | `test/k8s/README.md:47` | 3 (3d) |
| No red-run or mutation evidence in the commits | Substantive | the four commit messages | 6 |
| New timeout variables missing from the overrides list | Substantive | `test/k8s/README.md:66` | 7 (7a) |

**Not done:**
- The drift script printed nothing, so item 1 rests on my own read of the changed comments.
- No cluster ran, so the Helm 3.22.1 and Helm 4.3.1 `--logs` outcomes, the ownership error text, and the log-streaming loop's behavior are unconfirmed.
- Docker was unavailable, so the jq merge in the `chart-files` stage did not run.
