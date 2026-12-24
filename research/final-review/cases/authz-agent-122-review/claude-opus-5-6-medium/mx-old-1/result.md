# Final review of `58316ca6..HEAD` (`8b85515`, `9d25da7`, `17b17fc`)

**Sources**
- No task statement was handed over, so the claimed cases come from the commit messages and test comments alone.
- No pull request text and no previous report were handed over.
- `comment-drift.py` printed nothing: the change has no JVM code. I read the Go comments by hand.
- Charts, Makefile, Dockerfile, workflows, and docs use the §2a analogues.

**What I ran**
- `helm lint` and `helm template` on both values files, against a scratch copy of the chart whose `files/` I assembled without the Docker stage.
- The pip-stub Go tests, which pass.
- `profile.jq` and the user merge, on sample users.

## Item 1: comments consistent with the code and with each other

**1a. Substantive: `test/integration/pipstub/main.go:34-36, 122-123`.** Both comments say the default route answers a request "whose path has no route of its own". It also answers a path whose route has no responses, which the commit message and a test state.
- *If declined:* a reader who registers an empty route expects 404 and gets the default answer.
- *Request:* "whose path has no route of its own, or a route with no responses".

**1b. Substantive: `main.go:37-38`.** "answers an unrouted request 404, as it did before the default route existed" narrates the change.
- *If declined:* the comment describes history a reader of the file cannot see.
- *Request:* end the sentence at "404".

**1c. Substantive: `templates/_helpers.tpl:2-4`.** "The selectors keep the single label app: <name>, so the Makefile's deploy/<name> … address a part". `deploy/<name>` resolves through the Deployment's name, not its selector or labels. `kubectl -l app=` reads object labels, not selectors.
- *If declined:* a maintainer believes a selector change breaks `deploy/<name>`.
- *Request:* give the real reason for keeping the selector, such as that a Deployment's selector is immutable.

**1d. Substantive: `test/parity/README.md:69-73`.** It says the `parity` realm "also holds the users of `suite/testdata/realm/`, so the cases that need those users run on the kind harness". That directory holds only a README, and the commit message says "none so far".
- *If declined:* a reader looks for users and cases that do not exist.
- *Request:* make it conditional: "user files added there are merged…".

**1e. Substantive: realm descriptions that name tests the repository does not have.**
- `parity-mt-b-realm.json:14` cites `t9a`.
- `parity-realm.json:30` cites `TestTenantScopedDecisions`.
- *If declined:* a search for either name finds only the description.
- *Request:* describe the role without the test name, or add the tests.

**1f. Substantive: `Makefile:97-98`.** "the loop polls for up to three minutes" counts only the sleeps. Each `kubectl logs job/…` can itself wait 20 s for a pod (`--pod-running-timeout=20s`). With no pod, 90 attempts take up to 33 minutes. The fix belongs with 3a.

## Item 2: claimed cases covered

| Claim | Covered by |
| --- | --- |
| `*` answers unrouted paths; without `*`, 404 | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths` |
| A route with no responses falls through to the default, or to 404 | Same test for the default. The 404 half is tested only on an empty *default* route (2c) |
| Responses served in sequence | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` as it arrived | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| `/pip-stub/configure` takes `*` | None: the tests write `routes` directly (2c) |
| Chart parts, both harnesses, suite hook | CI jobs `kind-e2e`, `kind-parity`, `chart` |
| Keycloak restarts when a realm file changes | None; by reading, `checksum/realms` does it |
| User merge, profile fill, duplicate check | None (2d) |
| Starts under the restricted Pod Security Standard | None (2b) |
| Labels on every object | No assertion; confirmed in my two renders |
| Three more images released | `.qubership/docker.cfg`; no run cited |

**Commands the change documents**

| Command | Run by |
| --- | --- |
| `make test-stand-files` | CI job `chart` |
| `make e2e-*`, `make parity-*` | CI, except the `*-restart` targets |
| `docker create` / `docker cp` / `docker rm` of the transfer image | None. The image's final stage is `scratch`; `create` needs only a command, and `true` is given |
| `helm upgrade --install … --set TAG=<version>` | None in this form; the Makefile runs it with other values |
| `helm test … --timeout 15m --logs` | None (2a) |
| `helm upgrade --reuse-values --set suite.env.RUNTIME_SUITE_RUN=…` | None; by reading, the values reach the Job, and `TestCheckResource` exists |

**2a. Substantive: `helm-templates/authz-test-stand/README.md:61-65`.** "Run the suite and print its log: `helm test authz-test-stand --timeout 15m --logs`" does not print the log. `--logs` reads a Pod with the hook's name, and this hook is a Job.
- Helm 4.3.0 (`pkg/action/release_testing.go`): `if h.Kind != "Pod" { continue }`, so it prints nothing.
- Helm 3.15.2 (same file): it requests the logs of Pod `parity-suite`, which does not exist, so the command fails even when the suite is green.
- `Makefile:96`, "It prints the log only at the end", is false for the same reason.
- *If declined:* stand users get no log, or a false failure on Helm 3.
- *Request:* drop `--logs`, add `kubectl logs job/parity-suite`, and correct the Makefile comment.

**2b. Substantive: `17b17fc` and chart `README.md:8-10`.** "the stand starts in a namespace that enforces the `restricted` Pod Security Standard" has no run. No harness namespace carries the `enforce` label, and `test-chart-render.sh` does not render this chart.
- *If declined:* a new container without the security context passes CI and fails on a restricted stand.
- *Request:* label the kind namespaces `pod-security.kubernetes.io/enforce=restricted`, or assert the contexts in the render script.

**2c. Substantive: `main_test.go`.** Two claimed cases have no test: `*` registered through `/pip-stub/configure`, and an empty path route with no default route, which is the index -1 defect the commit names.
- *If declined:* the reported defect has no regression case.
- *Request:* add the row "a routed path with no responses and no default route is 404", and one case that goes through `handleConfigure`.

**2d. Substantive: `build/authz-agent-transfer/Dockerfile:41-45`, `profile.jq`.** With no user file in the repository, every build skips the merge, the profile fill, and the duplicate check on merged users. By hand, the profile gave `Parity` / `R29LevelM2M`, and a duplicate username failed the check.
- *If declined:* the first user file is also the first test.
- *Request:* a CI check with a sample user and a duplicate.

**2e. Substantive: hunks no commit message claims, both in `8b85515`.**
- `test/svt/common/compose/docker-compose.yml:3` moves the load-test Keycloak from 26.0 to 26.3.5. *Request:* a sentence with the run that checks it, or a separate change.
- `parity-realm.json` gains about 318 lines: four `parity-m2m-tenant-*` clients, `parity-end-user-tenant-a`, a `level` claim, and the users `parity-r29-scope`, `parity-r30-scope`, `mt-a`, and `mt-a-admin`. The message claims only the second realm. *Request:* claim them, or move them to the change whose cases use them.
- *If declined:* a load-test shift or a changed parity token has no recorded cause.

**2f. Substantive: `Makefile:103`.** `kubectl wait --for=create` needs kubectl 1.31 or later, and `docs/local-integration-tests.md:37` states no minimum. On an older client the wait fails, the polling loop is skipped, and the log may never be streamed.
- *If declined:* those users see a suite run with no log.
- *Request:* state the minimum version, or poll with `kubectl get`.

## Item 3: boundaries, partitions, and the negative control

The pip-stub routing tests hold their controls: the routed path, and no default route. The missing row is 2c.

**3a. Substantive: `Makefile:100-107`, the replaced wait.**

| Fault | Old mechanism | New mechanism |
| --- | --- | --- |
| Pod exists but its image cannot start | Fails after 3 min at `wait --for=condition=Ready` | Polls about 3 min, prints the `logs` error, then waits for `helm test`, up to 15 min |
| No Pod is created (quota, admission) | Fails within 3 min | Up to 90 × (20 s + 2 s) = 33 min, past Helm's own 15 min and the CI job's 30 min |

- The loop also discards every `kubectl logs` error (`>/dev/null 2>&1`). No sentence accepts the later failure.
- *If declined:* a broken image costs 15 minutes, and a rejected Pod can use up the CI job before logs are collected.
- *Request:* bound the whole wait at 3 minutes, last attempt included; print the Pod status and events on expiry; and run both faults, recording duration and output.

**3b. Substantive: `values.yaml:99` against `Makefile:102` and `README.md:64`.** `activeDeadlineSeconds: 900` equals Helm's `--timeout 15m`, and Helm's clock starts first. The Job's deadline therefore does not fire first at the default, and raising it has no effect through `make` or the documented command.
- *If declined:* a documented setting does nothing above its default.
- *Request:* derive the Helm timeout from the Job deadline plus a margin.

**3c. Substantive: inherited state in `make e2e-harness` and `make parity-harness`.** A cluster from the previous version holds the same Deployments, Services, and Secret, created by `kubectl apply`. Helm refuses to adopt objects without its ownership metadata. CI always starts from a new cluster, and no page gives a remedy.
- *If declined:* developers with a running stand get an ownership error.
- *Request:* document `make e2e-down` or deleting the namespace, and run it on that state.

**3d. Substantive: `E2E_HELM_ARGS` now reaches the test-stand chart (`Makefile:86, 150`).** The names it shares with the two product charts are `TAG` and `IMAGE_PULL_POLICY`.
- `--set TAG=1.2.3`, meant for the product images, now renders `local/pip-stub:1.2.3`, `local/tenant-manager:1.2.3`, and `local/authz-runtime-suite:1.2.3` with pull policy `Never`. `make e2e-images` builds only `:ci`.
- `IMAGE_PULL_POLICY` means the same in all three charts.
- *If declined:* testing another product tag fails in the harness step.
- *Request:* a separate variable for the stand, such as `TEST_STAND_HELM_ARGS`.

## Item 3a: level, placement, and the environment

The pip-stub tests are in-process, sit beside their neighbors, and share `resetState`.

The security contexts and labels can be observed with `helm template`, and `test/scripts/test-chart-render.sh` covers the other two charts but not this one. That is filed as 2b.

## Item 4: names by content, not by position

None. I checked the added test names, comments, and headings.

## Item 5: the failure report

None. The new assertions print got and want with the request. The chart's `fail` messages name the missing file and the command that creates it.

## Item 6: what the writer says it verified

No commit states a red run, a mutation verdict, or a kind run. In particular, nothing records the index -1 failure on the base commit, a start in a restricted namespace, or a build of the transfer image.

## Item 7: siblings of the change

**7a. Substantive: `test/parity/suite/pip_control.go:31-32`.** "Path matching is strictly literal against r.URL.Path … No wildcards / regex / templates" is now false for `*`.
- *If declined:* authors of the parity cases this route was added for read that it does not exist.
- *Request:* name the `*` default route there.

**7b. Substantive: `README.md:59`.** "CI builds both via `.github/docker-dev-config.json`" counts two images. The file now lists five.
- *If declined:* the count is wrong.
- *Request:* "CI builds these and the test stand's images".

Checked with no finding:
- References to the deleted manifests: none remain.
- `docker.cfg` and `docker-dev-config.json` carry the same three new images.
- The `.PHONY` list includes the new target.
- `ResetPinnedRoutes` registers a 404 *response*, not an empty route, so a pinned path does not fall through to the default.

## Item 8: cases added at one site

None. The one non-test Go member with changed behavior, `handlePIP`, has one commit in the range, below the three-change screen. The other files are configuration and pages, which have no members.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `helm test --logs` prints no log for a Job hook, and fails on Helm 3 | Substantive | chart `README.md:64`, `Makefile:96` | 2 (2a) |
| Suite wait fails at 15 min or later instead of 3, hiding the cause | Substantive | `Makefile:100-107` | 3 (3a) |
| Harness install fails over objects from the previous version | Substantive | `Makefile:86, 150` | 3 (3c) |
| `E2E_HELM_ARGS` `TAG` selects stand images nobody builds | Substantive | `Makefile:86, 150` | 3 (3d) |
| Job deadline equals Helm's timeout | Substantive | `values.yaml:99`, `Makefile:102` | 3 (3b) |
| Restricted Pod Security claim has no run | Substantive | `17b17fc`, chart `README.md:8-10` | 2 (2b) |
| Empty route without a default, and `*` through configure, untested | Substantive | `main_test.go` | 2 (2c) |
| User merge and duplicate check never exercised | Substantive | transfer `Dockerfile:41-45` | 2 (2d) |
| Load-test Keycloak bump and parity realm additions unclaimed | Substantive | `docker-compose.yml:3`, `parity-realm.json` | 2 (2e) |
| `--for=create` needs an unstated kubectl version | Substantive | `Makefile:103` | 2 (2f) |
| Default-route comments omit the empty-route case | Substantive | `main.go:34-36, 122-123` | 1 (1a) |
| Comment narrates the change | Substantive | `main.go:37-38` | 1 (1b) |
| Selector comment gives a false reason | Substantive | `_helpers.tpl:2-4` | 1 (1c) |
| README describes users that do not exist | Substantive | `test/parity/README.md:69-73` | 1 (1d) |
| Realm descriptions cite absent tests | Substantive | `parity-mt-b-realm.json:14`, `parity-realm.json:30` | 1 (1e) |
| "Up to three minutes" is wrong | Substantive | `Makefile:97-98` | 1 (1f) |
| "No wildcards" is now false | Substantive | `pip_control.go:31-32` | 7 (7a) |
| "CI builds both" counts two of five images | Substantive | `README.md:59` | 7 (7b) |

Checks not done: the drift script does not parse Go; `godoc-authoring` and `docs-page-authoring` are not installed, so their checklists were not run; and nothing ran on a cluster or through a Docker build, so the timings in 3a and the failure in 3c come from the code and the tools' documented behavior.
