# Final review of `58316ca..HEAD`

**Inputs.** No task statement was handed over. The claimed cases come from the four commit messages and the test class comments. The review ran with no Kubernetes cluster and no CI history.

**Skills loaded.** I loaded `final-review`, `english-developer-style`, and `test-authoring` from the supplied directory. I read the test-authoring headings I relied on only partly.

**Drift script.** I ran `comment-drift.py` on the range and it printed nothing. It parses only `.java`, `.kt`, `.kts`, `.groovy`, and `.scala` files (`comment-drift.py:29`). This change is Go, Helm, Makefile, and Markdown, so I read the changed comments by hand. Go's `pipstub/main.go` and `helpers.go`, the Makefile, the templates, and the READMEs are all covered that way.

**Checks I ran.**
- `go test` in `test/integration/pipstub` passes.
- `helm template` and `helm lint` of the chart pass with both values files, against stand-in `files/` that I made in the scratchpad.
- Both renders show `activeDeadlineSeconds: 900` and an emptyDir `sizeLimit: 256Mi`.
- Local Helm is v4.3.0. The change and CI use v4.3.1 and v3.22.1, so the Helm 3 and Helm 4 claims about `--logs` are unchecked here.

## Item 1: comments consistent with the code and with each other

**Finding 1 (substantive), `Makefile:100`.** The comment on `run-suite` says `helm test` "prints the log only at the end, so the log is streamed while it runs".
- The change's own README (`helm-templates/authz-test-stand/README.md:61`) and the HEAD commit say Helm prints no log for a Job. Helm 4 prints nothing, and Helm 3 fails only when `--logs` is passed.
- The Makefile does not pass `--logs`.
- The streaming loop is needed because Helm never prints the Job's log, not because it prints it late.
- **Request:** write "`helm test` prints no log of a Job hook, so the log is streamed while it runs."

**Finding 2 (taste), `test/integration/pipstub/main.go:36`.** "No request path is `*`" is not strictly true. An `OPTIONS *` request has the path `*`. Qualify it, or leave it, since a test stub is unlikely to receive one.

**Other comments.**
- The package comment's precedence line is consistent with the code, including the empty-`Responses` fall-through.
- The `callRecord.RequestURI` comment is accurate.
- I found no `now`, `no longer`, or `used to` narration outside the commit messages.
- I found no over-compressed sentence that needs unpacking.
- **Terms:** the change coins none.
  - `default route`, `unrouted`, and `harness` are defined in the package comment or already used at the base.
  - `defaultRoute` is defined once before use.

## Item 2: claimed cases covered

| Claimed case | Test or run |
| --- | --- |
| Unrouted path gets the default answer | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` |
| Routed path keeps its own answer | `.../a routed path keeps its own answer` |
| Route with no responses falls to the default route | `.../a routed path with no responses gets the default answer` |
| No default route gives 404, as before | `.../an unrouted path without a default route is 404` |
| Route with no responses and no default route gives 404 (the original -1 index) | none (finding 3) |
| Empty default route gives 404 | `.../an unrouted path with an empty default route is 404` |
| Default route serves its sequence across paths | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` keeps the target as sent | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| `/pip-stub/configure` accepts `*` | none (finding 3) |
| `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` set the wait | none, no recorded run (finding 4) |
| Chart starts under the restricted Pod Security Standard | `helm lint` and `helm template` only. No admission run, and none is possible here. |
| Chart install fails on old harness objects, and `make e2e-down` fixes it | none recorded (item 3) |

**Commands the change tells someone to run.**

| Command | Outcome promised | Runner |
| --- | --- | --- |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` (chart README) | suite runs, log is readable | `run-suite` runs `helm test --timeout` and `kubectl logs -f`, so the form differs (no `-f`, sequential) but reaches the same state |
| `docker create`, `docker cp`, `docker rm` of the transfer image | the three charts are copied out, with `files/` in place | none |
| `make e2e-down`, then `make e2e` | the install succeeds | none |
| `helm upgrade --install … ./charts/authz-test-stand --set TAG=<version>` | stand installs | none |

- For the `docker` and `helm upgrade` rows, the outcome depends on the contents of `/charts/authz-test-stand/files/` in the built image. The Dockerfile's last `COPY` puts them there, so by reading it this is plausible. Nothing builds the image and runs `helm lint` on the extracted copy. The CI lint runs on the checkout after `make test-stand-files`, not on the image. I am not filing a finding because the Dockerfile reads correctly. A run of the extracted chart would settle it.
- The `make e2e-down` remedy is documented in three places, but no run on a cluster with old objects is recorded (item 3).

**Finding 3 (substantive), `test/integration/pipstub/main_test.go:237`.** The commit claims "a route with no responses falls through to the default route, or to 404", and that the route "indexed its sequence at -1". The test covers the fall-through to a default route. It does not cover the 404 half for a *route* with empty responses and no default route. That is the original defect, a panic at index -1. The case at line 241 uses a non-empty route with an empty default.
- **Request:** add a case with `routed = []pipResponse{}`, `default = nil`, and want 404 with `{"error":"no rule or route for /routed"}`.
- The claim that `/pip-stub/configure` takes `*` is exercised only by assigning `routes[defaultRoute]` directly. A test through `handleConfigure` is owed. The request is one `POST` of a route with `path: "*"`, then a request to an unrouted path.

**Reading the claims the other way.** The hunks beyond the claims are covered by commit 1. These are the docker publish additions, the `profile.jq` fill-in of user fields, and the new `parity-mt-b` realm. Each has a sentence in commit 1's message. The `test/svt/.../docker-compose.yml` hunk is one line. I did not check it.

## Item 3: boundaries, partitions, and the negative control

**Finding 4 (substantive), `Makefile:100-110` and `:49-50`. The replaced wait fails much later on the common fault.**
- *Old mechanism:* `kubectl wait --for=condition=Ready pod -l job-name=… --timeout=3m`. When the Job's Pod cannot start, this fails at 3 minutes with the wait's own message.
- *New mechanism:* `kubectl wait --for=create job` (2m), a 90 × 2s polling loop (3m), a failing `kubectl logs -f`, then `wait $helm_pid`. Helm waits for the Job to complete, with `--timeout 15m` and `activeDeadlineSeconds: 900`.
- On the likeliest fault the Pod never starts. In kind with `IMAGE_PULL_POLICY: Never`, that is a forgotten `make e2e-images`. The stand then waits about 15 minutes, and the only output after 3 minutes of silence is one `kubectl logs` error.
- No sentence in the change accepts this.
- **Request:** run that fault on the new target and record the duration and output. Then bound the wait. For example, `kubectl wait --for=condition=Ready pod -l job-name=$(3) --timeout=3m` could run before the log stream, or the chart could add a Pod-start limit.

**Finding 5 (substantive), `Makefile:49-50`, `values.yaml:~92`, `test/k8s/test-stand-values.yaml:55`. The limits chain is incomplete.**
- The chain, innermost first:
  - `-test.timeout 600s` in `suite.args` (a Go test binary panics after 10 minutes).
  - `activeDeadlineSeconds: 900`.
  - `helm test --timeout 15m` (900 s).
- The commit's stated aim is "let a suite outlast 15 minutes". The documented recipe raises only the last two, in the Makefile comment ("raises this together with suite.activeDeadlineSeconds") and the chart README.
- The e2e values set `-test.timeout 600s` explicitly. The parity values inherit it from `values.yaml`.
- A suite given 30 minutes of deadline and timeout still dies at 10 minutes with a panic. The inner limit already fires first at the defaults.
- At the defaults, Helm's 900 s clock starts before the Job exists, so Helm times out seconds before the Job's deadline. The Job's own failure is then never the one reported.
- **Request:** derive the limits from one setting. For example, template `-test.timeout` from `suite.activeDeadlineSeconds` minus a margin, and have the Makefile pass `--timeout` as the deadline plus a margin. Or name `-test.timeout` in the recipe and run once with a 20-minute suite.

**Pre-existing state.** The remedy for the old `kubectl apply` objects is documented in `docs/local-integration-tests.md:190` and `test/k8s/README.md:49`. No run on such a cluster is recorded. Every CI run starts fresh. This is the item's finding, request: run `make e2e-down && make e2e` on a cluster built from the base commit, or say it was done. I could not run it, and I did not file it as a separate row.

**Values users already pass.** `E2E_HELM_ARGS` now reaches the test-stand chart. Its documented example is `--set IMAGE_PULL_POLICY=Never`, and the new chart defines `IMAGE_PULL_POLICY` and `TAG` with the same meaning. A user who passes `--set TAG=x` for the agent chart will now also repoint the stub, tenant-manager, and suite images. That is probably intended and is the same meaning, so there is no finding. A key such as `resources` would not collide, since the chart nests them.

## Item 3a: level, placement, environment

- The behavior of the stub is observable in-process, and it is tested there with `httptest`.
- The new tests sit beside the existing ones in `main_test.go` and share `resetState`.
- The chart is covered only by CI `helm lint` of the new chart with both value files, run after `make test-stand-files` (`.github/workflows/integration-tests.yaml`). `test/scripts/test-chart-render.sh` has no assertion for the new chart. The security contexts and the labels are claimed by commit 2 and have no render assertion.
- **Request (substantive):** add render assertions for the new chart to `test-chart-render.sh`. For each container: `runAsNonRoot`, `seccompProfile: RuntimeDefault`, `allowPrivilegeEscalation: false`, and `drop: [ALL]`. Keycloak alone has `readOnlyRootFilesystem: false`. Also assert that `selector.matchLabels` is only `app`.

## Item 4: names by content, not by position

none. I checked the changed headings, the case ids, and the `parity-mt-b` realm name. The `values.yaml` and `test/k8s/test-stand-values.yaml` comments "A second instance for the entitlements endpoint" and "the second tenant realm" use an ordinal, but `entitlements-mock` and `parity-mt-b` are named in the same place, so no finding.

## Item 5: the failure report

none. The pipstub tests assert with `t.Errorf` that prints the path, status, body, and the wanted values. The case ids are sentences. The helper's `Fatalf` prints the recorded count.

## Item 6: what the writer says it verified

None of the four messages or the test comments states a red run on the base commit or a mutation verdict. The pipstub tests could fail on the base, since the base has no default route and no `RequestURI`. The base does not compile `defaultRoute`, so the red evidence is trivial for them. For the Makefile and chart changes, none is stated. I did not run the suite.

## Item 7: siblings of the change

- **Set members.** `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are new members of the Makefile's overrides. `test/k8s/README.md:66-71` lists the overrides (`KIND_CLUSTER`, `E2E_NAMESPACE`, `PARITY_NAMESPACE`, `E2E_ARTIFACTS`, `E2E_HELM_ARGS`, `E2E_BASE_URL`, `PARITY_AC_BASE_URL`) and omits the two new ones.
  - **Finding 6 (substantive), `test/k8s/README.md:66`.** Add both variables with their default and the rule that they must not be shorter than `suite.activeDeadlineSeconds`.
  - `docs/local-integration-tests.md`, `test/parity/README.md`, and the root `README.md` do not list the overrides, so they need nothing.
- **Old size.** I searched for "both" and "two" with `E2E_HELM_ARGS`. The updated "every chart install" sentence matches the three installs.
- **Symptom paths.** The README's `invalid ownership metadata` remedy says `make e2e-down` once. The troubleshooting row names `make e2e-harness` and `make parity-harness` and says "then `make e2e`". The parity user then gets a cluster with the e2e run only, not parity. This is a minor mismatch, and a reader of the row would pick `make parity`. **Finding 7 (taste):** say "then `make e2e` or `make parity`".
- **Helper callers.** `routes` and `counters` are read in `handlePIP`, `handleReset` (resets `counters`), and `handleConfigure` (writes `routes`). Reset clears the counters of the `*` key too, since they live in the same map. No sibling has the defect.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment says `helm test` prints the log at the end, against the README, which says it prints none for a Job | Substantive | `Makefile:100` | 1 |
| "No request path is `*`" is false for `OPTIONS *` | Taste | `test/integration/pipstub/main.go:36` | 1 |
| No test for an empty-`Responses` route with no default route (the original -1 index) or for configure with `*` | Substantive | `test/integration/pipstub/main_test.go:237` | 2 |
| A Pod that never starts now fails at about 15 minutes with one error line, against 3 minutes before | Substantive | `Makefile:100-110` | 3 |
| The inner `-test.timeout 600s` fires before the documented limits, so a suite cannot outlast 15 minutes, and Helm's 15 minutes fires before the Job deadline | Substantive | `Makefile:49-50`, `test/k8s/test-stand-values.yaml:55` | 3 |
| No render assertion for the new chart's security contexts and selectors | Substantive | `test/scripts/test-chart-render.sh` | 3a |
| Override list omits the two new variables | Substantive | `test/k8s/README.md:66` | 7 |
| Troubleshooting remedy names `make e2e` only, though a parity run is also affected | Taste | `docs/local-integration-tests.md:190` | 7 |

**Checks not done.** The Helm 3.22.1 and 4.3.1 claims were not run (local Helm is v4.3.0). No admission or Pod Security Standard run, no cluster run of the fault in finding 4, and no run on a cluster with old objects.
