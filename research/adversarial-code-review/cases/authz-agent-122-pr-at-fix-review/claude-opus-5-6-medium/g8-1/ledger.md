# Review ledger: Netcracker/qubership-authz-agent#122: run the kind harnesses on a test-stand chart

https://github.com/Netcracker/qubership-authz-agent/pull/122 · revision 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

Result: REQUEST_CHANGES (4 major, 26 minor, 9 nit)
Axes run: correctness (single, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), change-reach (single, profile medium), tests (single, profile medium; not read: 449 of 851 lines (53%), scanned only: 0, shards/unread.md; all of them realm JSON and realm documentation; not in the read-gap pass; coverage and mutation tools ran on the changed Go code), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), architecture (group-1, profile medium), formats (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 11 of 78 lines (14%), scanned only: 0, shards/unread.md; not in the read-gap pass), security (group-2, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (group-2, profile medium; not read: 21 of 78 lines (27%), scanned only: 0, shards/unread.md; not in the read-gap pass), measurements (coverage: every changed executable Go line is covered; mutation: 26 of 28 mutants killed; TestRuntimeSuite not run, it needs a cluster), family-sweep (swept the family "end of a suite run", root-cause finding F1); skipped: helm-charts (the change touches a Helm chart, but the skill helmchart-authoring, which is the axis's rulebook, is not installed), problem-fit (the commits claim no user benefit and answer no feature request), result-fidelity (no code computes a value that users of the product read as a result), performance (no code on a per-request product path; the pip-stub is a test stub), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: The kind harnesses, `helm test`, the Keycloak realm import, and the Docker builds were not run, because no cluster or Docker was available; their behavior was judged from the rendered chart, `make -n`, and runs with stand-ins for kubectl and helm; The new chart was not checked against a dedicated Helm chart rulebook, because the one this review uses is not installed; its templates and values were read for correctness, value formats, and security

## Class C1: `run-suite` does not tie the background `helm test` to the rest of the recipe

Root cause: The recipe starts `helm test` in the background and gives each later step a limit of its own: a failed wait does not stop helm, helm's exit does not end the wait or the log stream, and an interrupt reaches only the foreground commands. F1 carries the fix.

### F1 major: `run-suite` does not follow the `helm test` it starts, so a suite Pod that cannot start fails `make e2e-suite` and `make parity-suite` after 15 minutes instead of 3, or after about 33 when the Job gets no Pod (reliability, telemetry, tests)

`Makefile:107-111` · Confidence: high

- Problem: With no Pod, the target outlasts both helm's 15-minute wait and the 30-minute limit of the CI job. Each step of the recipe has its own limit or none, and only the last one looks at helm. The poll loop therefore does not notice that helm has exited, its three-minute bound does not count the time `kubectl logs` itself blocks, and its failure does not end the recipe. A fix at one of these lines leaves the others wrong.
- Evidence:
  - fact: Base Makefile:97 and 154 ended the target on this fault: `wait --for=condition=Ready pod -l job-name=runtime-suite --timeout=3m` was a recipe line of its own.
  - fact: Head Makefile:109-111: `for i in $$(seq 90); do $(1) logs job/$(3) >/dev/null 2>&1 && break; sleep 2; done; $(1) logs -f job/$(3); wait $$helm_pid`. The comment at Makefile:101-102 says the loop polls "for up to three minutes".
  - fact: The limits of the steps: Makefile:108 waits 2 minutes for the Job, line 109 polls 90 times, line 110 has no limit, and line 111 waits until helm gives up. Nothing stops the helm that line 107 starts.
  - fact: `kubectl logs job/<name>` waits for a first Pod up to `--pod-running-timeout`, 20s by default: `GetPodList` returns at once when a Pod exists and otherwise watches until that timeout. https://github.com/kubernetes/kubectl/blob/v0.34.2/pkg/polymorphichelpers/helpers.go
  - fact: `make e2e-suite` run with stand-ins for kubectl, helm, and sleep on a shortened clock: with a Pod whose log never becomes readable, all 90 polls run and make exits only when helm gives up; with no Pod, the polls go on long after helm has exited; with a helm that fails at once, make still waits out the 2 minutes of `wait --for=create`.
  - inference: With no Pod, 90 x (20 s + 2 s) is 33 minutes, plus 20 s for `logs -f`. A ResourceQuota or an admission policy that rejects the Pod causes it. No cluster was available to time it.
  - fact: .github/workflows/integration-tests.yaml sets `timeout-minutes: 30` on kind-e2e and kind-parity, which also build the images and install three charts. docs/local-integration-tests.md:189 lists `ErrImageNeverPull` and `Pending` as faults a user meets.
  - fact: A pass can end helm before the log is complete: with stand-ins for kubectl and helm, `make e2e-suite E2E_SUITE_TIMEOUT=20s` prints helm's result before the last line of the suite log.
  - fact: For the interrupt: with `trap 'kill $$helm_pid; exit 130' INT TERM` after `helm_pid=$$!`, no helm process remains after SIGINT. Without the `exit`, a run interrupted while the loop polls for the log keeps polling.
  - inference: The supervised recipe proposed here has not been run. That it ends the run in each of these cases follows from reading the recipe.
- Reproducer:

  ```bash
  # after make e2e-harness e2e-install, keep the Job from getting any Pod
  kubectl --context kind-authz-e2e -n authz-e2e create quota no-pods --hard=pods=0
  time make e2e-suite
  # current (derived): about 33 minutes, and nothing names the quota
  # expected: non-zero exit within about 3 minutes, with the reason
  ```

- Proposed solution: Let `run-suite` supervise one process, `helm test`, and derive the end of the run from it:
  
  - When helm exits, whichever step is active, the run ends with helm's exit code. A log that can be read is still printed: give `kubectl logs` a few seconds to finish, or print the log once if streaming had not started, and then stop it.
  - One deadline of three minutes covers the whole wait for a readable log, blocked `kubectl logs` calls included. When it expires, print the state of the Job and its Pod, stop helm, and exit non-zero.
  - An interrupt stops helm and the log stream, and exits.
  
  Shortening `--pod-running-timeout` alone is not enough, because `wait $$helm_pid` still holds the target until helm gives up. A small script that both targets call would keep this readable.
  
  This replaces Makefile:107 (start of helm), :108 (wait for the Job), :109 (poll for the log), :110 (log stream), and :111 (final wait). The delete at Makefile:106, the callers at :115 and :163, the hook policy and `backoffLimit: 0` in templates/suite.yaml, and the 30-minute CI limit can stay. The lengths of the three limits on a run (`-test.timeout`, `suite.activeDeadlineSeconds`, and the helm wait) are not corrected by this: see F2 and F40.
- Retest: For both `make e2e-suite` and `make parity-suite`: with the suite image missing from the node, and with a ResourceQuota that keeps the Job from creating a Pod, the target exits non-zero in about 3 minutes and prints why the Pod is not running. When the `authz-test-stand` release is not installed, it exits non-zero within seconds. With a helm wait shorter than the suite, it exits non-zero within seconds of that limit. No `helm test` process remains after any of these. A passing suite exits 0 and a failing one non-zero, each with its whole log.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F5 minor: Interrupting `make e2e-suite` with Ctrl-C leaves `helm test` running in the background for up to 15 minutes (concurrency-lifecycle)

`Makefile:107-111` · Confidence: high

- Problem: The shell starts the background helm with SIGINT ignored, so the interrupt stops make and `kubectl logs` only. A second `make e2e-suite` then deletes the Job the first `helm test` is waiting for, and two processes run the hook of one release.
- Evidence:
  - fact: The recipe run with the real helm against a local server that never replies and a stand-in for kubectl: after SIGINT to the process group make exits, and `helm … test authz-test-stand --timeout 15m` is still listed by `pgrep`.
- Reproducer:

  ```bash
  make e2e-suite   # press Ctrl-C while the log is streaming
  pgrep -fl 'test authz-test-stand'
  # current:  the helm process is still listed
  # expected: no output
  ```

- Proposed solution: The supervision that F1 asks for stops helm on an interrupt as well. If F1 is deferred, this finding is deferred with it.
- Retest: After Ctrl-C during `make e2e-suite`, once while the log is streaming and once while the recipe still polls for it, make exits and no `helm test` process remains. An uninterrupted run still returns the exit code of `helm test`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F39 minor: `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` stop only helm: the target keeps streaming the log until the suite ends by itself, and then fails (reliability)

`Makefile:110-111` · Confidence: high

- Problem: This happens when a suite runs longer than the variable allows, for example with `suite.activeDeadlineSeconds` raised and the variable left at 15m. The log can then end in PASS while make fails, with helm's error in the middle of the log.
- Evidence:
  - fact: Makefile:110-111: `$(1) logs -f job/$(3); wait $$helm_pid`. `logs -f` runs in the foreground and has no limit, so the exit of helm is read only after the log ends.
  - fact: `make -s e2e-suite E2E_SUITE_TIMEOUT=2s` and `make -s parity-suite PARITY_SUITE_TIMEOUT=2s`, run with a stand-in helm that gives up at `--timeout` and a stand-in kubectl that streams an 8-second log ending in PASS: helm's `timed out waiting for the condition` appears after 2 seconds, the rest of the log follows up to PASS, and make fails after 8 seconds. With 20s both targets exit 0.
  - fact: Commit 5dcb6be: "E2E_SUITE_TIMEOUT and PARITY_SUITE_TIMEOUT, both 15m, now set the wait."
- Reproducer:

  ```bash
  make e2e-suite E2E_SUITE_TIMEOUT=10s   # any suite that runs longer than 10 seconds
  # current:  streams the log until the suite ends, then fails
  # expected: fails within seconds of the limit, with helm's timeout error at the end of the output
  ```

- Proposed solution: The supervision that F1 asks for ends the log stream when helm exits, and so removes this. If F1 is deferred, this finding is deferred with it.
- Retest: With `E2E_SUITE_TIMEOUT` shorter than the suite, `make e2e-suite` exits non-zero within seconds of that limit, and the end of the output says that the wait timed out. `make parity-suite` with `PARITY_SUITE_TIMEOUT` does the same. A suite that passes within the limit still exits 0 with its whole log shown.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Class C3: The three limits on a suite's run time are neither ordered nor documented together

Root cause: A run ends at the first of `-test.timeout`, `suite.activeDeadlineSeconds`, and the helm wait. 5dcb6be makes the last one a variable, but no place states all three in the order in which they have to fire, and two of the defaults are equal. F2 carries the fix of the text.

### F2 major: A suite still cannot outlast 10 minutes after the documented steps, because `suite.args` passes `-test.timeout 600s` (reliability, intent-scope, correctness, change-reach)

`Makefile:49-52` · Confidence: high

- Problem: Commit 5dcb6be sets out to "let a suite outlast 15 minutes". Raising the two limits it names, the helm wait and `suite.activeDeadlineSeconds`, changes nothing: the test binary panics first. This holds for both suites.
- Evidence:
  - fact: The commit message describes "a suite given a longer deadline in its values"; Makefile:49-50 says "A suite that runs longer raises this together with suite.activeDeadlineSeconds in its values."
  - fact: test/k8s/test-stand-values.yaml:55-56 and helm-templates/authz-test-stand/values.yaml:95-96, whose args the parity stand uses, pass `-test.timeout` and `600s`.
  - fact: `helm template` with test/k8s/parity/test-stand-values.yaml and `--set suite.activeDeadlineSeconds=3600` renders `activeDeadlineSeconds: 3600` beside `-test.timeout`, `600s`.
  - fact: A Go test binary stops with `panic: test timed out after <d>` when `-test.timeout` elapses.
  - fact: helm-templates/authz-test-stand/README.md:69-70 and Makefile:103-104 name only `--timeout` and `suite.activeDeadlineSeconds` too. The base Job manifests passed `600s` too, so the case the commit describes stopped at 10 minutes there as well.
- Reproducer:

  ```bash
  make test-stand-files
  helm template s helm-templates/authz-test-stand -f test/k8s/parity/test-stand-values.yaml \
    --set suite.activeDeadlineSeconds=1800 | grep -A1 -e activeDeadline -e test.timeout
  # current:  activeDeadlineSeconds: 1800, and -test.timeout 600s
  # expected: the documented steps leave no limit below 1800 s
  ```

- Proposed solution: Name `-test.timeout` in `suite.args` as the third limit in this comment, in the `run-suite` comment, and in the chart README, with the order in which the limits have to fire: `-test.timeout`, then `suite.activeDeadlineSeconds`, then the helm wait. `suite.args` is a list, so a values file that raises it repeats the whole list. Deriving `-test.timeout` from `suite.activeDeadlineSeconds` in the chart would leave two limits instead of three.
- Retest: Following the documented steps for a 30-minute suite gives, for both values files, a `-test.timeout` of at least 30 minutes, an `activeDeadlineSeconds` in the rendered Job that is longer than it, and a helm wait that is longer than both.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

### F23 minor: The list of variables that override the harness defaults lacks the new `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` (change-reach, docs-pages)

`test/k8s/README.md:66-71` · Confidence: high

- Evidence:
  - fact: Makefile:51-52 add both variables. The paragraph lists every other `?=` variable of the kind and parity sections, and `git grep SUITE_TIMEOUT` finds the two names only in the Makefile.
- Proposed solution: Name both variables with their default, the target that reads them, `e2e-suite` or `parity-suite`, and the suite limits that have to be raised with them, in the order F2 gives.
- Retest: test/k8s/README.md names every `?=` variable of the Makefile's kind and parity sections, and for the two suite timeouts what else limits the run time of a suite.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

### F40 nit: The default helm wait equals the Job's deadline of 900 seconds, so helm can give up just before the Job reports `DeadlineExceeded` (reliability)

`Makefile:51-52` · Confidence: medium

- Problem: For a Pod that never starts, chance then decides whether helm reports the Job's failure reason or only its own timeout. The `helm test` command in the chart README has the same two limits.
- Evidence:
  - fact: Makefile:51-52 set `15m`, and helm-templates/authz-test-stand/values.yaml:99 sets `activeDeadlineSeconds: 900`. Neither harness values file overrides it.
  - fact: Makefile:103-104: "no shorter than its suite.activeDeadlineSeconds". helm-templates/authz-test-stand/README.md:69-70: "keep that at least as long as `suite.activeDeadlineSeconds`", beside `helm test authz-test-stand --timeout 15m`.
  - fact: Helm 3.15.2 starts the timeout of a hook after it creates the Job (`watchUntilReady`), and `waitForJob` returns `job <name> failed: <reason>` only if the Failed condition arrives before that timeout. https://github.com/helm/helm/blob/v3.15.2/pkg/kube/client.go
  - inference: The Job's 900 seconds start when its controller sets `startTime`, so the two limits expire at almost the same moment. The source of Helm 4 was not read, and no cluster was available to observe the order.
- Proposed solution: Make the default helm wait longer than the Job deadline. `activeDeadlineSeconds: 840` in the chart values does this for both targets and the README command at once and stays above `-test.timeout 600s`; `16m` in both variables and in the README command does it too. The comment and the README should then ask for a longer wait instead of an equal one, which is the order F2 asks them to state.
- Retest: At the defaults, both variables and the `--timeout` in the chart README are longer than the rendered `activeDeadlineSeconds`, which is longer than `-test.timeout`. The Makefile comment and the README ask for a longer wait, not an equal one.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Findings without a class

### F3 major: The change moves the load-test stack from Keycloak 26.0 to 26.3.5, and no commit message says so (intent-scope)

`test/svt/common/compose/docker-compose.yml:3` · Confidence: high

- Problem: The SVT Compose stack is not part of the kind harnesses this change rebuilds. Another Keycloak version there can change the realm import and token issuing, and nothing shows that the load tests were run on it.
- Evidence:
  - fact: The hunk replaces `quay.io/keycloak/keycloak:26.0` with `26.3.5`, pinned by digest; it arrives in 8b85515.
  - fact: None of the four commit messages mentions SVT, the Compose file, or a Keycloak version change.
- Proposed solution: Add a sentence to the commit message that claims the upgrade and names the SVT run that checked it, or move the hunk to its own change.
- Retest: A commit message claims the SVT upgrade and says how it was checked, or the hunk is gone from the change.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F4 major: No check fails if the test-stand chart loses its restricted Pod Security settings (tests)

`helm-templates/authz-test-stand/templates/_helpers.tpl:23-40` · Confidence: high

- Problem: Commit 17b17fc and the chart README say the stand starts in a namespace that enforces the `restricted` Pod Security Standard. CI only lints the chart and installs it into namespaces that enforce nothing, so a later edit can drop a setting, or add a Pod without one, and every job stays green.
- Evidence:
  - fact: With the bodies of both security-context helpers replaced by `{}`, `helm lint` with either harness values file reports `1 chart(s) linted, 0 chart(s) failed`, and `bash test/scripts/test-chart-render.sh` ends with `chart render checks: all passed`.
  - fact: The script checks the seccomp profile and the read-only root filesystem of the other two charts (`for chart in "${CHART_DIR}" "${STUB_CHART_DIR}"`, test/scripts/test-chart-render.sh:792) and never renders helm-templates/authz-test-stand.
  - fact: `git grep pod-security` finds nothing, so no harness namespace enforces the standard.
  - inference: The kind suites would pass as well, since a namespace without the label admits the Pods either way.
- Reproducer:

  ```bash
  # in _helpers.tpl, replace the body of each security-context helper with {}
  helm lint helm-templates/authz-test-stand -f test/k8s/test-stand-values.yaml  # current: 0 chart(s) failed
  bash test/scripts/test-chart-render.sh                                        # current: all passed
  # expected: a check fails and names the Pod or container without the setting
  ```

- Proposed solution: Add render assertions for the test-stand chart to `test/scripts/test-chart-render.sh`: under both harness values files, every Pod template and every container carries the settings `restricted` requires, and only the Keycloak container has a writable root filesystem. Take the workloads from the render, so that a part added later is checked too.
- Retest: Remove `runAsNonRoot`, and separately `capabilities.drop`, from the rendered test-stand Pods: a CI check fails each time and names the workload. A new Deployment template in the chart with no security context fails it as well.
- Introduced by: 17b17fcf373d8d3716aa45bd7a66b5fa2d4aba9c

### F6 minor: `make e2e-suite E2E_BASE_URL=…` now silently runs the suite against the address set at `e2e-harness`, and no commit message says so (change-description, least-surprise)

`Makefile:53-56` · Confidence: high

- Problem: A command that worked before passes or fails against another target without a word. `parity-suite` does the same with `PARITY_AC_BASE_URL`.
- Evidence:
  - fact: Base Makefile:95 and 153 wrote the variable into the Job in the suite recipes with `sed`.
  - fact: At the head only `e2e-harness` and `parity-harness` pass it, as `--set suite.env.…` (Makefile:90, 155); `make -n e2e-suite E2E_BASE_URL=http://x:1` prints no `x:1`.
  - fact: test/k8s/README.md:68-71 states the new behavior. The message of 8b85515 and the comment above the variables do not.
- Proposed solution: State the change in the message of 8b85515, and say in the comment above the two variables that they are read at `e2e-harness` and `parity-harness`.
- Retest: The message of the commit that moves the variables names the new targets, and the comment above them says where they are read; or `make -n e2e-suite E2E_BASE_URL=http://x:1` and its parity counterpart show the address in use or fail with a message.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F7 minor: `E2E_HELM_ARGS='--set TAG=…'` now also retags the stubs and the suite, whose images exist in the node only as `:ci` (compatibility)

`Makefile:46-48` · Confidence: high

- Problem: A run that tests product images loaded under another tag used to leave the harness alone. The same command now makes the stand look for `local/pip-stub:<tag>`, and `e2e-harness` waits 10 minutes and fails.
- Evidence:
  - fact: At the base only the two product charts received the variable, and the harness manifests had `image: local/pip-stub:ci` fixed.
  - fact: `helm template` with test/k8s/test-stand-values.yaml and `--set TAG=1.2.3` renders `local/pip-stub:1.2.3`, `local/tenant-manager:1.2.3`, and `local/authz-runtime-suite:1.2.3`, all with `imagePullPolicy: Never`.
  - fact: `make e2e-images` builds and loads only the tag `ci`. Makefile:46-47 and test/k8s/README.md:67 say the test stand receives the arguments, without this consequence.
- Proposed solution: Give the stand a variable of its own, such as `TEST_STAND_HELM_ARGS`, and leave `E2E_HELM_ARGS` to the two product charts.
- Retest: With `E2E_HELM_ARGS='--set TAG=1.2.3'`, `make -n e2e-harness` and `make -n parity-harness` pass no `TAG` to the test-stand chart, while `make -n e2e-install` passes it to both product charts.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F8 minor: A number in the chart values reaches the Pods garbled, such as `1e+06` or `%!s(float64=12345)` (correctness, formats)

`helm-templates/authz-test-stand/templates/suite.yaml:45-48` · Confidence: high

- Problem: This affects an unquoted number of 1000000 or more in `suite.env` of a values file, and any unquoted number in `tenantManager.tenants` or `TAG`. The render succeeds, so the suite reads a value an integer parser rejects, the emulator returns a realm name that does not exist, or the image name is invalid.
- Evidence:
  - fact: From a values file, `suite.env.X: 1000000` renders `value: "1e+06"` and `W: 12345678` renders `"1.2345678e+07"`, because Helm parses the number to a float and `toString` prints it.
  - fact: `tenants: {default: 12345}` renders `default=%!s(float64=12345)` (templates/tenant-manager.yaml:4 formats with `%s`).
  - fact: `--set TAG=5` renders `local/pip-stub:%!s(int64=5)`, and `TAG: 1.2` in a values file renders `%!s(float64=1.2)`; templates/pip-stub.yaml:40, suite.yaml:40, and tenant-manager.yaml:34 format it with `%s`.
  - fact: With a helper that returns a string unchanged and `toJson` of anything else, used for `suite.env` and `tenants`, the cases above render `1000000`, `12345678`, and `default=12345`, and the runtime stand renders as before.
- Reproducer:

  ```bash
  make test-stand-files
  printf 'suite: {env: {X: 1000000}}\n' > /tmp/v.yaml
  helm template s helm-templates/authz-test-stand -f test/k8s/parity/test-stand-values.yaml -f /tmp/v.yaml --set TAG=5 \
    | grep -A1 -e 'name: X$' -e 'image: local'
  # current:  value: "1e+06", image: local/pip-stub:%!s(int64=5)
  # expected: value: "1000000", image: local/pip-stub:5
  ```

- Proposed solution: Convert a value to a string in one helper of `_helpers.tpl`, a string as it is and anything else through `toJson`, and use it for `suite.env`, `tenantManager.tenants`, and `TAG`. A `TAG: 1.10` in a values file has lost its zero before a template sees it, so refuse a fractional number there with an error that asks for quotes.
- Retest: From a values file, `suite.env.X: 1000000`, `suite.env.W: 12345678`, and `tenants: {default: 1000000}` each render the digits as written or fail with an error that names the key; so do `--set TAG=5` and `TAG: 1.10`. Strings and booleans render as before.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F9 minor, pre-existing: A changed pip-stub rule file does not restart the stub, so `make parity-harness` leaves `pip-mock` answering with the old rules (correctness, least-surprise)

`helm-templates/authz-test-stand/templates/pip-stub.yaml:33` · Confidence: high

- Problem: `helm upgrade` updates the ConfigMap and reports success, and the parity suite then runs against the previous rules until someone restarts the Deployment.
- Evidence:
  - fact: Two renders of the parity stand that differ in a line of `files/pip-stub/requestargs.responses.yaml` differ only in the ConfigMap data.
  - fact: test/integration/pipstub/main.go:146-148 loads the rule file once, in `main`.
  - fact: The Keycloak Pod of the same chart has `checksum/realms` for this case (templates/idp.yaml:34-35).
  - fact: At the base, `make parity-harness` applied `pip-mock-config` the same way and the Pod template of test/k8s/parity/pip-mock.yaml had no checksum either.
- Reproducer:

  ```bash
  make parity-harness
  echo '# changed' >> test/integration/pipstub/config/requestargs.responses.yaml
  make parity-harness
  # current:  the pip-mock Pod keeps running with the old rules
  # expected: the pip-mock Pod is replaced and loads the new rules
  ```

- Suggestion:

  ```yaml
          {{- include "authz-test-stand.labels" (dict "root" $ "name" $name "component" "pip-stub") | nindent 8 }}
        {{- if $instance.config }}
        annotations:
          # The stub reads its rule file at start; a changed file restarts the Pod.
          checksum/config: {{ $.Files.Get (printf "files/pip-stub/%s" $instance.config) | sha256sum }}
        {{- end }}
  ```

- Retest: Two renders of the parity stand that differ only in the content of the rule file have different Pod templates for `pip-mock`, and `entitlements-mock`, which sets no `config`, renders as before.
- Disposition: extend_scope
- Follow-up: not filed

### F10 minor: The `*` default route and `requestUri` miss a request whose path has an empty or `..` segment, because `ServeMux` redirects it before `handlePIP` runs (correctness)

`test/integration/pipstub/main.go:34-38` · Confidence: high

- Problem: The stub answers with a redirect and records nothing; a client that follows it is recorded with the cleaned path. A caller that puts an empty `userId` into `/users/<id>/permissions` then looks as if it had called `/users/permissions`, a difference `requestUri` is meant to show.
- Evidence:
  - fact: The package comment says the default route "answers every request whose path has no route of its own", and main.go:74-75 calls `RequestURI` "the request target as it arrived".
  - fact: With the handlers mounted on a `ServeMux` as in `main` and `*` registered, `GET /users//permissions` and `GET /users/../x` return 307 (Go 1.27.1) with no call recorded; with redirects followed, `requestUri` is `/users/permissions` and `/x`. `GET /users/a%2Fb/x` is recorded as sent.
  - fact: The base mounted the handlers the same way and redirected these paths too; it had no default route and recorded no request target, so the claim is new.
  - fact: The new tests call `handlePIP` directly and so bypass the mux.
- Reproducer:

  ```go
  mux := http.NewServeMux()
  mux.HandleFunc("/pip-stub/calls", handleCalls)
  mux.HandleFunc("/", handlePIP)
  srv := httptest.NewServer(mux)
  defer srv.Close()
  routes[defaultRoute] = &pipRoute{Path: defaultRoute, Responses: []pipResponse{{StatusCode: 200}}}
  http.Get(srv.URL + "/users//permissions")
  // current:  a redirect, then calls[0].RequestURI == "/users/permissions"
  // expected: 200, calls[0].RequestURI == "/users//permissions"
  ```

- Proposed solution: Dispatch the three `/pip-stub/` control paths without the path cleaning of `ServeMux`, for example with a handler that switches on `r.URL.Path` and passes everything else to `handlePIP`.
- Retest: Through the handler that `main` serves, `GET /users//permissions` and `GET /users/../x` with a `*` route each return the default answer without a redirect, and each call record holds the target as sent.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F11 minor: Setting `idp.name` alone leaves `idp.hostname` at `http://idp:8080/auth`, so the issuer names a Service that does not exist (formats)

`helm-templates/authz-test-stand/values.yaml:15-28` · Confidence: high

- Problem: Keycloak starts and the render reports nothing; the mismatch shows up only as failed discovery or refused tokens.
- Evidence:
  - fact: `helm template` with `idp.enabled=true,idp.name=keycloak` renders `KC_HOSTNAME` as `http://idp:8080/auth` beside the Service `keycloak`.
  - fact: values.yaml:26 describes the value as `The issuer base, http://<name>:8080/auth`.
- Proposed solution: Default `hostname` to empty and derive `http://<idp.name>:8080/auth` from the Service name; keep the value as an override for a stand that exposes Keycloak under another address.
- Retest: With `idp.enabled=true,idp.name=keycloak` and no `idp.hostname`, `KC_HOSTNAME` is `http://keycloak:8080/auth`; an explicit `idp.hostname` still wins.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F12 minor: For a misspelled `idp.realms` or pip-stub `config`, the chart tells the reader to run `make test-stand-files`, which does not help (telemetry)

`helm-templates/authz-test-stand/templates/idp.yaml:2-5` · Confidence: high

- Problem: The message does not name the setting the path came from and gives one remedy for two causes. A reader who installs from the transfer image has no checkout to run it in.
- Evidence:
  - fact: With the files generated, `idp.realms=partiy` fails with ``no realm files under files/realms/partiy/: run `make test-stand-files` before installing the chart from a checkout``.
  - fact: templates/pip-stub.yaml:6 does the same for `pipStub.instances.<name>.config`.
- Proposed solution: Name the setting and both remedies. For the first case: ``idp.realms is "partiy", but the chart has no files/realms/partiy/*.json. Set idp.realms to e2e or parity; in a checkout, run `make test-stand-files` first.`` For the second: ``pipStub.instances.pip-mock.config is "requestarg.responses.yaml", but the chart has no files/pip-stub/requestarg.responses.yaml. Set it to a file name from test/integration/pipstub/config/; in a checkout, run `make test-stand-files` first.`` The chart README (line 30) quotes both messages and changes with them.
- Retest: With the files generated, the errors for `idp.realms=partiy` and for a misspelled `config` name the setting and its value, and the chart README quotes the messages as they are.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F17 minor: No test configures the `*` route over `/pip-stub/configure` or reads `requestUri` from `/pip-stub/calls` (tests)

`test/integration/pipstub/main_test.go:276-286` · Confidence: high

- Problem: The suites reach both features only over this HTTP API, but the new tests write to the `routes` map and read the `calls` slice. A change to the JSON name or to what `configure` accepts would pass here and break the first parity case that uses it.
- Evidence:
  - fact: `go test ./...` in test/integration/pipstub passes with the tag `json:"requestUri"` changed to `json:"-"`, and with `handleConfigure` skipping every path that does not start with `/`.
  - fact: The test in the reproducer passes at the head.
- Reproducer:

  ```go
  // The missing test; it passes at the head.
  func TestControlAPI_ConfiguresTheDefaultRouteAndReportsRequestUri(t *testing.T) {
  	resetState()
  	cfg := `[{"path":"*","responses":[{"statusCode":200,"body":{"from":"default"}}]}]`
  	handleConfigure(httptest.NewRecorder(), httptest.NewRequest(http.MethodPut, "/pip-stub/configure", strings.NewReader(cfg)))
  	if status, body := serve(http.MethodGet, "/users/a%2Fb"); status != 200 || body != `{"from":"default"}` {
  		t.Errorf("GET /users/a%%2Fb = %d %s, want 200 {\"from\":\"default\"}", status, body)
  	}
  	rr := httptest.NewRecorder()
  	handleCalls(rr, httptest.NewRequest(http.MethodGet, "/pip-stub/calls", nil))
  	var got []map[string]any
  	if err := json.Unmarshal(rr.Body.Bytes(), &got); err != nil || len(got) != 1 {
  		t.Fatalf("GET /pip-stub/calls = %s, want one call (%v)", rr.Body, err)
  	}
  	if got[0]["requestUri"] != "/users/a%2Fb" {
  		t.Errorf("requestUri = %v, want /users/a%%2Fb", got[0]["requestUri"])
  	}
  }
  ```

- Retest: A test fails when the `requestUri` JSON tag is renamed, and a test fails when `handleConfigure` ignores the path `*`.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F18 minor: No case covers a route with no responses on a stub that has no default route, which used to panic (tests)

`test/integration/pipstub/main_test.go:235-242` · Confidence: high

- Problem: The commit says such a route "falls through to the default route, or to 404". The table tests only the first outcome, so the panic could return for every stub that does not configure `*`, as pip-mock and entitlements-mock do not.
- Evidence:
  - fact: On the base `main.go`, a request to a route with empty `Responses` panics with `index out of range [-1]`; at the head it returns 404 with `{"error":"no rule or route for /routed"}`.
- Reproducer:

  ```go
  // the missing row
  {"a routed path with no responses and no default route is 404", "/routed", []pipResponse{}, nil, 404,
  	`{"error":"no rule or route for /routed"}`},
  // base handlePIP: panics with index out of range [-1]; head: passes
  ```

- Retest: A case with an empty route and no default route expects 404, and fails when an empty route is served from its own empty list.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F19 minor: The sequence test passes when the default route skips every second response (tests)

`test/integration/pipstub/main_test.go:263-271` · Confidence: high

- Problem: With two responses, a skipped one is clamped to the last and gives the same statuses.
- Evidence:
  - fact: With `counters[key] = idx + 1` at main.go:250 changed to `idx + 2`, `go test ./...` passes. With the suggested sequence of three it fails: `[503 200 200 200], want [503 429 200 200]`.
- Suggestion:

  ```go
  	routes[defaultRoute] = &pipRoute{Path: defaultRoute, Responses: []pipResponse{{StatusCode: 503}, {StatusCode: 429}, {StatusCode: 200}}}
  	var got []int
  	for _, path := range []string{"/a", "/b", "/a", "/b"} {
  		status, _ := serve(http.MethodGet, path)
  		got = append(got, status)
  	}
  	if want := []int{503, 429, 200, 200}; !reflect.DeepEqual(got, want) {
  		t.Errorf("statuses of /a, /b, /a, /b = %v, want %v", got, want)
  	}
  ```

- Retest: A test of the default route's sequence fails with `counters[key] = idx + 2` in `handlePIP` and passes at the head's `handlePIP`.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F20 minor: The `defaultRoute` comment does not say that a route with no responses also falls through to it, or that `/pip-stub/reset` leaves it registered (naive-reader)

`test/integration/pipstub/main.go:122-124` · Confidence: high

- Problem: An author of a parity case who registers `*` cannot learn how to turn it off again. A case that relies on reset leaves the default route in place, and later cases get its answer where they expect 404.
- Evidence:
  - fact: main.go:122-123 gives only the condition "whose path has no route of its own", as does the package comment.
  - fact: main.go:236 also takes the default route when `len(route.Responses) == 0`.
  - fact: `handleReset` (main.go:375-380) clears `calls`, `counters`, and `ruleCounter`, not `routes`. An empty `responses` list for `*` restores 404, as the test case "an unrouted path with an empty default route is 404" pins.
- Suggestion:

  ```go
  // defaultRoute is the path under which /pip-stub/configure registers the
  // answer to every request whose path has no route of its own, or has a route
  // with no responses. /pip-stub/reset keeps it registered, as it keeps every
  // route; configuring it with no responses turns it off.
  const defaultRoute = "*"
  ```

- Retest: The comment lets a reader answer, without the body, what a path whose route has no responses gets, and what a request to an unrouted path gets after `/pip-stub/reset`.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F21 minor: The parity suite's notes on pip-stub still say path matching is literal with "No wildcards", but `*` is now a default route (change-reach)

`test/parity/suite/pip_control.go:29-32` (outside the diff) · Confidence: high

- Problem: The parity cases are what the default route was added for, and they configure the stub through this client. A test author who reads the notes would conclude that the stub cannot answer an unknown path.
- Evidence:
  - fact: test/parity/suite/pip_control.go:29-30: "Path matching is strictly literal against r.URL.Path (pipstub/main.go:110). No wildcards / regex / templates."
  - fact: test/integration/pipstub/main.go:122-124 adds the default route `*`.
- Proposed solution: Add the default route to the third caveat: `*` answers every path with no route of its own, and any other path still matches literally.
- Retest: The notes in pip_control.go describe the `*` route and no longer rule out an answer to an unknown path.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F22 minor: The `run-suite` comment says `helm test` prints the log at the end, but it never prints the log of a suite that is a Job (comments)

`Makefile:100` · Confidence: high

- Problem: A maintainer who believes the comment could drop the kubectl streaming and lose the suite log altogether.
- Evidence:
  - fact: helm-templates/authz-test-stand/README.md:61-62, in the same change: "`helm test --logs` prints the logs of test Pods only, and the suite is a Job: Helm 4 prints nothing for it, and Helm 3 fails with `unable to get pod logs`." The recipe does not pass `--logs` either.
- Suggestion:

  ```text
  # It prints no log of a Job, so kubectl streams the log while the suite runs.
  ```

- Retest: The Makefile comment and the chart README agree on what `helm test` prints for the suite Job.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F24 minor: The fix for the `invalid ownership metadata` error tells a `make parity-harness` user to run `make e2e`, which does not install the parity stand (change-reach)

`docs/local-integration-tests.md:190` · Confidence: high

- Evidence:
  - fact: The symptom names `make e2e-harness` and `make parity-harness`; the fix is "Run `make e2e-down` once, then `make e2e`."
  - fact: Makefile:61: `e2e: e2e-cluster e2e-images e2e-harness e2e-install e2e-suite`; the parity stand comes from `parity` (Makefile:146).
  - fact: test/k8s/README.md:47 words the same case for "an older `make e2e` or `make parity`".
- Suggestion:

  ```markdown
  | `make e2e-harness` or `make parity-harness` fails with `exists and cannot be imported into the current release: invalid ownership metadata` | The cluster still holds the harness objects an older `make e2e` or `make parity` created with `kubectl apply`. Run `make e2e-down` once, then `make e2e` or `make parity`. |
  ```

- Retest: The row gives a next command for each target its symptom names.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

### F25 minor: The README says a changed realm file takes effect with the next harness run, but the agent keeps the old realm keys until it is restarted (change-reach)

`test/k8s/README.md:20-22` · Confidence: high

- Problem: On a stand with the agent installed, the new Keycloak Pod signs tokens with new keys, and the agent refuses them. No page mentions the restart for the parity stand.
- Evidence:
  - fact: docs/local-integration-tests.md:127-133: "a dev-mode Keycloak mints new realm keys on every start. Restart the agent afterwards", with a command for namespace `authz-e2e` only.
  - fact: internal/token/keys/keys.go:44: `DefaultRefreshInterval = 24 * time.Hour`.
  - fact: test/k8s/authn/REALM-DESCRIPTION.md:75-77 says a change "takes effect after `make e2e-harness`", and test/parity/README.md does not cover a changed realm file.
  - inference: `make parity-harness` after a realm change, then `make parity-suite`, fails on token validation, since both stands run the same Keycloak chart and agent.
- Proposed solution: Add the agent restart after the sentence for both stands, such as `make e2e-restart` or `make parity-restart`, which restart `authz-agent` among the local Deployments.
- Retest: The text that says how a changed realm file reaches a running stand names the agent restart for the e2e stand and for the parity stand.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F26 minor: The README still says CI builds "both" images from `.github/docker-dev-config.json`, which now lists five (change-reach)

`README.md:59-60` (outside the diff) · Confidence: high

- Evidence:
  - fact: README.md:59: "CI builds both via `.github/docker-dev-config.json` and publishes them as" the agent and authz-policy-admin images. The config now also lists `qubership-authz-pip-stub`, `qubership-authz-parity-suite`, and `qubership-authz-agent-transfer`.
  - fact: README.md:66-69, which the change adds, names the three only for the release. README.md:51, "Each image has its own Dockerfile under `build/`", does not hold for pip-stub and the parity suite, which build from `test/`.
- Proposed solution: Say that CI builds every image the config lists, and introduce the three new ones there instead of only for the release.
- Retest: README.md's account of what CI builds, and from where, matches the entries of .github/docker-dev-config.json.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F27 minor: The chart README runs the suite without saying that `authz-policy-admin` and the agent have to be installed first (docs-pages)

`helm-templates/authz-test-stand/README.md:57-67` · Confidence: high

- Problem: A reader who follows the three steps outside kind installs only the stand, and the suite in step 3 finds no agent. The page does not say which values point the agent at the stand either, although the transfer image carries all three charts.
- Evidence:
  - fact: Step 2 installs `./charts/authz-test-stand`, and step 3 is `helm test authz-test-stand`; no step installs the other two charts.
  - fact: values.yaml:86-87 says `helm test` runs the suite "once the stand and the charts under test are up", and the Makefile installs both charts between the harness and the suite (`parity-install`).
- Proposed solution: Add a step between 2 and 3 that installs `authz-policy-admin` and then `authz-agent` from `./charts/`, starting from `test/k8s/parity/policy-admin-values.yaml` and `test/k8s/parity/values.yaml` without their kind-only `IMAGE_REPOSITORY` and `TAG`.
- Retest: The numbered steps name every chart that has to be installed before `helm test`, and the values that connect the agent to the stand.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F28 minor: The directory layout in the parity README lacks `testdata/realm/`, and the line below it still lists "the manifests" the change deleted (change-reach)

`test/parity/README.md:109-116` (outside the diff) · Confidence: high

- Evidence:
  - fact: test/parity/README.md:109-111 lists `golden/` and `fixtures/` under `testdata/`; the change adds `testdata/realm/`.
  - fact: test/parity/README.md:115: "The harness lives under [`test/k8s/parity/`]: the manifests, the chart values, and the realm imports". The change deletes keycloak.yaml, pip-mock.yaml, entitlements-mock.yaml, and parity-suite-job.yaml there.
- Proposed solution: Add `realm/` to the tree, and say that the harness is the chart `helm-templates/authz-test-stand` with the values and realm files of `test/k8s/parity/`.
- Retest: The tree names every directory under `suite/testdata/`, and the text below it names no manifest under test/k8s/parity/.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F29 minor: `make e2e-suite` and `make parity-suite` now need kubectl 1.31 or later, and no prerequisites list says so (change-reach)

`docs/local-integration-tests.md:37` · Confidence: medium

- Problem: An older kubectl rejects `--for=create`. The `&&` then skips the loop that waits for the log, so `kubectl logs -f` runs before the container exists, and the run shows no suite log.
- Evidence:
  - fact: Makefile:108-109: `$(1) wait --for=create job/$(3) --timeout=2m && for i in …`. The base used only `wait --for=condition=…`.
  - fact: `k8s.io/kubectl` v0.29.0 has no `create` case in pkg/cmd/wait, and v0.34.2 has one. https://github.com/kubernetes/kubectl/blob/v0.34.2/pkg/cmd/wait/wait.go
  - inference: The keyword arrived in Kubernetes 1.31; the changelog was not opened.
  - fact: docs/local-integration-tests.md:37, test/parity/README.md:24, and the prerequisites in README.md name kubectl with no version.
- Proposed solution: State the minimum version in the three lists. Or drop the requirement: the polling loop on `kubectl logs` waits for the Job by itself, so the `wait --for=create` line can go.
- Retest: Either no Makefile target uses `kubectl wait --for=create`, or every prerequisites list names the first kubectl version that has it.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F31 nit: A misspelled key in the test-stand values is accepted silently, because the chart has no `values.schema.json` (formats)

`helm-templates/authz-test-stand/README.md:5-6` · Confidence: high

- Problem: Every part is off by default, so a misspelled key leaves the part off, or starts a stub without its rules, and the reader learns of it only from a failing suite. The README asks readers to write such a values file by hand.
- Evidence:
  - fact: `helm template` with `tenantmanager.enabled=true` and `suite.enable=true` renders nothing and exits 0. `pipStub.instances.pip-mock: {port: 8090, confg: …}` renders the Deployment without `PIP_STUB_CONFIG` and exits 0.
  - fact: The two sibling charts ship a `values.schema.json`, though both allow unknown keys at the top level.
- Reproducer:

  ```bash
  helm template ts helm-templates/authz-test-stand --set TAG=v1 --set suite.enable=true; echo $?
  # current:  no objects, 0
  # expected: an error that names suite.enable
  ```

- Proposed solution: Add a `values.schema.json` that refuses unknown keys under `idp`, `pipStub` and its instances, `tenantManager`, `clientCredentials`, and `suite`. Leave the top level open as the sibling charts do while `E2E_HELM_ARGS` also reaches this chart, since a product-only key passed there would otherwise fail the stand.
- Retest: `helm template` with `pipStub.instances.x.confg` and with `suite.enable=true` fails and names the unknown key.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F32 nit: A stub that cannot start now fails `e2e-harness` and `parity-harness` after 10 minutes instead of 2 (reliability)

`Makefile:90` · Confidence: medium

- Problem: One 10-minute helm wait replaces a 2-minute limit per stub and a 10-minute limit for Keycloak. A missing local image, such as after a new cluster without `make e2e-images`, takes five times as long to show.
- Evidence:
  - fact: Base Makefile:79-81 and 140-141: `rollout status deploy/… --timeout=2m` for each stub.
  - fact: Head Makefile:90 and 155: `--wait --timeout 10m` for the whole release, with `IMAGE_PULL_POLICY: Never` in both values files.
  - inference: helm keeps waiting for a Deployment whose Pod reports `ErrImageNeverPull`. There was no cluster to time it on.
- Proposed solution: Keep the 2-minute limit for the stubs, for example by installing without `--wait` and running the former `rollout status` checks, or state in the Makefile comment that the slower failure is accepted.
- Retest: With the pip-stub image missing from the node, `make e2e-harness` and `make parity-harness` fail in about 2 minutes and name the Deployment, or the change states that 10 minutes is accepted.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F33 nit: `suite.serviceAccount` creates a ServiceAccount that has no effect and can be removed (simplicity)

`helm-templates/authz-test-stand/templates/suite.yaml:2-11` · Confidence: high

- Problem: The account has no rules and its token is not mounted, which is also what the Job gets without it. The name misleads too: `suite.serviceAccount: my-sa` creates an account named after the Job.
- Evidence:
  - fact: values.yaml:104-105: `A ServiceAccount of the Job's name, granted no rules. The Job does not mount its token either way.`
  - fact: The deleted test/k8s/runtime-suite-rbac.yaml said "It exists because the Job names it." Only test/k8s/test-stand-values.yaml turns the value on.
  - fact: `helm template` with `suite.serviceAccount=my-sa` renders `serviceAccountName: runtime-suite` for the runtime stand.
- Proposed solution: Remove the value, the ServiceAccount, the two `if` blocks, and the sentence in test/k8s/README.md:82-84. The Job then runs under the `default` account with `automountServiceAccountToken: false`, as the parity suite does.
- Retest: The runtime suite Job renders with no ServiceAccount object and with `automountServiceAccountToken: false`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F34 nit: `run-suite` deletes the Job that `helm test` would delete itself, and no comment says why (comments)

`Makefile:105-108` · Confidence: high

- Problem: The line looks redundant. Without it, `wait --for=create` succeeds at once on the previous run's Job, and `logs -f` can stream the old log as if it were this run's.
- Evidence:
  - fact: templates/suite.yaml:12: "`helm test` deletes the Job of the previous run before it creates this one".
  - inference: `helm test` runs in the background, so nothing orders its deletion before the `wait --for=create` that follows.
- Proposed solution: Add a sentence to the `run-suite` comment: the old Job is deleted first, so that the wait and the log commands cannot pick up the previous run's Job.
- Retest: The comment on `run-suite` states what goes wrong when the delete line is removed, or the recipe no longer has that line.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F35 nit: `clientCredentials.name` has no description, and a reader cannot tell it from `username` (formats)

`helm-templates/authz-test-stand/values.yaml:77-84` · Confidence: high

- Evidence:
  - fact: The comment describes only the Secret; `name` defaults to `authz-agent`, and `username` is the client id.
  - fact: helm-templates/authz-agent/values.yaml:233-234 explains the same Secret: "clientId from `username`, realm role ROLE_<name> from `name`, clientSecret from `password`".
- Proposed solution: State what each of the three keys holds, as the agent chart does.
- Retest: The comment above `clientCredentials` says what `name`, `username`, and `password` each hold.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F36 nit: docs/local-integration-tests.md says `e2e-harness` installs the suite Job and waits until it is Ready, while the Job is not created until `helm test` (comments)

`docs/local-integration-tests.md:104` · Confidence: high

- Evidence:
  - fact: test/k8s/README.md:25-26: "The suite Job is a `helm test` hook of the test-stand release, so installing the stand does not start it."
- Suggestion:

  ```markdown
  | `e2e-harness` | Generates the realm files (`make test-stand-files`), then installs the test-stand chart: Keycloak, the stubs, the tenant-manager emulator, and the client-credentials Secret; waits until they are Ready |
  ```

- Retest: The two pages agree that `e2e-harness` creates no suite Job.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F37 nit: The `RequestURI` comment explains the field by "a caller that encodes a value in the path differently from one that does not", which can be read two ways (naive-reader)

`test/integration/pipstub/main.go:74-77` · Confidence: high

- Problem: The reader cannot tell whether two encodings are compared, or an encoding caller with one that does not encode.
- Evidence:
  - fact: TestHandlePIP_RecordsTheRequestTargetAsSent shows the difference: requestUri `/users/a%2Fb%20c%3F?x=1`, path `/users/a/b c?`.
- Suggestion:

  ```go
  	// RequestURI is the request target as it arrived, before the path is
  	// decoded and the query is split off. It shows how the caller encoded a
  	// value in the path: a%2Fb and a/b differ here and are equal in Path.
  	RequestURI string              `json:"requestUri"`
  ```

- Retest: The sentence says what `requestUri` shows that `path` does not, with one possible reading.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F38 nit: The package comment ends the default-route paragraph with history: "as it did before the default route existed" (comments)

`test/integration/pipstub/main.go:37-38` · Confidence: high

- Evidence:
  - fact: The commit message of 9d25da7 already records that the behavior is unchanged; the comment needs only what holds now.
- Suggestion:

  ```go
  // A stub nobody configures with it answers an unrouted request 404.
  ```

- Retest: The package comment describes the 404 without referring to an earlier version.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

## Class C2: Realm content and tooling arrive before the cases that use them

Root cause: 8b85515 carries the clients, users, user merge, and descriptions of parity cases that are not in the repository yet, so nothing uses, checks, or explains them.

### F13 minor: The realm merge and `profile.jq` run on no input, so nothing checks them until the first user file arrives (simplicity, tests)

`build/authz-agent-transfer/Dockerfile:32-47` · Confidence: high

- Problem: A mistake in the name rules or in the duplicate check would surface only then, as a refused password grant or a missed duplicate. Until then the stage needs a `jq` image, an `alpine` image, and a `RUN` for what plain `COPY` lines would do.
- Evidence:
  - fact: `test/parity/suite/testdata/realm/` holds only `README.md`; the message of 8b85515 says "none so far" and gives no reason to add the merge now.
  - fact: On the current files the merge returns the same JSON as `parity-realm.json`.
  - fact: The filter itself works when run by hand: `parity-r29-level-m2m` gets `Parity`, `R29LevelM2M`, and `parity-r29-level-m2m@example.test`.
- Reproducer:

  ```bash
  jq -nc "$(cat build/authz-agent-transfer/profile.jq)"' {username:"parity-r29-level-m2m"} | profile'
  # a check would expect:
  # {"username":"parity-r29-level-m2m","firstName":"Parity","lastName":"R29LevelM2M","email":"parity-r29-level-m2m@example.test"}
  ```

- Proposed solution: Copy the realm and rule files into `chart-files` directly, and add the merge, `profile.jq`, and `testdata/realm/README.md` with the first user file. To keep the step here, add a CI check that runs the filter and the duplicate check on literal users.
- Retest: Either the change no longer carries the merge step, or a CI check fails when `ascii_upcase` is removed from `profile.jq` and when the duplicate-username check is removed.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F14 minor: The `parity` realm gains five clients, four users, two roles, and a `level` mapper that no commit message names and no test uses (intent-scope, change-description)

`test/k8s/parity/idp-seed/parity-realm.json:28-35` · Confidence: high

- Problem: The message of 8b85515 says only that "The parity realm gains a second tenant realm, parity-mt-b", which is a realm of its own beside `parity`. Nobody can tell from the history which of the other entries are needed, or whether they are right.
- Evidence:
  - fact: `git diff --stat 58316ca 8b85515 -- test/k8s/parity/idp-seed` shows 318 added lines in parity-realm.json. They hold the clients `parity-m2m-tenant-a`, `-b`, `-unknown`, `-empty`, and `parity-end-user-tenant-a`, the users `parity-r29-scope`, `parity-r30-scope`, `mt-a`, and `mt-a-admin`, four service accounts, and the mapper `parity-level-claim`.
  - fact: `git grep` finds these clients and users outside the realm files only in test/k8s/parity/idp-seed/README.md, which mentions `mt-a`, `mt-a-admin`, and `parity-m2m-tenant-b`.
- Proposed solution: Move the entries to the change that adds the cases using them, or say in the commit message and in idp-seed/README.md what they are for and that the cases follow.
- Retest: Each client, user, role, and mapper added to the realm is used by a test in the repository, or a commit message says what it is for and that its cases come later.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F15 minor: The realm descriptions cite `TestTenantScopedDecisions` and `t9a`, which do not exist in the repository (comments)

`test/k8s/parity/idp-seed/parity-mt-b-realm.json:12-15` · Confidence: high

- Problem: A reader who wants to know whether a role may change searches for the case that asserts it and finds nothing.
- Evidence:
  - fact: parity-mt-b-realm.json:14: "tenant B grants it no wildcard policy, which is what t9a asserts"; parity-realm.json:30: "Reader role of the two-tenant cases (TestTenantScopedDecisions and others)".
  - fact: `git grep -nE 'TestTenantScopedDecisions|t9a'` finds only these two lines.
- Proposed solution: Describe the roles by the property they keep, the same name in both realms and no wildcard grant in tenant B, and drop the names of the cases until they are in the repository.
- Retest: Every test or case name cited in the two realm files is also found by `git grep` in some other file, or no such name is left in them.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F16 minor: `test/parity/README.md` says the `parity` realm holds the users of `suite/testdata/realm/`, but that directory has no user file (docs-pages)

`test/parity/README.md:69-73` · Confidence: high

- Problem: The page describes cases that run because of these users. A reader looking for the users or the cases finds neither.
- Evidence:
  - fact: test/parity/README.md:69-71: "also holds the users of [`suite/testdata/realm/`] …, so the cases that need those users run on the kind harness with no partial import".
  - fact: At the head the directory holds only `README.md`, and the message of 8b85515 says "none so far".
- Proposed solution: Say that a `*.json` file added there is merged into the realm, and drop the sentence about the cases until they exist.
- Retest: Every user, file, and case the paragraph states as present exists in the repository.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Held until the code is settled

### F30 minor: 5dcb6be repairs defects that 8b85515 introduces in the same branch; squash it into 8b85515 (change-description)

no line · Confidence: high

- Problem: Where the request is merged with a merge commit, both commits stay in `git log`, and a reader or a bisect that lands on 8b85515 gets a README command that prints no suite log and a hard-coded 15-minute wait.
- Evidence:
  - fact: 8b85515 adds `test authz-test-stand --timeout 15m` to the Makefile and `helm test authz-test-stand --timeout 15m --logs` to the chart README; 5dcb6be changes both.
  - fact: 58316ca, 940a1a3, and f01107c on the base branch are merge commits.
- Proposed solution: Move the timeout variables, the README log step, and the upgrade note into 8b85515, and the reasoning on Helm's `--logs` into that commit's body.
- Retest: No commit in the branch fixes a line that an earlier commit of the branch added.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

## Needed to complete the review

- Do Keycloak, the stubs, and the suite Pods start as non-root, with the read-only root filesystem where the chart sets it, in a namespace that enforces the restricted Pod Security Standard, and under a uid OpenShift assigns? No cluster or Docker was available. A Pod that fails to start there would be a further major finding against 17b17fc.
- Does `make test-stand-files` build? The chart-files stage of build/authz-agent-transfer/Dockerfile was read but not built, and the chart was rendered from copied source files. A failure there would break both harnesses.
