# Final review of `58316ca..HEAD`

**Inputs.**
- There was no task statement, so I took the claimed cases from the four commit messages. I also read the new test comments and the new READMEs and docs.
- Item 2 therefore answers from those sources alone.
- There is no previous report.
- I loaded `final-review`, `test-authoring` and `english-developer-style` from the given skills directory. `godoc-authoring` is not in that directory, so I applied the doc-comment checks by hand from the final-review item text.
- I ran `comment-drift.py 58316ca HEAD`. It exited 0 and printed nothing, although `handlePIP`, `callRecord` and `LoadConfig` changed, so I found the changed members myself from the diff.
- I ran `helm lint` and `helm template` on a scratch copy of the chart, with `files/` filled from the repository's own sources. Both harness value files lint and render. Docker, a cluster and Helm 3 were not available.

## Item 1: Comments consistent with the code and with each other

- **`main.go:30–38` and `main.go:122` (comment is incomplete or narrates, substantive).**
  - The header and the `defaultRoute` comment say the default route answers "every request whose path has no route of its own". The code also sends a path whose route has no responses to the default route, and to 404 when there is none. That is the case the commit fixes, and no comment in `main.go` states it.
  - "answers an unrouted request 404, as it did before the default route existed" narrates the change.
  - **Request:** state the empty-responses case in the header, and drop the "as it did before" clause.
- **`main.go:72–75` (needs two reads, substantive).**
  - "so that a caller that encodes a value in the path differently from one that does not can be told apart" stacks two relative clauses (`english-developer-style` §4, stacked relative).
  - **Request:** "so that two requests whose paths differ only in how a value is encoded, for example `a%2Fb` and `a/b`, are told apart."
- **`build/authz-agent-transfer/Dockerfile:25–31` against `profile.jq:1` (contradictory, substantive).**
  - The Dockerfile says the user files "hold no first name, last name, or email". The `profile.jq` header says the function keeps any field a user declares.
  - The Dockerfile also says the function fills in "the values these users have on the stand the goldens were recorded on". `testdata/realm/` holds only a README, so no file exists to check that against. The `R29LevelM2M` example is a naming rule applied to an invented username.
  - The sentence is also a long run-on.
  - **Request:** say the function fills only the missing fields by a naming rule. Name the one real user that rule was checked against, or drop the claim of matching the recorded stand. Split the sentence.
  - The same claim is repeated in `test/parity/README.md` ("they have on the stand the goldens were recorded on") and `helm-templates/authz-test-stand/README.md`. One finding covers all three.
- **`docs/local-integration-tests.md`, `e2e-harness` row (contradicts `test/k8s/README.md`, substantive).**
  - The docs row says `e2e-harness` installs "the suite Job" and "waits until they are Ready".
  - `test/k8s/README.md` ("installing the stand does not start it") and the chart's `suite.yaml` (a `helm.sh/hook: test` hook) say the Job is not installed or started by the harness.
  - **Request:** drop "and the suite Job" from that row.
- **`helm-templates/authz-test-stand/values.yaml:7–8` (incomplete list, substantive).**
  - The `TAG` comment lists "pip-stub, authz-parity-suite, and tenant-manager" as the images it covers.
  - The e2e values also use it for `local/authz-runtime-suite`.
  - **Request:** say it covers every image the chart takes from `imageRepository`.
- **Terms (taste).**
  - The base calls the thing "harness" (`e2e-harness`, `test/k8s/README.md`). The change adds "test stand" and "stand", used for the same thing and sometimes for a deployment outside kind. The chart README defines it, so it is not a coinage.
  - I prefer one word, or a first sentence that says "stand" is the fixture the harness installs. Expect this to be declined.
- **Inline comments restating a callee, and unexplained expressions: none.**

## Item 2: Claimed cases covered

No commit claims a Go test by name. I took cases from the messages and the test comments.

| Claimed case | Test or check |
| --- | --- |
| Unrouted path gets the default answer | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` |
| Routed path keeps its own answer | `…/a routed path keeps its own answer` |
| Unrouted path with no default stays 404 (pip-mock and entitlements-mock "behave as they did") | `…/an unrouted path without a default route is 404` |
| Empty default route gives 404 | `…/an unrouted path with an empty default route is 404` |
| Route with no responses falls through to the default route | `…/a routed path with no responses gets the default answer` |
| Route with no responses falls through "or to 404" | **No test.** It needs `routed = []pipResponse{}` with `defaultResponses = nil`. This is the case that used to index at -1. |
| Default route answers in sequence | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| Header precedence: rules first, then path routes, then the default route | **No test.** No case has a matching rule and a default route together. |
| `/pip-stub/configure` accepts the path `*` | **No test.** The tests write `routes[defaultRoute]` directly and never call `handleConfigure`. |
| `requestUri` is recorded as sent | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| Every Pod and container carries the restricted-PSS fields; Keycloak is the only writable root filesystem; `/tmp` emptyDir on the suite Job; `app.kubernetes.io` labels with `app:` selectors; each part off by default; realm checksum restarts the Pod | **No assertion.** `helm lint` only checks that the chart renders, and `test/scripts/test-chart-render.sh` does not mention the chart. My own render shows the fields on 5 of 5 (e2e) and 4 of 4 (parity) workloads, so the template is right today. Nothing in CI would catch a regression. |
| "starts in a namespace that enforces `restricted`" | **Not run.** The harnesses create their namespaces with `--create-namespace` and no `pod-security.kubernetes.io/enforce` label. |
| `make test-stand-files` generates the files; `jq` rejects a user declared twice; the profile function fills the profile fields | The CI `chart` job runs the generation. `testdata/realm/` holds no user file, so the merge, the duplicate check and `profile.jq` run on nothing. |
| `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` set the wait | No run. See Item 3. |
| `make e2e-down` once clears the "invalid ownership metadata" failure | No run. See Item 3. |

**Commands the change tells someone to run:**

| Command | Promised outcome | Form that runs |
| --- | --- | --- |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` (chart README step 3) | Logs are readable after `helm test`; `--logs` prints nothing on Helm 4.3.1 and fails on Helm 3.22.1 with the quoted text | None. The Makefile runs `helm test` in the background with `-n`/context and a polling `kubectl logs -f`. |
| `helm … upgrade authz-test-stand … --reuse-values --set suite.env.RUNTIME_SUITE_RUN=… --set-string suite.env.FULL_RUNTIME_SUITE=false`, then `make e2e-suite` (`docs/local-integration-tests.md`) | The subset runs | None |
| `make e2e-down`, then `make e2e` | Removes the ownership error | None |
| `make e2e-suite E2E_SUITE_TIMEOUT=<longer>` | The suite outlasts 15 minutes | None |

- **Finding, substantive.**
  - The outcome of the first command depends on the Job being kept after the test and on how each Helm version handles Job hooks. The chart does set `before-hook-creation`, so the Job is kept.
  - The two quoted Helm behaviors cannot be checked offline. The local Helm is 4.3.0, and neither 4.3.1 nor 3.22.1 is installed.
  - **Request:** one recorded run of the README form on each supported Helm version, or the README reduced to the form CI runs.
- **Finding, substantive: the `tenantManager` chart value and the new parity users are unexercised.**
  - The Dockerfile's merge path and its duplicate and profile checks have no run on any input.
  - **Request:** one fixture user file with a repeated username, run through the `jq` steps, with the profile-fields case beside it.
- **Claims the other way.**
  - **`test/svt/common/compose/docker-compose.yml` (substantive).** The Keycloak image moves from `26.0` to `26.3.5@sha256:…`. No commit sentence claims it, and it changes the version a different suite runs. **Request:** claim it in a sentence with the run that checks it, or move it to its own change.
  - **`test/k8s/parity/idp-seed/parity-realm.json` (substantive).** The file gains 318 lines: 8 users (6 to 14), 5 clients (2 to 7), the roles `ROLE_MT_READER` and `ROLE_MT_ADMIN`, and a `parity-level-claim` mapper. The message claims only "a second tenant realm, parity-mt-b". **Request:** a sentence that claims these additions, with the cases that use them.

## Item 3: Boundaries, partitions, and the negative control

- **Substantive: a longer suite deadline still fails at 10 minutes.**
  - Limits on the same work:
    - `-test.timeout 600s`, fixed in `suite.args` of `values.yaml` and `test/k8s/test-stand-values.yaml`. The parity values use the default args.
    - `suite.activeDeadlineSeconds` (900).
    - `helm test --timeout` (`E2E_SUITE_TIMEOUT`, 15m).
    - The `kind-e2e` and `kind-parity` CI job `timeout-minutes: 30`.
  - If someone raises `activeDeadlineSeconds` and `E2E_SUITE_TIMEOUT` as the Makefile comment says, the Go test binary still exits at 600s. The commit's stated defect (a suite fails at 15m while its Job keeps running) is not fixed for any suite that runs past 10 minutes.
  - Defaults: the inner limit (600s) does fire first, which is right.
  - The wait also starts before the Job's deadline clock: `helm test` deletes the previous Job first, and the Job's deadline starts at its creation. The Makefile says `$(4)` is "no shorter than" the deadline, and the chart README says "at least as long as". Equal values let Helm give up first.
  - In CI a raised value also runs into the 30-minute job limit: 10m harness wait, two 5m installs and the suite wait add up to 35m in a failing run.
  - **Request:** derive `-test.timeout` from `activeDeadlineSeconds` (for example a chart-built default arg), make the Helm wait longer than the deadline, and run the case with the deadline set just past 600s.
- **Substantive: the new suite wait fails later and prints less.**
  - Most common fault: the image is not in the cluster (`ErrImageNeverPull`). The docs troubleshooting table lists it.
    - **Old:** `kubectl wait --for=condition=Ready pod … --timeout=3m` failed in about 3 minutes with kubectl's "timed out waiting" error.
    - **New:** `wait --for=create` passes at once. Then the loop polls `kubectl logs` up to 90 times at 2s, with its output discarded, so about 3 minutes pass and nothing is printed. Then `logs -f` fails with the waiting-to-start message. Then `wait $helm_pid` blocks until `helm test` ends. A Job that never starts runs to its 900s deadline or the 15m Helm timeout, so the failure comes after about 15 minutes.
  - Slowest single attempt: `wait --for=create` is bounded by 2m and the loop by 180s plus up to one `kubectl logs` call. The final `helm test` wait is the long one.
  - No sentence in the commit accepts the later failure.
  - **Request:** run the missing-image fault on the new target and record its time and output. Bound the whole wait to the old 3-minute limit for a Pod that never starts, for example by keeping a `Ready` or started check before `logs -f`, and print the old message.
- **Substantive: no run starts from the state an older `make e2e` left behind.**
  - The commit and both READMEs document `make e2e-down` as the remedy for `exists and cannot be imported into the current release: invalid ownership metadata`.
  - No test or run started from objects created by the base commit's `kubectl apply` and then installed the chart over them, and the message text is quoted rather than shown from a run.
  - **Request:** one recorded run from the base commit's harness through the new install and the remedy.
- **Pass-through values: none.**
  - `E2E_HELM_ARGS` now reaches a third chart. The top-level keys the stand chart shares with the agent chart are `TAG` and `IMAGE_PULL_POLICY`. The documented `--set IMAGE_PULL_POLICY=Never` means the same to both. A `--set TAG=<x>` points the stand at `local/pip-stub:<x>` (confirmed in the render), but it would equally break the agent's `local/authz-agent:<x>`, which `e2e-images` does not build either.
- **Boundaries and control for the pip-stub change.** The control (unrouted path without a default route gives 404) is present and its expectation holds on the base. The missing partitions are the two named under Item 2: routed path with no responses and no default route, and rule match with a default route present. Both belong to the rule the fix broke ("a path is answered by its own route when it has responses, else by the default route, else 404"). **Request:** add both as cases, one new row for the first and one test for the second.
- **Item 3a (level and placement).**
  - The pipstub tests sit beside the existing ones and share `resetState()`. They need no server.
  - The chart behaviors in Item 2 are observable with `helm template` alone. The right place is `test/scripts/test-chart-render.sh`, which the CI `chart` job already runs. Covering them only on kind is a finding.

## Item 4: Names by content, not by position

None. The test cases are named by content. I found no `case 3`-style ids and no "see below".

## Item 5: The failure report

None. All three Go tests report operands through `t.Errorf` with got and want (`GET %s = %d %s, want %d %s`, `statuses of /a, /b, /a = %v, want %v`, and the `requestUri`/`path` pair), and the subtests have content names. The comment above the first test retells its case names, which is taste at most.

## Item 6: What the writer says it verified

Neither the commit messages nor the tests carry a red run on the base commit or a mutation verdict for the pipstub tests. The messages also record no run of the chart on a cluster (restricted namespace, `helm test`, the new waiting loop). I did not run the suite to supply it.

## Item 7: Siblings of the change

- **`README.md:59` (substantive).** "CI builds both via `.github/docker-dev-config.json`" still counts two images. The config now lists five, and the change edited the next sentences but not this one. **Request:** name all five or say "builds the images it lists".
- **Members added to sets.**
  - `.github/docker-dev-config.json` and `.qubership/docker.cfg` both gained all three images, and the release workflow comment was updated.
  - `.gitignore` and `.dockerignore` carry `files/`.
  - The CI lint step covers both harness values files.
  - `E2E_LOCAL_DEPLOYMENTS` and the `.PHONY` list are consistent.
- **Helper call sites.** `flattenHeaders`, `counters`, and `routes` are used only inside `pipstub/main.go`, and `counters` is reset together with the other state. The new `requestUri` key is read by no Go consumer under `test/` (`git grep` for `RequestURI` finds only `pipstub`).
- **Same-symptom paths.** The troubleshooting row for the ownership error names both `make e2e-harness` and `make parity-harness`, and the remedy covers the whole cluster, so both targets are handled. The README `--logs` remedy names both Helm versions.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Header and `defaultRoute` comment omit the empty-responses fall-through; "as it did before" narrates | Substantive | `test/integration/pipstub/main.go:30–38`, `:122` | 1 |
| `RequestURI` comment needs two reads | Substantive | `test/integration/pipstub/main.go:72–75` | 1 |
| Dockerfile says user files hold no profile fields, `profile.jq` keeps declared ones; unverifiable "values on the recorded stand" | Substantive | `build/authz-agent-transfer/Dockerfile:25–31`, `profile.jq:1`, `test/parity/README.md`, chart `README.md` | 1 |
| Docs row says the harness installs and waits for the suite Job | Substantive | `docs/local-integration-tests.md` (`e2e-harness` row) | 1 |
| `TAG` comment omits the runtime suite image | Substantive | `helm-templates/authz-test-stand/values.yaml:7–8` | 1 |
| "stand" and "harness" name the same thing | Taste | `Makefile`, chart `README.md`, `docs/local-integration-tests.md` | 1 |
| No test for routed-empty with no default; rule beats default; `*` via configure | Substantive | `test/integration/pipstub/main_test.go:216–285` | 2, 3 |
| Chart security context, labels, selectors, off-by-default and checksum restart have no render assertion; no restricted-namespace run | Substantive | `helm-templates/authz-test-stand/templates/`, `test/scripts/test-chart-render.sh` | 2, 3a |
| Dockerfile merge, duplicate check and profile function run on no input | Substantive | `build/authz-agent-transfer/Dockerfile:34–45` | 2 |
| README log command and subset command have no running form on the supported Helm versions | Substantive | `helm-templates/authz-test-stand/README.md` step 3, `docs/local-integration-tests.md` | 2 |
| Keycloak bump in the compose file is unclaimed | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| `parity-realm.json` gains users, clients, roles and a mapper beyond "a second tenant realm" | Substantive | `test/k8s/parity/idp-seed/parity-realm.json` | 2 |
| `-test.timeout 600s` and the equal Helm wait defeat a longer deadline | Substantive | `helm-templates/authz-test-stand/values.yaml:~92–97`, `test/k8s/test-stand-values.yaml` args, `Makefile` `run-suite` | 3 |
| New suite wait fails after about 15 minutes with less output (old: about 3 minutes) | Substantive | `Makefile` `define run-suite` | 3 |
| No run from state an older `make e2e` left | Substantive | `test/k8s/README.md`, `docs/local-integration-tests.md` | 3 |
| No red-run or mutation evidence stated | Substantive | commit messages | 6 |
| `README.md` still says CI builds "both" images | Substantive | `README.md:59` | 7 |

Checks I could not do: the drift script printed nothing, so I found the changed members myself. There was no cluster, Docker, or Helm 3 here, so the runs asked for under Items 2 and 3 are requests, not results I produced.
