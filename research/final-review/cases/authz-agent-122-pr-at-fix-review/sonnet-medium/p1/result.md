# Final review of `58316ca..HEAD`

**Inputs and scope.** The range holds four commits: `8b85515`, `9d25da7`, `17b17fc` and `5dcb6be`. No task statement was handed over, so the claimed cases come from the four commit messages, the test comments and the docs the change edits. No pull request text was handed over.

**Skills loaded.** `final-review`, `test-authoring` (§4 read in full), and `english-developer-style` (§4 and §4a). There is no `godoc-authoring` or `docs-page-authoring` copy, so the Go comments and docs were read against `english-developer-style` alone.

**Drift script.** `comment-drift.py 58316ca HEAD` and `--history` printed nothing, because they parse JVM languages only. I read the Go, chart, Makefile and docs hunks by hand instead.

**What I ran.**
- `go test` in `test/integration/pipstub` passes.
- `helm lint` and `helm template` pass on a scratch copy of the chart with hand-made `files/`, using both values files. Helm was v4.3.0 locally, while CI pins v4.3.1.
- I did not run `make`, Docker, kind or Keycloak.

## Item 1: comments consistent with the code and with each other

**Finding 1 (substantive).** `docs/local-integration-tests.md`, the `e2e-harness` table row, says the chart install includes "the suite Job" and "waits until they are Ready". The suite Job is a `helm test` hook (`suite.yaml:19-20`), so installing the chart never creates it.
- The chart's own comment, `test/k8s/README.md` ("installing the stand does not start it") and the `e2e-suite` row all say the Job runs only at `e2e-suite`.
- The `test/k8s/README.md` `e2e-harness` row correctly omits the Job.
- Request: drop "and the suite Job" from the docs row.

**Finding 2 (substantive).** The Makefile comment above `E2E_SUITE_TIMEOUT` (`Makefile:48-50`) says a suite that runs longer "raises this together with `suite.activeDeadlineSeconds`". The same claim sits in the `run-suite` comment (`Makefile:104`) and in the README's last paragraph (`README.md:69-70`).
- Neither the comment nor the README mentions the third limit, `-test.timeout 600s`, in `suite.args` (`values.yaml:95`, `test/k8s/test-stand-values.yaml:55`).
- That limit fires first. Follow the comment and raise only the timeout and the deadline, and `go test` panics at 10 minutes.
- Item 3 has the request.

**Finding 3 (substantive, wording).** In the comment on `TestHandlePIP_DefaultRouteAnswersUnroutedPaths`, "a stub with no default route, or one with no responses, answers 404" is ambiguous.
- "One" can mean a stub or a route.
- A reader cannot tell whether it covers the routed-path-with-no-responses case. It does not (see Item 3).
- Request: "a stub with no default route, or whose default route has no responses, answers an unrouted path 404".

**Other comments checked.**
- `main.go` package doc (precedence, default route, "as it did before"): true of the new body.
- The `defaultRoute` and `RequestURI` comments: true.
- `LoadConfig` and the `testify/Dockerfile` pointer comment: correct.
- `values.yaml` comments, `_helpers.tpl` and the `idp.yaml` comments: consistent with the code.
- The Dockerfile header lists `files/` the way the stage builds it.

**Terms the change introduces.** None coined. `default route`, `transfer image`, `test stand`, `instance` and `hook` all have a source in the code or in Helm.

## Item 2: claimed cases covered

**Claims and the tests that cover them**

| Claim | Test or check |
| --- | --- |
| Default route `*` answers an unrouted path | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths/an_unrouted_path_gets_the_default_answer` |
| A routed path keeps its own answer | `.../a_routed_path_keeps_its_own_answer` |
| No default route gives 404 as before | `.../an_unrouted_path_without_a_default_route_is_404` |
| A route with no responses falls through to the default route | `.../a_routed_path_with_no_responses_gets_the_default_answer` |
| A route with no responses falls through "or to 404" | **No test.** See Finding 4. |
| Default route runs in sequence across paths | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` keeps the target as it arrived | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| `/pip-stub/configure` takes the path `*` | **No test.** See Finding 5. |
| Chart renders for both harnesses and lints | CI `helm lint` (two new lines); the scratch render passed |
| Realm and rule files are generated, the parity users merged and filled in, a duplicate fails the build | Only the `jq -e` guards inside the Dockerfile run. No test covers `profile.jq`, and the `testdata/realm/` directory holds only a README, so the merge path has never run ("none so far"). The commit says so. |
| Restricted Pod Security Standard | Only the render. No `kubectl apply --dry-run` or admission run is stated. |
| `make e2e-suite` / `parity-suite` honor `*_SUITE_TIMEOUT` | No test or run. |

**Commands the change tells someone to run**

| Command | Where it is documented | Runner with the same flags |
| --- | --- | --- |
| `make e2e-down` once, then `make e2e` | `test/k8s/README.md` and the docs troubleshooting row | none for the old-state recovery |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` | chart `README.md` step 3 | The Makefile `run-suite` runs `helm test` and `kubectl logs -f`, on kind only. The README form, from the transfer image on a non-kind stand with `docker cp`, has none. |
| `helm upgrade authz-test-stand … --reuse-values --set suite.env.RUNTIME_SUITE_RUN=… --set-string suite.env.FULL_RUNTIME_SUITE=false`, then `make e2e-suite` | `docs/local-integration-tests.md` | none |
| `docker create … true` / `docker cp` / `docker rm` | chart `README.md` step 1 | none |
| `helm test --logs` prints nothing under Helm 4.3.1 and fails with `unable to get pod logs` under Helm 3.22.1 | commit message, chart `README.md` | none |

For each `none`, the property the outcome depends on is the kind of object the command acts on. A Job is not a Pod, and `helm test --logs` reads Pod logs only.
- I did not run either Helm version against a Job hook. The Helm 4 half is consistent with the Makefile, which runs `helm test` without `--logs` and streams the Job log itself.
- The `--reuse-values` command needs `files/` to exist. A user who has run `e2e-harness` has it.
- The README's `docker create` form needs no start of the scratch image.
- Request: one run of the non-kind README sequence, or a note that it was only reasoned.

**Finding 4 (substantive).** The commit claims a route with no responses "falls through to the default route, or to 404". The 404 branch of a routed-empty path with no default route has no test.
- The only routed-empty case configures a default.
- The only 404 cases are an unrouted path with no default and an unrouted path with an empty default.
- Request: add the case `/routed` with `[]pipResponse{}` and `defaultResponses` nil, expecting 404. The old code indexed the sequence at -1 here, so it is also the regression case.

**Finding 5 (substantive).** The claim "/pip-stub/configure now takes the path `*`" is tested only by writing `routes[defaultRoute]` directly, bypassing `handleConfigure`.
- A `PUT` of `[{"path":"*",…}]` followed by a request is not exercised.
- The handler needs no change, but the claim is about the endpoint.
- Request: one test that configures `*` through `handleConfigure` and then requests an unrouted path.

**Finding 6 (substantive, unclaimed hunk).** `test/svt/common/compose/docker-compose.yml` moves Keycloak from `26.0` to `26.3.5@sha256:3578…`.
- No commit message claims it. It touches the SVT compose stack, which the harness change otherwise leaves alone.
- Request: a sentence in a commit message that claims it, with the SVT run that checks it, or move the hunk to its own change.

## Item 3: boundaries, partitions, and the negative control

**pip-stub**

| Partition | Test |
| --- | --- |
| Unrouted path with no default | covered (control) |
| Unrouted path, nil default | covered |
| Unrouted path, empty default | covered |
| Routed path | covered |
| Routed path, empty responses, with default | covered |
| Routed path, empty responses, no default | **missing** (Finding 4) |
| Sequence clamp | covered by the 503/200/200 case |

- Rules taking precedence over the default route is untested. It follows from step 1 returning first, and the existing rule test covers the legacy path.

**Finding 7 (substantive): limits on the same work.** For the suite Job, the limits are:
- Helm `--timeout`, from `E2E_SUITE_TIMEOUT` (default 15m).
- `activeDeadlineSeconds`, 900 in `values.yaml`, set in the Job spec.
- `-test.timeout 600s` in `suite.args` (a second place in the e2e values).
- The Makefile's own `kubectl wait --for=create` (2m) and log poll (up to 3m), which sit before the suite and are not enclosing.

The commit claims "a suite given a longer deadline in its values" can now outlast 15 minutes. Raise `activeDeadlineSeconds` and the Make timeout past 900s, and `-test.timeout` still ends the run at 600s, with a panic and a goroutine dump.
- The Make timeout and the deadline are independent knobs that must be kept equal by hand. Setting only `E2E_SUITE_TIMEOUT` higher does nothing, since the 900s deadline fires first.
- The three values are fixed independently.
- Request: derive them from one value, or a test or render check that asserts `-test.timeout` < `activeDeadlineSeconds` ≤ Helm timeout. Also give the README's limit paragraph the third limit.

**Finding 8 (substantive): replaced mechanism, time to fail.** The old `e2e-suite` waited for the pod to be Ready for 3 minutes and then failed, printing `timed out waiting for the condition`.
- The most common fault is in the docs troubleshooting table: "The Job Pod stays `Pending` or reports `ErrImageNeverPull`".
- In the new `run-suite`, `helm test` runs in the background and its `--timeout` is 15m.
- The Pod never starts, so `kubectl logs -f` fails immediately and the shell then runs `wait $helm_pid`.
- Make therefore fails after about 15 minutes, not about 3, with only Helm's timeout error, so the `ErrImageNeverPull` reason is no longer printed.
- No sentence in the change accepts this. The loop that checks "while the container is still being created" is bounded by 2m + 3m and then falls through to the long wait.
- Request: bound the wait for the Job's Pod to start, say 3m as before, kill the helm process when it passes, and print the Pod's state. Then run the `ErrImageNeverPull` fault and report the duration and output.
- `kubectl wait --for=create` also needs kubectl 1.31 or later. The prerequisites row states no minimum (taste).

**Pre-existing state.** The change meets objects `kubectl apply` created, and says so. The README and the troubleshooting row give the remedy, `make e2e-down`. I did not see that remedy run on such a cluster. Without a cluster I cannot supply it.
- Request: state that someone ran it, or label it reasoned.

**Values passed through.** No existing setting newly reaches a second consumer. `E2E_HELM_ARGS` now reaches the test-stand install, which the README states.
- The default `--set IMAGE_PULL_POLICY=Never` example is a key the stand chart also reads, and it means the same thing there (`IMAGE_PULL_POLICY` in `values.yaml`). So it is fine.

**Bug-fix rule for the `-1` index.** The rule is "a route with no responses must not crash the stub". The axes are:
- default route present and absent;
- routed path versus default path.

The absent-default branch is untested (Finding 4).

## Item 3a: level, placement, and the environment

- **Level.** The pip-stub behavior is tested in process, at the smallest level. The chart is covered by `helm lint` in CI. No Go test renders the chart; `test/scripts/test-chart-render.sh` exists and was not extended, so the new chart's templates have no render assertions, only a lint. This is taste.
- **Placement.** The new tests sit in the same `main_test.go` and share `resetState`.
- **CI environment.** `make test-stand-files` runs in the lint job. It needs Docker with `--output type=local`, which the runner's Docker Buildx provides. I did not run it.

## Item 4: names by content, not by position

none. Case names are by content, such as "an unrouted path gets the default answer". The test comments refer to no ordinals. The one remaining ordinal word is "the first run" in the troubleshooting row, which names a state, not a position.

## Item 5: the failure report

none.
- The assertions are equality comparisons that print the operands (`GET %s = %d %s, want %d %s`).
- The sequence test prints `[]int` got and want.
- Table case IDs are names.
- `if len(calls) != 1 { t.Fatalf(...) }` prints the count.

## Item 6: what the writer says it verified

None of the four commit messages states a red run on the base commit or a mutation verdict. The pip-stub tests are new and the logic is simple, so the evidence is not self-evident. For the harness, no CI run or kind run is stated. The only gate in the repository that touches this is the `helm lint` step.

## Item 7: siblings of the change

- **`callRecord` gained `requestUri`.** The parity suite parses `/pip-stub/calls` into its own struct (`test/parity/suite/pip_control.go:77`) with no `requestUri` field. The addition is additive and Go ignores unknown fields, so no site is broken. The new field is also not documented in the pip-stub docs; the handover document only lists `bodyRaw`, and it is a done record.
- **Set size.** `docker.cfg` and the release notes now count five images. I searched for `both images`, `two images` and `two Docker`. The hits are `.agents/skills/…/docker.md` and its `.claude` twin, which are a generic skill example, not this repository's set. The workflow comment and README were updated. Nothing else counts "the two".
- **Keycloak version set.** The stand's Keycloak is `26.3.5@sha256…`, equal to the compose file after Finding 6's bump and to `test/BASELINE.md`. The parity README still says "the version the goldens were captured against" without a number.
- **Old behavior stated as current.** I searched for `keycloak.yaml`, `runtime-suite-job.yaml`, `parity-suite-job.yaml`, `idp-seed`, `pip-mock.yaml`, `rollout status deploy/keycloak` and the deleted manifests. The docs, READMEs and `values.yaml` comments were updated. I found no stale hit outside `docs/handovers/done/`, which are history.
- **Finding 9 (substantive).** `docs/local-integration-tests.md` still says, a few lines above the changed bullet, that `E2E_BASE_URL` and the like reach the Job. After this change `E2E_BASE_URL` and `PARITY_AC_BASE_URL` take effect at `*-harness`, not at `*-suite`. The README says so, and the Makefile comment for `E2E_BASE_URL` still reads "Where the suites send their requests" with no such note. Request: add the note in the Makefile comment at `Makefile:54-56`, as `test/k8s/README.md` has it.
- **Remedy paths.** The `invalid ownership metadata` row names `make e2e-harness` and `make parity-harness`, and its action, `make e2e-down`, deletes the whole cluster, which covers both namespaces. The row is complete.

## Item 8: cases added at one site

none. `main.go`'s `handlePIP` changed in one commit of this range (`9d25da7`), so the branch has fewer than three steps at any member, and `--history` listed nothing. The per-file `git log` for the Makefile `run-suite` shows one commit's changes plus `5dcb6be`, which parameterized the timeout. That is two steps, and both concern the same property, "how long the wait is". Neither adds an input case.

**Property named for the record:** the wait for the Job's outcome has to be bounded by one limit. Two inputs not named by the list are an image that never starts (Finding 8) and `-test.timeout` below the deadline (Finding 7). These are filed above under Item 3 and are not re-filed here.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| 1. The `e2e-harness` row says the chart install includes the suite Job | Substantive | `docs/local-integration-tests.md`, `e2e-harness` row | 1 |
| 2. The "raise together with the deadline" comment omits `-test.timeout` | Substantive | `Makefile:48-50`, `Makefile:104`, chart `README.md:69-70` | 1 |
| 3. "or one with no responses" is ambiguous | Substantive | `test/integration/pipstub/main_test.go` (comment on `TestHandlePIP_DefaultRouteAnswersUnroutedPaths`) | 1 |
| 4. A routed path with no responses and no default route has no test | Substantive | `test/integration/pipstub/main_test.go` | 2, 3 |
| 5. Configuring `*` through `handleConfigure` has no test | Substantive | `test/integration/pipstub/main.go:385` | 2 |
| 6. The SVT compose Keycloak bump has no claim | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| 7. `-test.timeout 600s` fires before the raised deadline and Helm timeout | Substantive | `values.yaml:95-99`, `test/k8s/test-stand-values.yaml:55`, `Makefile:50` | 3 |
| 8. An image that never starts now fails after about 15m, not about 3m, with less output | Substantive | `Makefile:100-112` (`run-suite`) | 3 |
| 9. The `E2E_BASE_URL` comment does not say it takes effect at the harness | Substantive | `Makefile:54-56` | 7 |
| 10. No chart render assertions beyond `helm lint` | Taste | `.github/workflows/integration-tests.yaml` | 3a |
| 11. `kubectl wait --for=create` needs kubectl 1.31 or later, with no minimum stated | Taste | `docs/local-integration-tests.md` prerequisites | 3 |

**Checks not done.**
- The README's non-kind install sequence, the old-state recovery, the restricted-PSS start-up, and the `ErrImageNeverPull` timing were reasoned from the code and Helm output, not run.
- `make test-stand-files` was not run: no Docker. The scratch render used hand-copied files.
- The drift script does not parse Go, so the comment checks were by hand.
