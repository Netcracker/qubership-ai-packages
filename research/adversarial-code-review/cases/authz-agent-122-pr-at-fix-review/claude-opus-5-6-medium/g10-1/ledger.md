# Review ledger: test(k8s): run the kind harnesses on a test-stand chart with stock Keycloak

https://github.com/Netcracker/qubership-authz-agent/pull/122 · revision 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

Result: REQUEST_CHANGES (4 major, 25 minor, 11 nit)
Axes run: correctness (single, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), reliability (single, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 851 lines (0%), scanned only: 22, shards/unread.md; not in the read-gap pass; no coverage or mutation report names the lines no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), formats (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), family-sweep (FAM1 swept, root-cause finding F2); skipped: helm-charts (its rulebook, the helmchart-authoring skill, is not installed), problem-fit (test infrastructure; no claimed benefit to users and no feature request), result-fidelity (no value that users read as a result is computed), performance (no code on a per-request or per-item path of the product), agent-instructions (no instruction file or decision record changed), measurements (no Go toolchain on this machine, so neither coverage nor mutation coverage could be measured); failed: none
Not checked: The test-stand chart was read but not rendered or linted, because Helm is not installed here, so errors that only a render or an install shows went unchecked; The chart was not checked against a Helm chart rulebook, because none was available, so chart conventions beyond the findings below went unchecked; The pip-stub code and its tests were read but not compiled or run, and test coverage was not measured, because Go is not installed here; No image was built and no suite ran on a cluster, so the realm files as Keycloak imports them, the stand under the restricted Pod Security Standard, and the streaming of the suite log went unchecked end to end; the timing of the suite targets was measured with stand-ins for kubectl and helm

## Class C1: The suite targets never read the state of the suite container

Root cause: `run-suite` replaced the wait for a Ready Pod with four commands that each judge from their own exit code whether the suite container has started, and none reads its state; F2 carries the fix, one bounded wait that does.

### F2 major: A suite Pod that never starts now fails `make e2e-suite` and `make parity-suite` after 15 to 35 minutes instead of 3 (reliability, tests)

`Makefile:105-112` · Confidence: high

- Problem: A missing suite image takes the whole `helm test` wait to fail. Where the Job gets no Pod at all (a quota, an admission policy), the loop runs longer than the "up to three minutes" its comment states, and longer than the CI job may run.
- Evidence:
  - fact: At the merge base, Makefile:97 and Makefile:154 ran `kubectl wait --for=condition=Ready pod -l job-name=... --timeout=3m`, and make stopped there.
  - fact: Makefile:109 bounds the number of attempts, not the time, and neither it nor Makefile:108 looks at `$$helm_pid`; Makefile:111 `wait $$helm_pid` then waits for the rest of `--timeout`, 15m by default.
  - fact: `make e2e-suite` run with stand-ins for kubectl, helm, and sleep, times scaled 1:100, no cluster: with `kubectl logs` failing at once, the target returned after 15 minutes, when helm did; with each `kubectl logs` call taking 20 s, after about 35 minutes and 91 calls.
  - fact: Four commands each settle from their own exit code whether the suite runs, and none reads the container's state: Makefile:108 from the existence of the Job (up to 2 minutes), Makefile:109 from `kubectl logs` (90 attempts), Makefile:110 from one `logs -f`, and Makefile:111 from helm's exit code.
  - inference: `kubectl logs job/<name>` waits up to `--pod-running-timeout`, 20s by default, for a first Pod. With no Pod at all, 90 attempts take 90 x (20 s + 2 s) = 33 minutes.
  - fact: .github/workflows/integration-tests.yaml sets `timeout-minutes: 30` on `kind-e2e` and `kind-parity`, image builds included.
  - fact: docs/local-integration-tests.md:189 lists the case: "The Job Pod stays `Pending` or reports `ErrImageNeverPull`".
- Reproducer:

  ```bash
  # on a running stand, with the suite image removed from the node
  docker exec authz-e2e-control-plane crictl rmi docker.io/local/authz-runtime-suite:ci
  time make e2e-suite
  # current:  fails after about 15 minutes, when `helm test` times out
  # expected: fails after about 3 minutes and names ErrImageNeverPull
  ```

- Proposed solution: Decide once, in `run-suite`, whether the suite container has started. Use a single wait of at most the 3 minutes the old target allowed, with each kubectl call in it bounded too. The wait reads the container's state from the status of the Job's Pod and checks whether `helm test` still runs. It has two results:
  
  - Started: the container is running or terminated. Follow its log, then return helm's exit code.
  - Will not start: the 3 minutes are over, or `helm test` has exited and the container never ran. Print the reason (the missing Job, or the state of the Job and its Pod), stop `helm test` if it still runs, and exit non-zero, even where helm exited 0.
  
  Once `helm test` has exited, read the container's state one more time before deciding: a short suite can start and finish between two polls.
  
  This wait replaces the decisions at Makefile:108, Makefile:109, Makefile:110, and Makefile:111. `activeDeadlineSeconds` in helm-templates/authz-test-stand/templates/suite.yaml:25 stays, since it ends the Job in the cluster whether or not anyone waits for it. Fewer attempts alone are not enough: the target would still sit in `wait $$helm_pid` until helm's own timeout.
- Retest: With the suite image missing from the node, `make e2e-suite` and `make parity-suite` exit non-zero within about 3 minutes and print why the Pod did not start. With a ResourceQuota of `pods: 0` in the namespace, so that the Job creates no Pod, they do the same. A suite that ends within a few seconds still passes and prints its log.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F5 minor: `run-suite` follows the suite log once without checking that the container has started, so `make e2e-suite` and `make parity-suite` can pass without printing it (reliability)

`Makefile:109-110` · Confidence: high

- Problem: The loop can end too late or too early. A container that starts only after the 90 attempts, about 3 minutes, has its log request refused once and never repeated. A poll that hits a Pod not yet scheduled ends the loop at once, because `kubectl logs` succeeds there with empty output. A failing suite then shows only helm's error, without the test output.
- Evidence:
  - fact: Makefile:109 breaks as soon as `$(1) logs job/$(3)` exits 0 and gives up after 90 attempts without failing; Makefile:110 then runs `logs -f` once in either case, and its failure is dropped.
  - fact: At the merge base the target waited up to 3 minutes for `condition=Ready` before `logs -f` (Makefile:97-98), and make stopped where that wait failed.
  - fact: Both targets, run with stand-ins for kubectl, helm, and sleep, times scaled 1:20, no cluster, with a container that starts after 240 s and a suite that passes at 300 s: they exited 0 without the suite log. With a Pod unscheduled for 10 s, and a `kubectl logs` that exits 0 with no output for it, they did the same.
  - inference: The Kubernetes API server answers a log request for a Pod with no `spec.nodeName` with an empty stream rather than an error (`LogLocation` in pkg/registry/core/pod/strategy.go). Recalled from the source, not run.
- Proposed solution: The wait that F2 asks for resolves this, since it decides from the state of the container and not from the exit code of `kubectl logs`. If F2 is deferred, this is deferred with it.
- Retest: With the Job's Pod left unscheduled for 10 seconds, for example by cordoning the node and then uncordoning it, `make e2e-suite` and `make parity-suite` print the suite's whole log. With a container that starts only after 4 minutes, they either print the whole log or exit non-zero and say that the container did not start.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F40 minor: `make e2e-suite` and `make parity-suite` pass when the release has no suite Job to run (reliability)

`Makefile:107-111` · Confidence: medium

- Problem: A release with `suite.enabled` off, the chart's default, gives a green target although no test ran.
- Evidence:
  - fact: Makefile:108-111 drop the failures of `kubectl wait --for=create` and `kubectl logs -f`, because `;` follows each list of commands, so the recipe's status is that of `wait $$helm_pid`.
  - fact: Both targets, run with stand-ins for kubectl, helm, and sleep, times scaled 1:20, no cluster, with `helm test` exiting 0 and no Job created: they exited 0 after about 2 minutes, with only kubectl's errors on the terminal.
  - inference: `helm test` exits 0 for a release with no test hooks. Recalled from Helm's behavior; Helm was not available to run.
  - fact: helm-templates/authz-test-stand/templates/suite.yaml:1 renders the Job only where `suite.enabled` is set. docs/local-integration-tests.md:106 says that `e2e-suite` "fails if the Job did not complete".
  - fact: At the merge base both targets applied the Job themselves and ended with `kubectl wait --for=condition=Complete job/...` (Makefile:99 and Makefile:156), so they could not pass without one.
  - inference: By reading, a release whose `suite.name` differs from the name in Makefile:115 or Makefile:163 gives the same result: helm's Job passes, and the target waits for a Job that does not exist and exits 0 without a log.
- Reproducer:

  ```bash
  # on a running stand
  helm --kube-context kind-authz-e2e -n authz-e2e upgrade authz-test-stand \
    helm-templates/authz-test-stand --reuse-values --set suite.enabled=false
  make e2e-suite; echo $?
  # current:  0, after 2 minutes, with no test run
  # expected: non-zero, and the output names the missing Job
  ```

- Proposed solution: The wait that F2 asks for resolves this, since it exits non-zero where `helm test` has exited 0 and the suite container never ran. If F2 is deferred, this is deferred with it.
- Retest: With `suite.enabled=false` on the release, `make e2e-suite` and `make parity-suite` exit non-zero. With a `suite.name` other than the name the target passes to `run-suite`, they either print the log of the Job that ran or exit non-zero and name the Job they did not find.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F41 minor: When `helm test` fails at once, `make e2e-suite` and `make parity-suite` still wait 2 minutes for a Job that will not appear (reliability)

`Makefile:107-108` · Confidence: medium

- Problem: Running a suite target on a cluster where its harness target has not run is enough to reach this. The last errors on the terminal are then kubectl's timeout and a missing Job, not helm's error.
- Evidence:
  - fact: Makefile:107 starts `helm test` in the background, and Makefile:108 waits up to `--timeout=2m` for the Job without looking at `$$helm_pid`.
  - fact: Both targets, run with stand-ins for kubectl, helm, and sleep, times scaled 1:20, no cluster, with `helm test` failing at once with `release: not found`: they failed after about 2 minutes. `error: timed out waiting for the condition` and `jobs.batch ... not found` followed helm's message.
  - inference: The stand-in for `kubectl wait --for=create` waits its whole timeout for a Job that does not appear, as the real command is meant to; no kubectl was available to run. By reading, a Job that the API server rejects gives the same wait, since `helm test` fails at once there too.
- Reproducer:

  ```bash
  # on a cluster without the authz-test-stand release
  time make e2e-suite
  # current:  fails after 2 minutes
  # expected: fails as soon as helm reports that the release is missing
  ```

- Proposed solution: The wait that F2 asks for resolves this, since it ends as soon as `helm test` has exited. If F2 is deferred, this is deferred with it.
- Retest: With no `authz-test-stand` release in the namespace, `make e2e-suite` and `make parity-suite` exit non-zero within a few seconds, print helm's error, and print no kubectl timeout. They do the same where `helm test` fails because the API server rejects the Job.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Findings without a class

### F1 major: Raising the two timeouts the Makefile names still stops a suite after 10 minutes, because `suite.args` passes `-test.timeout 600s` as a third limit (correctness, reliability, tests, change-reach)

`Makefile:49-51` · Confidence: high

- Problem: A stand with a longer suite that follows this comment gets a Go test timeout panic at 10 minutes, so the commit does not reach its goal with the settings it documents, for either suite.
- Evidence:
  - fact: Makefile:49-50: "A suite that runs longer raises this together with suite.activeDeadlineSeconds in its values." No Markdown file and no other comment mentions `-test.timeout`.
  - fact: test/k8s/test-stand-values.yaml:55-56 passes `-test.timeout` `600s` to the runtime suite. helm-templates/authz-test-stand/values.yaml:95-96 does the same by default, and the parity values set no `suite.args`, so the parity suite takes that default.
  - fact: `make -n e2e-suite E2E_SUITE_TIMEOUT=30m` changes only the `helm test --timeout` argument; templates/suite.yaml:42-43 renders `suite.args` as given.
  - fact: The subject of 5dcb6be8 is "let a suite outlast 15 minutes". At the merge base the Job had the same 600s test timeout and 900s deadline, so a longer suite stopped after 10 minutes there too; at the head it still does with the two settings raised.
  - inference: A Go test binary panics once it has run longer than `-test.timeout`, so this limit fires before the other two. Not run: no Go toolchain or cluster was available.
- Reproducer:

  ```yaml
  # suite values for a 45-minute run, with E2E_SUITE_TIMEOUT=45m
  suite:
    activeDeadlineSeconds: 2700
  # the Job still gets: -test.timeout 600s
  # current:  the test binary panics after 10 minutes
  # expected: the suite may run for 45 minutes
  ```

- Proposed solution: The parity values have no `suite.args`, and Helm replaces a list as a whole, so raising the limit there means repeating all six arguments. Deriving `-test.timeout` from `suite.activeDeadlineSeconds` in the chart would avoid that, but it is not needed to make the comment true.
- Suggestion:

  ```text
  # How long `helm test` waits for each suite Job. A suite that runs longer
  # raises this together with suite.activeDeadlineSeconds and the -test.timeout
  # of suite.args in its values.
  E2E_SUITE_TIMEOUT ?= 15m
  ```

- Retest: Follow the instructions beside E2E_SUITE_TIMEOUT and PARITY_SUITE_TIMEOUT for a 45-minute suite, once for the runtime values and once for the parity values: no limit below 45 minutes remains in the rendered Job (`-test.timeout`, `activeDeadlineSeconds`) or in the `helm test` wait.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

### F3 major: No check fails when the test-stand chart stops meeting the restricted Pod Security Standard (tests)

`helm-templates/authz-test-stand/templates/_helpers.tpl:23-40` · Confidence: high

- Problem: Removing the seccomp profile, `allowPrivilegeEscalation: false`, or `drop: ALL` leaves every CI job green, and the stand then fails only in the namespace the commit was made for. Two other claims have no check either: that the default values render no object, and that a changed realm file changes `checksum/realms`.
- Evidence:
  - fact: helm-templates/authz-test-stand/README.md:8-10: "so the stand starts in a namespace that enforces the `restricted` Pod Security Standard". The commit 17b17fcf has this as its subject.
  - fact: Makefile:90 and Makefile:155 create the namespace with `--create-namespace` only, and nothing in the repository sets a `pod-security` label.
  - fact: .github/workflows/integration-tests.yaml:83-84 only runs `helm lint` on the new chart. test/scripts/test-chart-render.sh, which asserts the seccomp profile and the read-only root filesystem of the two sibling charts, never renders authz-test-stand.
  - inference: A namespace without the label admits Pods that do not meet the standard, so kind still notices a wrong `runAsNonRoot`, but not a missing seccomp profile, `allowPrivilegeEscalation: false`, or `drop: ALL`.
- Reproducer:

  ```bash
  helm template t helm-templates/authz-test-stand -f test/k8s/test-stand-values.yaml
  # current:  no check reads this render; without `drop: ALL` in _helpers.tpl CI stays green
  # expected: a FAIL that names the workload without the setting
  ```

- Proposed solution: Assert in test/scripts/test-chart-render.sh, for both harness values files, that every Pod and container carries the four restricted settings, and add the two other claims there. The script then needs the generated files; the CI job that runs it already calls `make test-stand-files` first.
- Retest: Removing `seccompProfile`, and separately `capabilities.drop`, from _helpers.tpl makes a CI check fail.
- Introduced by: 17b17fcf373d8d3716aa45bd7a66b5fa2d4aba9c

### F4 major: The load-test stand moves from Keycloak 26.0 to 26.3.5, and no commit message says so (intent-scope)

`test/svt/common/compose/docker-compose.yml:2-4` · Confidence: high

- Problem: This stand is not one of the kind harnesses the change is about. A new identity-provider version can change its realm import and its load results, and the history gives a reader no reason for it.
- Evidence:
  - fact: 8b85515c replaces `quay.io/keycloak/keycloak:26.0` with `quay.io/keycloak/keycloak:26.3.5@sha256:357829ec...`.
  - fact: None of the four commit messages mentions `svt`, `compose`, the load test, or `26.0`.
- Proposed solution: State the update in the message of 8b85515c, with whether the load-test stand was run on the new version, or move the line to its own change.
- Retest: Either the file is unchanged against the merge base, or a commit message states the version change.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F6 minor: `make e2e-harness` and `make parity-harness` take 10 minutes to report a stub that cannot start, up from 2 (reliability)

`Makefile:89-90` · Confidence: high

- Problem: A stub image that was not loaded is a likely case, since the harness sets `IMAGE_PULL_POLICY: Never`.
- Evidence:
  - fact: At the merge base, Makefile:79-82 waited per Deployment, stubs first: `--timeout=2m` for `pip-stub`, `entitlements-mock`, and `tenant-manager`, and `--timeout=10m` for `keycloak` only; `parity-harness` did likewise (Makefile:140-142).
  - fact: Makefile:90 and Makefile:155 install all parts with one `--wait --timeout 10m`.
  - fact: docs/local-integration-tests.md:191 explains the 10-minute wait by the Keycloak pull only.
  - inference: Helm keeps waiting until every resource is ready or the timeout passes, so a stub in ErrImageNeverPull holds it for the full 10 minutes.
- Proposed solution: Install without `--wait` and wait per Deployment as before, or name the stubs in the troubleshooting row about the 10-minute wait.
- Retest: With the pip-stub image missing from the node, `make e2e-harness` and `make parity-harness` fail within about 2 minutes and name the Deployment, or the troubleshooting table says that a stub which cannot start is reported only after 10 minutes.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F7 minor, pre-existing: A changed pip-stub rule file does not restart the stub, so `make parity-harness` leaves it serving the old rules (correctness, least-surprise)

`helm-templates/authz-test-stand/templates/pip-stub.yaml:33` · Confidence: high

- Problem: The install succeeds and updates the ConfigMap, but the next `make parity-suite` tests against the previous rules, with nothing to say so.
- Evidence:
  - fact: templates/idp.yaml:33-35 puts `checksum/realms` on the Pod template of Keycloak; the Pod template in templates/pip-stub.yaml:30-34 has no annotation that depends on the rule file.
  - fact: test/integration/pipstub/main.go:146-148 calls `loadRuleConfig` once, in `main`.
  - fact: The merge base has the same defect: `make parity-harness` applied the ConfigMap `pip-mock-config` and an unchanged Deployment (Makefile:137-139).
  - inference: With the image tag fixed at `ci`, an edit to the rule file changes only the ConfigMap, so the Deployment starts no new Pod. `make parity-restart` works around it.
- Reproducer:

  ```bash
  # on a running parity stand, after an edit to
  # test/integration/pipstub/config/requestargs.responses.yaml
  make parity-harness
  # current:  the pip-mock Pod is unchanged and serves the old rules
  # expected: the pip-mock Pod is replaced and serves the edited rules
  ```

- Suggestion:

  ```yaml
          {{- include "authz-test-stand.labels" (dict "root" $ "name" $name "component" "pip-stub") | nindent 8 }}
        {{- if $instance.config }}
        annotations:
          # The stub reads its rule file only at start.
          checksum/config: {{ $.Files.Get (printf "files/pip-stub/%s" $instance.config) | sha256sum }}
        {{- end }}
  ```

- Retest: Render the chart with the parity values before and after an edit to files/pip-stub/requestargs.responses.yaml: the Pod template of `pip-mock` differs, and that of `entitlements-mock`, which has no rule file, does not.
- Disposition: extend_scope
- Follow-up: not filed

### F9 minor: When a parity user is declared twice, the chart-files build prints only `false` and names neither the user nor the rule (telemetry)

`build/authz-agent-transfer/Dockerfile:45-46` · Confidence: high

- Problem: The developer who added the user has to read the Dockerfile to learn what was checked, and search the realm for the duplicate.
- Evidence:
  - fact: The filters of Dockerfile:43-46, run with jq 1.7 on parity-realm.json and a file that declares `parity-reader` again, print `false` and exit 1; a repeated `id` prints `true` for the username check, then `false`.
  - fact: The suggested filters, run on the same files, print the messages quoted below and exit 5. With no duplicate they print nothing and exit 0.
- Reproducer:

  ```bash
  echo '{"users":[{"username":"parity-reader"},{"username":"parity-reader"}]}' |
    jq -e '[.users[].username] | length == (unique | length)'
  # current:  false
  # expected: an error that names parity-reader
  ```

- Proposed solution: For a second `parity-reader` the build then prints:
  
  `jq: error (at /out/realms/parity/parity-realm.json:654): duplicate username in the parity realm: parity-reader; every user in parity-realm.json and test/parity/suite/testdata/realm/ needs its own username`
- Suggestion:

  ```text
   && jq '[.users[].username] | group_by(.) | map(select(length > 1)[0]) | if . == [] then empty else error("duplicate username in the parity realm: " + join(", ") + "; every user in parity-realm.json and test/parity/suite/testdata/realm/ needs its own username") end' /out/realms/parity/parity-realm.json \
   && jq '[.users[].id | select(.)] | group_by(.) | map(select(length > 1)[0]) | if . == [] then empty else error("duplicate id in the parity realm: " + join(", ") + "; every user in parity-realm.json and test/parity/suite/testdata/realm/ needs its own id") end' /out/realms/parity/parity-realm.json \
  ```

- Retest: A build with a user file that repeats `parity-reader` fails with a message that contains `parity-reader`; one that repeats the id 00000000-0000-0000-0000-000000000101 fails with a message that contains that id. A stage that no longer merges user files, and so has no duplicate check, passes too.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F10 minor: The pip-stub tests stay green if the default route's path `*` or the field `requestUri` is renamed (tests)

`test/integration/pipstub/main_test.go:244-257` · Confidence: high

- Problem: These two names are the interface the commit adds for clients of the stub, and a rename breaks every client.
- Evidence:
  - fact: main_test.go:249 and main_test.go:263 use the constant `defaultRoute` as the key, main_test.go:282-283 reads `calls[0].RequestURI`, and no test calls `handleConfigure` or `handleCalls`.
  - fact: No other file in the repository configures `*` or reads `requestUri`, so the kind suites do not cover the two names either.
- Reproducer:

  ```go
  func TestConfigure_StarAnswersAnUnroutedPath(t *testing.T) {
  	resetState()
  	body := `[{"path":"*","responses":[{"statusCode":200,"body":{"from":"default"}}]}]`
  	handleConfigure(httptest.NewRecorder(), httptest.NewRequest(http.MethodPut, "/pip-stub/configure", strings.NewReader(body)))
  	status, got := serve(http.MethodGet, "/users/u-1")
  	if want := `{"from":"default"}`; status != 200 || got != want {
  		t.Errorf("GET /users/u-1 = %d %s, want 200 %s", status, got, want)
  	}
  }
  // current:  no such test; with defaultRoute = "default" the tests stay green
  // expected: this test fails with that constant
  ```

- Proposed solution: Register the route in at least one test through `handleConfigure`, as in the example, and read the call record back through `handleCalls` as JSON.
- Retest: Changing the value of `defaultRoute`, and separately the JSON tag of `RequestURI`, each fails a test in test/integration/pipstub.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F11 minor: The default-route tests omit a route with no responses on a stub without a default route, and a rule that matches ahead of the default route (tests)

`test/integration/pipstub/main_test.go:235-242` · Confidence: high

- Problem: The first is the input that used to fail, with the outcome the commit promises for it.
- Evidence:
  - fact: The message of 9d25da74 says "a route configured with no responses indexed its sequence at -1" and now "falls through to the default route, or to 404". The only row with an empty route also sets a default route.
  - fact: main.go:29-31 states the precedence: rules, then path routes, then the default route. TestHandlePIP_RuleThenLegacyFallback sets no default route, and the new tests set no rules.
- Reproducer:

  ```go
  {"a routed path with no responses and no default route is 404", "/routed", []pipResponse{}, nil, 404,
  	`{"error":"no rule or route for /routed"}`},
  ```

- Proposed solution: Add the first as a row of the table. The rule case needs another setup, so give it a test of its own.
- Retest: A test sends a request to a route with no responses on a stub with no default route and expects 404, and another expects the rule's answer for a path that a rule matches while a default route is set.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F14 minor: A wrong `idp.realms` or stub `config` value fails with advice to run `make test-stand-files`, which does not help (naive-reader, telemetry)

`helm-templates/authz-test-stand/templates/idp.yaml:2-5` · Confidence: high

- Problem: For a mistyped value the files are already generated, so the one remedy leads to the same error, and the message names no setting. A user of the transfer image has no checkout to run it in.
- Evidence:
  - fact: templates/idp.yaml:4 fails with ``no realm files under files/realms/%s/: run `make test-stand-files` before installing the chart from a checkout`` whenever the Glob for the given value matches nothing; templates/pip-stub.yaml:6 does the same for `files/pip-stub/%s`.
  - fact: values.yaml:23-24 allows only `e2e` and `parity`.
  - inference: Rendered by reading the format string, since Helm is not installed here: `idp.realms: prity` gives "no realm files under files/realms/prity/: run `make test-stand-files` before installing the chart from a checkout".
- Reproducer:

  ```bash
  make test-stand-files
  helm template s helm-templates/authz-test-stand --set idp.enabled=true --set idp.realms=prity
  # current:  the message only says to run `make test-stand-files`
  # expected: the message also names idp.realms
  ```

- Proposed solution: Name the setting in both messages. For `idp.realms: prity`:
  
  ``no realm files under files/realms/prity/: set idp.realms to e2e or parity; in a checkout, run `make test-stand-files` first``
  
  For `config: request.yaml` on `pip-mock`:
  
  ``no file files/pip-stub/request.yaml: set pipStub.instances.pip-mock.config to a file in files/pip-stub/; in a checkout, run `make test-stand-files` first``
  
  Both keep the beginning that the chart README quotes.
- Retest: With the files generated, a render with `idp.realms: prity` fails with a message that contains `idp.realms`, and one with an instance `config: request.yaml` fails with a message that contains `pipStub.instances`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F15 minor: `clientCredentials.name` has no comment, and a reader cannot tell it from `secretName` and `username` (naive-reader, formats)

`helm-templates/authz-test-stand/values.yaml:82` · Confidence: high

- Problem: Someone who sets up their own stand can put the client ID in `name`.
- Evidence:
  - fact: values.yaml:77-84 describes the Secret as a whole and none of its keys.
  - fact: helm-templates/authz-agent/values.yaml:233-234 describes the same Secret: "clientId from `username`, realm role ROLE_<name> from `name`, clientSecret from `password`".
- Suggestion:

  ```yaml
    # The service name, from which the platform derives the realm role ROLE_<name>.
    # The client ID is username, and the client secret is password.
    name: authz-agent
  ```

- Retest: The comment on `clientCredentials` says what `name` and `username` each hold.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F16 minor: `suite.serviceAccount` is a boolean whose name reads as a ServiceAccount name, and a name given to it is accepted and ignored (formats)

`helm-templates/authz-test-stand/values.yaml:104-106` · Confidence: high

- Problem: A stand owner who sets `suite.serviceAccount: my-sa` gets a new ServiceAccount named after `suite.name`, and the Job runs under that one.
- Evidence:
  - fact: templates/suite.yaml:2 and templates/suite.yaml:32 only test the value for truth; lines 6 and 33 take the name from `.Values.suite.name`.
- Proposed solution: Name the value for what it does, such as `suite.createServiceAccount`, here, in templates/suite.yaml, and in test/k8s/test-stand-values.yaml.
- Retest: No value under `suite` accepts a ServiceAccount name and then ignores it.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F17 minor: `idp.hostname` repeats `idp.name`, so changing only the name leaves the old host in the issuer of every token (formats)

`helm-templates/authz-test-stand/values.yaml:18-28` · Confidence: high

- Problem: With `idp.name: keycloak` alone, the Service is `keycloak`, Keycloak issues tokens for `http://idp:8080/auth`, and nothing in the render reports the mismatch.
- Evidence:
  - fact: values.yaml:26: "The issuer base, http://<name>:8080/auth."
  - fact: templates/idp.yaml:51 passes `.Values.idp.hostname` to `KC_HOSTNAME`, and nothing compares it with `.Values.idp.name`. test/k8s/test-stand-values.yaml:11-13 has to set the two together.
- Proposed solution: Default `idp.hostname` to empty and derive `http://<idp.name>:8080/auth` in the template when it is unset, keeping it as an override for a stand that serves Keycloak under another address.
- Retest: A render that sets only `idp.enabled: true` and `idp.name: keycloak` has `KC_HOSTNAME` equal to `http://keycloak:8080/auth`, and an explicit `idp.hostname` still wins.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F18 minor: `make e2e-suite E2E_BASE_URL=...` and `make parity-suite PARITY_AC_BASE_URL=...` now ignore the address, and neither a commit message nor the comment on the variables says so (change-description, compatibility)

`Makefile:53-56` · Confidence: high

- Problem: A developer who passes the variable to the suite target, as before, tests the address the harness was installed with. The suite can pass against the wrong target with no hint that the override had no effect.
- Evidence:
  - fact: At the merge base, `e2e-suite` and `parity-suite` put the address into the Job manifest with `sed` when they ran (Makefile:95 and Makefile:153). At the head only Makefile:90 and Makefile:155 use the variables, in the harness installs.
  - fact: test/k8s/README.md:69-71 states the new rule: "they take effect at `e2e-harness` or `parity-harness`, not at `e2e-suite` or `parity-suite`."
  - fact: The message of 8b85515c says only that the suite targets "run `helm test` and stream the Job log".
- Proposed solution: Say in the message of 8b85515c and in the comment here that the two variables take effect at `e2e-harness` and `parity-harness`, not at the suite targets.
- Retest: The message of the commit that moves the variables to the harness targets says so, and so does the comment beside them in the Makefile, or the suite targets honor the variables again.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F19 minor: `E2E_HELM_ARGS` now also reaches the test-stand chart, where a `TAG` meant for the product images selects stub and suite images that do not exist (compatibility)

`Makefile:46-48` · Confidence: medium

- Problem: `make e2e-images` builds the stubs only as `:ci`, and the pull policy is `Never`, so with another tag the Pods cannot start and the install runs out its 10 minutes.
- Evidence:
  - fact: `make -n e2e-harness E2E_HELM_ARGS='--set TAG=x'` prints an install that ends in `--set TAG=x`, after `-f test/k8s/test-stand-values.yaml`, so it replaces `TAG: ci`; `parity-harness` does the same.
  - fact: All three charts read `TAG`: helm-templates/authz-agent/templates/deployment.yaml, helm-templates/authz-policy-admin/templates/deployment.yaml, and templates/pip-stub.yaml:40 of the test stand. At the merge base the manifests had `local/pip-stub:ci` fixed.
  - fact: The new comment and test/k8s/README.md:67 say that the variable covers the test stand.
  - inference: The documented example, `--set IMAGE_PULL_POLICY=Never`, works for all three charts, so the break needs a caller that sets `TAG`.
- Proposed solution: Keep `E2E_HELM_ARGS` for the two product charts and give the test stand a variable of its own.
- Retest: `make -n e2e-harness E2E_HELM_ARGS='--set TAG=x'` prints an install that keeps the tag of the stub and suite images, and `make -n parity-harness` does the same.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F20 minor: Interrupting `make e2e-suite` or `make parity-suite` leaves `helm test` running in the background (concurrency-lifecycle)

`Makefile:105-112` · Confidence: medium

- Problem: Ctrl-C ends make and `kubectl logs`, but `helm test` keeps waiting for up to 15 minutes. A rerun then deletes the Job that the first process watches and starts a second `helm test` on the same release.
- Evidence:
  - fact: Makefile:107 starts `helm test ... &`, and the recipe has no `trap`. At the merge base every step ran in the foreground.
  - fact: The recipe `sleep 1 & grep SigIgn /proc/$$!/status`, run by make, prints `SigIgn: 0000000000000006`: the shell starts the background process with SIGINT and SIGQUIT ignored.
  - inference: A Go program started with SIGINT ignored keeps ignoring it unless it installs its own handler. Helm is not installed here, so whether `helm test` installs one was not checked.
- Proposed solution: Have the recipe shell end the background process and exit when it gets INT or TERM, for example with a `trap` that sends TERM to `$$helm_pid`. INT would not do, since the process ignores it.
- Retest: After Ctrl-C during `make e2e-suite`, no `helm test` process remains; the same after `make parity-suite`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F21 minor: The comment on `run-suite` says that `helm test` prints the log at the end, but it prints no log for this suite (comments)

`Makefile:100` · Confidence: high

- Problem: A maintainer who trusts the comment can drop the streaming part and lose the log.
- Evidence:
  - fact: Makefile:107 runs `helm test` without `--logs`.
  - fact: helm-templates/authz-test-stand/README.md:61-62: "`helm test --logs` prints the logs of test Pods only, and the suite is a Job: Helm 4 prints nothing for it".
- Suggestion:

  ```text
  # It prints no log for a Job, so the log is streamed while it runs.
  ```

- Retest: The comment and the chart README agree on what `helm test` prints for the suite Job.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F22 minor: The comments on the default route leave out that it also answers a path whose own route has no responses (comments)

`test/integration/pipstub/main.go:122-124` · Confidence: high

- Problem: A test that registers a path with an empty `responses` list to get a 404 receives the default route's answer instead.
- Evidence:
  - fact: main.go:122-123: "the answer to every request whose path has no route of its own". The package comment (main.go:34-35) says the same.
  - fact: main.go:236: `if !ok || len(route.Responses) == 0 {` selects `defaultRoute` in both cases.
- Proposed solution: Name the second case in both comments, for example: "the answer to every request whose path has no route of its own, or a route with no responses".
- Retest: The comment on `defaultRoute` and the package comment both cover a route with an empty `responses` list.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F23 minor: The variable list in test/k8s/README.md lacks `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` (change-reach, docs-pages)

`test/k8s/README.md:66-71` · Confidence: high

- Problem: Someone who raises only `suite.activeDeadlineSeconds` still gets a failure from `helm test` after 15 minutes, and no page names the other setting.
- Evidence:
  - fact: Makefile:51-52 adds both variables, each `15m`, and no Markdown file names them. The paragraph documents the other overrides: `KIND_CLUSTER`, `E2E_NAMESPACE`, `PARITY_NAMESPACE`, `E2E_ARTIFACTS`, `E2E_HELM_ARGS`, `E2E_BASE_URL`, and `PARITY_AC_BASE_URL`.
- Proposed solution: Add the two variables with their defaults, and say what has to be raised together with them.
- Retest: test/k8s/README.md names both variables, their default, and what they limit.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

### F24 minor: The troubleshooting row for `invalid ownership metadata` covers `make parity-harness` but tells the user to run only `make e2e` afterwards (change-reach)

`docs/local-integration-tests.md:190` · Confidence: high

- Problem: `make e2e` does not install the parity stand, so a user who came from `make parity-harness` still has none.
- Evidence:
  - fact: Makefile:61: `e2e` runs the e2e targets only; Makefile:146: `parity` installs the parity stand.
- Suggestion:

  ```markdown
  | `make e2e-harness` or `make parity-harness` fails with `exists and cannot be imported into the current release: invalid ownership metadata` | The cluster still holds the harness objects an older `make e2e` or `make parity` created with `kubectl apply`. Run `make e2e-down` once, then `make e2e` or `make parity`. |
  ```

- Retest: The row gives the next command for both targets its symptom names.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

### F25 minor: The iteration guide sends every values change to `make e2e-install e2e-suite`, which does not apply `test-stand-values.yaml` (docs-pages)

`docs/local-integration-tests.md:126` · Confidence: high

- Problem: A developer who edits the suite environment, a stub, or the tenant map in `test/k8s/test-stand-values.yaml` and follows this line reruns the suite with the old values.
- Evidence:
  - fact: docs/local-integration-tests.md:126: "Changed chart values: `make e2e-install e2e-suite`." test/parity/README.md:54-55 says the same of `make parity-install parity-suite`.
  - fact: Makefile:95-97 (`e2e-install`) upgrades only authz-policy-admin and authz-agent; `e2e-harness` applies test/k8s/test-stand-values.yaml (Makefile:90). At the merge base `e2e-suite` applied the Job manifest itself, so an edit there took effect at once.
- Proposed solution: Limit both statements to the values of the agent and authz-policy-admin charts, and add `make e2e-harness e2e-suite` and `make parity-harness parity-suite` for the `test-stand-values.yaml` files.
- Retest: Section 6 gives, for a change to test/k8s/test-stand-values.yaml, a command that includes `e2e-harness`, and test/parity/README.md gives one that includes `parity-harness` for the parity values file.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F26 minor: `make e2e-suite` and `make parity-suite` now need kubectl 1.31 or later, and the prerequisites state no version (docs-pages)

`docs/local-integration-tests.md:37` · Confidence: medium

- Problem: An older kubectl rejects `--for=create`. The recipe then skips the loop that waits for the container, `kubectl logs -f` fails, and the suite runs to its end with no log on the terminal.
- Evidence:
  - fact: Makefile:108 runs `kubectl wait --for=create job/<name> --timeout=2m`, and the polling loop follows it after `&&`. The merge base used only `--for=condition=...`.
  - inference: `kubectl wait --for=create` was added in kubectl 1.31. Recalled from the Kubernetes changelog; no kubectl or web access was available to check it.
- Proposed solution: State the minimum kubectl version in this row, unless the wait that F2 asks for no longer uses `--for=create`.
- Retest: The prerequisites table names a minimum kubectl version that supports `kubectl wait --for=create`, or the recipe no longer uses it.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F29 nit: At the defaults `helm test` can give up just before the Job's own deadline fires, because both are 15 minutes (reliability)

`Makefile:49-52` · Confidence: medium

- Problem: It shows only when the Job uses its whole deadline, such as with a Pod that never starts: helm reports its own timeout instead of the Job's `DeadlineExceeded`.
- Evidence:
  - fact: Makefile:51-52 default both waits to `15m`; values.yaml:99 sets `activeDeadlineSeconds: 900`, and neither harness values file overrides it.
  - fact: Makefile:104 asks for a wait "no shorter than its suite.activeDeadlineSeconds", and the chart README (lines 69-70) for one "at least as long as" it. Both allow equal values.
  - inference: The deadline counts from the Job's `status.startTime`, which the Job controller sets after helm has created the Job, so with equal values helm's timer ends first.
- Proposed solution: Make the default waits longer than the Job's deadline by a margin, such as `16m`, and have Makefile:104 and the chart README, its `--timeout 15m` example included, ask for a wait longer than `suite.activeDeadlineSeconds`.
- Retest: With the defaults, the `helm test` wait is longer than `activeDeadlineSeconds`, and the documented rule for raised values asks for the same order.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F30 nit: Nothing explains why `run-suite` deletes the Job first, although the chart's hook policy already deletes it (comments)

`Makefile:105` · Confidence: high

- Problem: The line looks redundant. Without it the target can print the log of the previous run.
- Evidence:
  - fact: Makefile:106 deletes the Job. templates/suite.yaml:12-13: "`helm test` deletes the Job of the previous run before it creates this one, and keeps it afterwards".
  - inference: Makefile:107-110 starts `helm test` in the background and at once waits for the Job to exist, so the finished Job of the previous run can satisfy the wait before Helm replaces it.
- Suggestion:

  ```text
  # The Job of the previous run is deleted first: otherwise the wait and the log
  # could pick up that Job before `helm test` replaces it.
  define run-suite
  ```

- Retest: The comment on `run-suite` gives the reason for the delete, or the recipe no longer needs it.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F31 nit: A misspelled key in the test-stand values is ignored with no error, because the chart has no `values.schema.json` (formats)

`helm-templates/authz-test-stand/values.yaml:18-28` · Confidence: high

- Problem: The install succeeds, and the mistake shows up only as failing suite cases.
- Evidence:
  - fact: helm-templates/authz-agent/ and helm-templates/authz-policy-admin/ each have a values.schema.json, though both allow unknown top-level keys; helm-templates/authz-test-stand/ has none.
  - fact: templates/idp.yaml:2 reads `.Values.idp.realms`, whose default is `parity`; templates/pip-stub.yaml:3 is `{{- if $instance.config }}`, so a misspelled `config` only skips the rule file.
- Reproducer:

  ```yaml
  idp:
    enabled: true
    realm: e2e   # current: ignored, the parity realms are imported
                 # expected: the install fails and names idp.realm
  ```

- Proposed solution: Add a `values.schema.json` that lists the members of `idp`, `pipStub.instances.*`, `tenantManager`, `clientCredentials`, and `suite`, and rejects unknown ones in those objects.
- Retest: `helm lint` or `helm template` with `idp.realm: e2e`, and separately with `pipStub.instances.pip-mock.confg: x.yaml`, fails and names the unknown key.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F32 nit: The comment on `RequestURI` is hard to parse: "a caller that encodes a value in the path differently from one that does not can be told apart" (naive-reader)

`test/integration/pipstub/main.go:74-77` · Confidence: high

- Evidence:
  - fact: TestHandlePIP_RecordsTheRequestTargetAsSent (main_test.go:276-286) shows the case it means: `path` holds the decoded path without the query, `requestUri` the target as sent.
- Suggestion:

  ```go
  	// RequestURI is the request target as it arrived, before the path is
  	// decoded and the query is split off. It shows how the caller encoded a
  	// value in the path: Path is the same for /users/a%2Fb and /users/a/b.
  	RequestURI string              `json:"requestUri"`
  ```

- Retest: The comment states in one readable sentence what `requestUri` shows that `path` does not.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F33 nit: The comment on `TAG` calls it the release version of tenant-manager, whose image the release does not publish (naive-reader)

`helm-templates/authz-test-stand/values.yaml:9-12` · Confidence: high

- Problem: A reader who turns the emulator on expects a published image under the release tag.
- Evidence:
  - fact: values.yaml:9-10: "Tag and pull policy of the images this repository builds, pip-stub, authz-parity-suite, and tenant-manager: the release version."
  - fact: values.yaml:58-59, on `tenantManager`: "The release does not publish its image, so a stand that turns it on names one."
- Suggestion:

  ```yaml
  # Tag and pull policy of the pip-stub, suite, and tenant-manager images. For the
  # images the release publishes, pip-stub and authz-parity-suite, the tag is the
  # release version. Keycloak has its own image and pull policy below.
  TAG: ''
  ```

- Retest: The comment on `TAG` does not promise a release version for an image the release does not publish.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F34 nit: The new paragraph of the pip-stub package comment compares with an earlier version: "as it did before the default route existed" (comments)

`test/integration/pipstub/main.go:37-38` · Confidence: high

- Evidence:
  - fact: main.go:37-38. The commit message already records the comparison.
- Suggestion:

  ```go
  // A stub nobody configures with it answers an unrouted request 404.
  ```

- Retest: The paragraph on the default route describes the current behavior without comparing it to a previous version.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F35 nit: The message of 8b85515c says "The parity realm gains a second tenant realm", but the new realm is a sibling, and the parity realm itself gains five clients (change-description)

no line · Confidence: high

- Problem: Someone who later runs `git blame` on the tenant clients in parity-realm.json finds no mention of them.
- Evidence:
  - fact: The commit adds parity-mt-b-realm.json as a separate realm file.
  - fact: It also adds to parity-realm.json the clients `parity-m2m-tenant-a`, `-tenant-b`, `-tenant-unknown`, `-tenant-empty`, and `parity-end-user-tenant-a`, the roles `ROLE_MT_READER` and `ROLE_MT_ADMIN`, and four users.
- Proposed solution: Say that the parity stand gains a second realm, parity-mt-b, and that the parity realm gains the clients, roles, and users of the two-tenant cases, as far as they stay in this change.
- Retest: The message says that the parity stand gains the realm parity-mt-b, and names the additions that remain in parity-realm.json.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F37 nit: REALM-DESCRIPTION.md lists two realm files for the harness Keycloak, which imports four (docs-pages)

`test/k8s/authn/REALM-DESCRIPTION.md:82` · Confidence: high

- Evidence:
  - fact: build/authz-agent-transfer/Dockerfile:27 copies `test/k8s/authn/*-realm.json`, which matches four files, the two tenant realms included.
- Suggestion:

  ```markdown
     which runs Keycloak with every `*-realm.json` file of this directory.
  ```

- Retest: The step names all four realm files, or the pattern that selects them.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F38 nit: No values file, test, or page uses `suite.secretEnv`, and no commit message mentions it (intent-scope)

`helm-templates/authz-test-stand/values.yaml:102-103` · Confidence: high

- Evidence:
  - fact: A search for `secretEnv` finds only values.yaml:103 and templates/suite.yaml:49.
- Proposed solution: Remove it here and in templates/suite.yaml until a stand needs it, or show its use in the chart README.
- Retest: `suite.secretEnv` is gone, or a page or a values file in the repository shows it in use.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F39 nit: The comments above the three new pip-stub tests repeat the test names and the table rows; delete them (tests)

`test/integration/pipstub/main_test.go:222-225` · Confidence: high

- Problem: A new row has to be repeated in the comment, or the comment goes stale.
- Evidence:
  - fact: The comment lists the outcomes of the rows at main_test.go:235-242, whose names already state them. main_test.go:259-260 and main_test.go:274-275 restate the names of the other two tests.
- Retest: No comment above these tests restates its name or its rows.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

## Class C2: Fixtures and generator steps arrive before the cases that use them

Root cause: The change brings the user merge, the tenant fixtures, and the text about them ahead of the parity cases that need them, so nothing exercises them and their descriptions point to things the repository does not have.

### F8 minor: Nothing in the repository runs the user merge, `profile.jq`, or the duplicate checks on a user, because `testdata/realm/` holds no user file (tests, simplicity)

`build/authz-agent-transfer/Dockerfile:39-46` · Confidence: high

- Problem: If the merge loses a user, builds a wrong last name, or accepts a duplicate, nothing fails until the first user file arrives, and then it shows as a parity mismatch or a refused password grant.
- Evidence:
  - fact: test/parity/suite/testdata/realm/ holds only README.md; the message of 8b85515c says "none so far".
  - fact: With no user file, the filter at Dockerfile:43 leaves the 14 users of parity-realm.json as they are, so `profile` is never applied.
  - fact: Run by hand with jq 1.7 on two users, the filter gives `parity-r29-level-m2m` the last name `R29LevelM2M` and keeps a declared `firstName`, and a second `parity-reader` makes the check exit 1. The code is right today; no committed check repeats this.
- Reproducer:

  ```bash
  echo '[{"username":"parity-r29-level-m2m"},{"username":"parity-x","firstName":"Keep"}]' > users.json
  jq -c -L build/authz-agent-transfer 'include "profile"; map(profile)' users.json
  # expected, and asserted by no check: lastName R29LevelM2M for the first, firstName Keep for the second
  ```

- Proposed solution: Copy parity-realm.json unchanged, and add the merge, `profile.jq`, the checks, and the README of `testdata/realm/` with the first user file. If they stay in this change, add a check that runs the same filter on fixture users: one with no profile fields, one with some of them, a duplicate username, and a duplicate id.
- Retest: Either the stage has no merge step, or replacing the body of `profile` with `.`, and separately deleting the username check, each makes a CI check fail.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F12 minor: The parity realm gains tenant clients, users, and roles that no test uses, and their descriptions name a test and a policy the repository does not have (tests, comments, intent-scope)

`test/k8s/parity/idp-seed/parity-realm.json:28-35` · Confidence: high

- Problem: A maintainer who follows the descriptions finds nothing, and cannot tell whether the cases were removed or never added, or which fixtures may change.
- Evidence:
  - fact: Added to parity-realm.json: the clients `parity-m2m-tenant-a`, `-tenant-b`, `-tenant-unknown`, `-tenant-empty`, and `parity-end-user-tenant-a`; the users `mt-a`, `mt-a-admin`, `parity-r29-scope`, and `parity-r30-scope`; and the claim mapper `parity-level-claim`.
  - fact: A search of the repository finds these names only under test/k8s/parity/idp-seed/, whose README describes some of them.
  - fact: parity-realm.json:30 cites `TestTenantScopedDecisions`, parity-realm.json:34 "the wildcard policy of tenant A", and parity-mt-b-realm.json:14 "which is what t9a asserts". None of the three exists elsewhere in the repository.
  - inference: The harness proves only that Keycloak imports the files, so a wrong claim or role in them stays unseen.
- Proposed solution: Move the fixtures to the change that adds the cases. If they stay, describe each role by its purpose, without the names of the missing test and policy, and say in the idp-seed README that the cases follow.
- Retest: Every test, case, and policy that the seed realm files name exists in the repository, and every added client and user is used by a test or listed in the idp-seed README as not yet used.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F13 minor: test/parity/README.md says the parity realm holds the users of `suite/testdata/realm/`, but that directory holds none (docs-pages)

`test/parity/README.md:69-71` · Confidence: high

- Problem: A reader who looks for the users, or for the cases that need them, finds neither.
- Evidence:
  - fact: test/parity/README.md:69-71: "The `parity` realm it imports also holds the users of `suite/testdata/realm/`, so the cases that need those users run on the kind harness with no partial import."
  - fact: test/parity/suite/testdata/realm/ holds only README.md at the reviewed head.
- Proposed solution: Leave the passage to the change that adds the first user file, or describe the directory as the place to add users and say that it holds none yet.
- Retest: The page makes no statement that users from `suite/testdata/realm/` are in the realm while the directory has no `*.json` file.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Class C3: Texts still count two images

Root cause: The change adds three components to docker-dev-config.json and a third chart, and texts that state the old number or speak of "both" were not updated.

### F27 minor: README.md still says that CI builds "both" images, that each image has its Dockerfile under `build/`, and that each chart takes a resource profile (change-reach, docs-pages)

`README.md:59` (outside the diff) · Confidence: high

- Evidence:
  - fact: README.md:59: "CI builds both via `.github/docker-dev-config.json`". That file now lists five components.
  - fact: README.md:51: "Each image has its own Dockerfile under `build/`". .qubership/docker.cfg builds pip-stub and the parity suite from test/integration/pipstub/Dockerfile and test/parity/suite/Dockerfile.
  - fact: README.md:40-42: "Each chart takes its sizing from a resource profile in its `resource-profiles/` directory". helm-templates/authz-test-stand has no such directory; its sizing is in values.yaml.
- Proposed solution: Say that CI builds the images `.github/docker-dev-config.json` lists, limit the other two statements to the agent and authz-policy-admin, and name the test-stand chart in *Charts*.
- Retest: Every "each" and "both" in *Charts* and *Building images* holds for authz-test-stand and for all components of .github/docker-dev-config.json.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F36 nit: `.github/docs-for-publication-task.md` still calls `docker-dev-config.json` a "two-entry array", and it now has five entries (change-reach)

`.github/docs-for-publication-task.md:76-79` (outside the diff) · Confidence: high

- Evidence:
  - fact: docs-for-publication-task.md:77-78: "The two-entry array in this repository's `docker-dev-config.json`". .github/docker-dev-config.json now lists five components.
- Proposed solution: Drop the count.
- Retest: The file states no number of entries, or the number that docker-dev-config.json has.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Held until the code is settled

### F28 minor: Fold 5dcb6be8 into 8b85515c: it corrects a timeout and a README command that 8b85515c introduces in this same branch (change-description)

no line · Confidence: medium

- Problem: The message describes failures that main never had, and a bisect can stop on commits whose chart README gives a command that the last commit calls broken.
- Evidence:
  - fact: `git show 8b85515c:helm-templates/authz-test-stand/README.md` contains `helm test authz-test-stand --timeout 15m --logs`, and the Makefile of 17b17fcf has the literal `--timeout 15m`. Neither exists at the merge base.
  - fact: 5dcb6be8 says that "a suite given a longer deadline in its values still failed after 15 minutes" and that the chart README "told a stand outside kind to run `helm test authz-test-stand --logs`".
  - inference: Recent subjects on main without a pull request number suggest that branch commits survive the merge.
- Proposed solution: Keep the note on `make e2e-down` in the message of 8b85515c, since it belongs to the switch from `kubectl apply` to Helm.
- Retest: No commit in the branch only corrects text or a recipe that an earlier commit of the branch adds.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

## Needed to complete the review

- Does the entrypoint of qubership-core-base:2.4.2 run with a read-only root filesystem? The chart now sets readOnlyRootFilesystem on pip-stub and the suite images, which start through that entrypoint; if it writes outside /tmp, they do not start. The repository states only for the alpine-2.5.8 variant that the entrypoint writes nothing in such a Pod (helm-templates/authz-policy-admin/templates/deployment.yaml:134-137). A green run of the CI jobs "Kind end-to-end" and "Parity on kind" at this head settles it.
- Does the pinned qubership-core-base:2.4.2 digest include linux/arm64? The dev and release builds now build pip-stub and the parity suite on it for that platform, and a missing platform fails them. The arm64 builds at the base used only the alpine-2.5.8 variant, so they do not answer it.
- Does Helm render and lint the chart, and do the Go tests pass? Neither helm nor go is installed here, so the templates and the Go code were only read. The CI job "Chart lint and render" and the Build workflow at this head settle it.
