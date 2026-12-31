# Review ledger: https://github.com/Netcracker/qubership-authz-agent/pull/122

https://github.com/Netcracker/qubership-authz-agent/pull/122 · revision 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

Result: APPROVE (0 major, 26 minor, 10 nit)
Axes run: correctness (single, profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 511 of 851 lines (60%), scanned only: 0, shards/unread.md; not in the read-gap pass), change-description (group-1, profile medium), comments (group-1, profile medium), naive-reader (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 14 of 78 lines (18%), scanned only: 0, shards/unread.md; under the 200-line minimum of profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (single (rerun: the group run lacked the checklist record), profile medium; not read: 0 of 78 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), security (group-2, profile medium; not read: 71 of 78 lines (91%), scanned only: 0, shards/unread.md; under the 200-line minimum of profile medium), least-surprise (group-2, profile medium), formats (group-2, profile medium), performance (group-2, profile medium; not read: 11 of 78 lines (14%), scanned only: 0, shards/unread.md; under the 200-line minimum of profile medium), simplicity (group-2, profile medium; not read: 21 of 78 lines (27%), scanned only: 0, shards/unread.md; not in the read-gap pass), concurrency-lifecycle (group-2, profile medium; not read: 21 of 78 lines (27%), scanned only: 0, shards/unread.md; not in the read-gap pass), measurements (coverage and mutation on the changed Go modules), family-sweep (D1 (failure names the setting), root cause F36; D2 (start failure latency), root cause F37); skipped: problem-fit (the change claims no benefit to users and answers no feature request), result-fidelity (no code computes a value users read as a result; test harness only), agent-instructions (no instruction file or decision record changed), helm-charts (the helmchart-authoring skill is not installed); failed: none
Not checked: Nothing ran on a Kubernetes cluster, so the harness targets, `helm test`, Keycloak startup under the restricted Pod Security Standard, the runtime and parity suites, and the upgrade from the `kubectl apply` harness were not exercised; the failure timings come from the recipes and from stand-in `kubectl` and `helm` commands; Chart templates were rendered with Helm 3.22.1 only, not Helm 4.3.1; The new release publishing settings (`build_context` for the pip-stub and parity-suite images) were not checked against the actions that read them; Whether the added parity realm data changes the results of existing parity cases was not checked, and the SVT stack's realm was not imported into Keycloak 26.3.5; The security review did not read most of the changed `Makefile` targets, the release workflow change, or the step that fills in realm user profile fields; The test-stand chart was not checked against Helm chart authoring conventions, such as a values schema or upgrades with an operator's own values, because that rulebook was not available

## Class C1: The suite address is fixed when the harness is installed

Root cause: The change moved the suite's base address into the test-stand release values, so only the harness targets read it.

### F2 minor: `make e2e-suite E2E_BASE_URL=...` and `make parity-suite PARITY_AC_BASE_URL=...` now silently ignore the address and test the one set at harness install (compatibility, least-surprise)

`Makefile:114-115` · Confidence: high

- Problem: On a running stand, the invocation that used to redirect the suite now tests the earlier address and can pass without having exercised the target the caller named. `test/k8s/README.md` states when the variables take effect, but nothing tells a caller who passes them to a suite target.
- Evidence:
  - fact: At 58316ca6 both suite targets substituted the variable when they ran: `sed 's|value: http://authz-agent:8080$$|value: $(E2E_BASE_URL)|' test/k8s/runtime-suite-job.yaml`, and the same with `PARITY_AC_BASE_URL` in `parity-suite`.
  - fact: At the head `make -n e2e-suite E2E_BASE_URL=http://other:8080` prints a recipe without that address. The variables are read only at `Makefile:90` and `Makefile:155`, in `e2e-harness` and `parity-harness`.
- Reproducer:

  ```bash
  make -n e2e-suite E2E_BASE_URL=http://other:8080 | grep -c other:8080
  # current: 0 (the suite runs against the address e2e-harness stored)
  # expected: the suite targets http://other:8080, or the target fails
  ```

- Proposed solution: Either the suite targets keep honoring the variable given to them (for example by setting it on the test-stand release before `helm test`), or they fail when it differs from what the release holds.
- Retest: After `make e2e-harness` with the default address, `make e2e-suite E2E_BASE_URL=http://other:8080` either runs the Job with BASE_URL=http://other:8080 or exits non-zero; the same for `make parity-suite PARITY_AC_BASE_URL=...`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F3 minor: The message of 8b85515 does not say that `E2E_BASE_URL` and `PARITY_AC_BASE_URL` now take effect only at `*-harness`, no longer at `*-suite`. (change-description)

no line · Confidence: high

- Problem: `make e2e-suite E2E_BASE_URL=...` used to redirect the suite and is now accepted and ignored, so someone who scripts it tests the default address without noticing.
- Evidence:
  - fact: At 58316ca6, `e2e-suite` substituted `$(E2E_BASE_URL)` into the Job manifest with `sed`; at the head only `Makefile:90` and `Makefile:155` read the two variables.
  - fact: The body of 8b85515 does not mention either variable.
- Proposed solution: If F2 makes the suite targets honor the variables again, no message change is needed. If that fix is deferred, state the move in the body of 8b85515.
- Retest: The suite targets honor the two variables again, or a commit message or the description says that they now apply at `e2e-harness` and `parity-harness`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Class C3: Template failures assume the only cause is ungenerated files

Root cause: Each template writes its own `fail` text that assumes ungenerated files and leaves out the values key; one shared template would tell the causes apart (F36).

### F19 minor: A wrong or unset `idp.realms` value is reported as missing generated files, without naming the setting or its accepted values (naive-reader, telemetry)

`helm-templates/authz-test-stand/templates/idp.yaml:4` · Confidence: high

- Problem: With a misspelled value such as `partiy`, the only remedy printed is `make test-stand-files`, which creates `e2e/` and `parity/` only, so the next install fails the same way. An unset or empty value takes the same branch and renders as `%!s(<nil>)` or as an empty path segment. A stand that installs from the transfer image has no checkout to run the target in.
- Evidence:
  - fact: `helm template` (3.22.1) with the files generated and `--set idp.enabled=true --set idp.realms=partiy` prints: `no realm files under files/realms/partiy/: run `make test-stand-files` before installing the chart from a checkout`.
  - fact: With the files generated, `--set idp.realms=null` prints `no realm files under files/realms/%!s(<nil>)/: ...` and `--set idp.realms=` prints `no realm files under files/realms//: ...`.
- Reproducer:

  ```bash
  make test-stand-files
  helm template s helm-templates/authz-test-stand --set idp.enabled=true --set idp.realms=partiy
  # actual: execution error ...: no realm files under files/realms/partiy/: run `make test-stand-files` before installing the chart from a checkout
  helm template s helm-templates/authz-test-stand --set idp.enabled=true --set idp.realms=null
  # actual: no realm files under files/realms/%!s(<nil>)/: ...
  # expected: names idp.realms, with no %!s
  ```

- Proposed solution: F36 fixes this check together with the pip-stub one. If F36 is deferred, this finding is deferred with it.
- Retest: With the generated files present, render with idp.enabled=true and idp.realms=partiy, and again with idp.realms=null: each error names `idp.realms` and the values e2e and parity, with no `%!s`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F20 minor: A wrong pip-stub `config` name is reported as missing generated files, without naming the values key that holds it (naive-reader, telemetry)

`helm-templates/authz-test-stand/templates/pip-stub.yaml:6` · Confidence: high

- Problem: With a misspelled rule file name, the only remedy printed does not create the file, and the reader is not told which instance's `config` to correct. An existing but empty rule file is also reported as `no file`, because the check tests the content, and a non-string value renders as `%!s(bool=true)`.
- Evidence:
  - fact: `pip-stub.yaml:6` puts only `$instance.config` into the message, although `$name` is in scope.
  - fact: `helm template` (3.22.1) with `pipStub.instances.pip-mock.config=requestarg.responses.yaml` prints: `no file files/pip-stub/requestarg.responses.yaml: run `make test-stand-files` before installing the chart from a checkout`.
  - fact: `pip-stub.yaml:5` is `{{- if not $config }}` on the result of `.Files.Get`. With an empty `files/pip-stub/empty.yaml` added by hand, `config=empty.yaml` prints `no file files/pip-stub/empty.yaml: ...`; `config=true` prints `no file files/pip-stub/%!s(bool=true): ...`. The one generated rule file is not empty.
- Reproducer:

  ```bash
  make test-stand-files
  helm template s helm-templates/authz-test-stand --set TAG=1 --set pipStub.instances.pip-mock.port=8090 --set pipStub.instances.pip-mock.config=requestarg.responses.yaml
  # actual: execution error ...: no file files/pip-stub/requestarg.responses.yaml: run `make test-stand-files` before installing the chart from a checkout
  ```

- Proposed solution: F36 fixes this check together with the realm one. If F36 is deferred, this finding is deferred with it.
- Retest: With the generated files present, render with a config name that does not exist: the error names `pipStub.instances.<instance>.config` with the instance filled in, and the names that exist. An existing empty rule file is not reported as absent.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F36 minor: The render failure for a missing generated file is written separately in 2 places, and neither names the values key or picks the remedy that fits (naive-reader, telemetry)

`helm-templates/authz-test-stand/templates/idp.yaml:2-4` · Confidence: high

- Problem: Each check prints `make test-stand-files` for every cause. With the files generated and a wrong `idp.realms` or `config` value, running it changes nothing, and the message gives no other way out.
- Evidence:
  - fact: The two checks are `helm-templates/authz-test-stand/templates/idp.yaml:2-4` (`idp.realms`) and `helm-templates/authz-test-stand/templates/pip-stub.yaml:4-6` (`pipStub.instances.<name>.config`). Each has its own `fail` text, and neither names its key.
  - fact: `helm template` (alpine/helm:3.22.1) gives the same advice with the files generated and a misspelled value as with no `files/` directory and a correct value: `...: run `make test-stand-files` before installing the chart from a checkout`.
  - fact: With `--set idp.realms=null` the message reads `no realm files under files/realms/%!s(<nil>)/: ...`.
  - fact: A trial helper in `_helpers.tpl`, called from both templates with the names listed from `.Files.Glob`, rendered different messages for no generated files and for a wrong value under Helm 3.22.1, for `idp.realms` of `partiy` and null and for a misspelled pip-stub `config`; an existing empty rule file rendered without an error.
  - fact: `helm-templates/authz-test-stand/README.md:29-30` quotes the two current messages.
- Reproducer:

  ```bash
  make test-stand-files
  helm template s helm-templates/authz-test-stand --set TAG=1 --set idp.enabled=true --set idp.realms=partiy
  # actual:   no realm files under files/realms/partiy/: run `make test-stand-files` before ...
  # expected: names idp.realms and lists e2e, parity
  helm template s helm-templates/authz-test-stand --set TAG=1 --set pipStub.instances.pip-mock.port=8090 --set pipStub.instances.pip-mock.config=requestarg.responses.yaml
  # actual:   no file files/pip-stub/requestarg.responses.yaml: run `make test-stand-files` before ...
  # expected: names pipStub.instances.pip-mock.config and lists requestargs.responses.yaml
  ```

- Proposed solution: Add one named template to `_helpers.tpl` that builds this failure for both checks. It takes the full values key, its value (an unset one rendered as `""`), the directory, and the names present there, listed with `.Files.Glob`. An empty list means the files were not generated; otherwise the value is wrong or the files are stale. Decide presence by name, not by content. Update the messages that the chart README quotes. For the two inputs of the reproducer, the messages after `execution error at (...):` read:
  
  `idp.realms is "partiy", which names nothing under files/realms/: set it to one of these: e2e, parity. For a file added to the sources after the last `make test-stand-files`, run that target again`
  
  `pipStub.instances.pip-mock.config is "requestarg.responses.yaml", which names nothing under files/pip-stub/: set it to one of these: requestargs.responses.yaml. For a file added to the sources after the last `make test-stand-files`, run that target again`
  
  Without generated files, the second reads:
  
  `pipStub.instances.pip-mock.config is "requestarg.responses.yaml", but the chart holds no generated files under files/pip-stub/: run `make test-stand-files` before installing the chart from a checkout`
- Retest: With the files generated, render with idp.enabled=true and idp.realms=partiy, then with idp.realms=null, then with a misspelled pip-mock config: each error names its values key and the names that exist, with no `%!s`. Without files/, the same renders name the key and say to run `make test-stand-files`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Class C4: Nothing asserts what the test-stand chart renders

Root cause: CI only lints the new chart, so no check fails when a rendered property changes.

### F25 minor: No check fails when the test-stand chart loses its security contexts, the property that lets it start under the restricted Pod Security Standard (tests)

`helm-templates/authz-test-stand/templates/_helpers.tpl:23-27` · Confidence: high

- Problem: CI runs only `helm lint` and installs into namespaces that do not enforce the standard, so a later edit can drop the hardening unnoticed.
- Evidence:
  - fact: The message of 17b17fc says the stand "could not start in a namespace that enforces the restricted Pod Security Standard" and that every Pod and container now sets the context.
  - fact: With every `podSecurityContext` and `containerSecurityContext` include removed, `helm lint` passes with both `test/k8s` values files.
  - fact: CI only lints the new chart (`.github/workflows/integration-tests.yaml`), `test/scripts/test-chart-render.sh` does not render it, and the Makefile creates namespaces with no pod-security label.
- Proposed solution: Render assertions on the chart with both values files, run by CI: every Pod has `runAsNonRoot` and the RuntimeDefault seccomp profile; every container drops ALL, forbids escalation, and has a read-only root filesystem except Keycloak. A kind install into a namespace that enforces `restricted` also serves.
- Retest: A CI check fails when the security context of any one part of the chart is removed.
- Introduced by: 17b17fcf373d8d3716aa45bd7a66b5fa2d4aba9c

### F26 minor: The new chart's other promises, every part off by default and Keycloak restarting when a realm file changes, have no assertion (tests)

`helm-templates/authz-test-stand/templates/idp.yaml:33-35` · Confidence: high

- Problem: A part switched on by default, or a checksum that stops following the realm content, passes CI: every CI install is a fresh one with explicit values.
- Evidence:
  - fact: The commit message of 8b85515c says the parts are "each off by default" and that Keycloak restarts when a realm file changes.
  - fact: The only CI checks of the chart are two `helm lint` runs with values that enable parts (.github/workflows/integration-tests.yaml:83-84) and the kind installs into a new cluster.
  - fact: `helm template` with default values renders no object at the head; nothing asserts it.
- Proposed solution: Add to the chart render check that F25 asks for: default values render no object, and two renders that differ in one realm file give different `checksum/realms` annotations. Without that check, these two assertions need a CI step of their own.
- Retest: A CI check fails when `idp.enabled` defaults to true, and when the `checksum/realms` annotation is constant.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Class C5: Start waits have no shared owner

Root cause: `run-suite` and the harness targets each bound the wait for a Pod to start in their own way, by attempts or by another component's budget (F37).

### F4 minor: A suite Pod that never starts fails `make e2e-suite` and `make parity-suite` after about 15 minutes instead of 3, and after about 33 where the Job has no Pod. (reliability, tests)

`Makefile:105-111` · Confidence: high

- Problem: With a Pod that exists and cannot start, the log loop gives up after about 3 minutes and `wait $helm_pid` blocks until the Job deadline or the Helm timeout. With a Job and no Pod (the Pod refused at admission, for example by a quota), each `kubectl logs` waits 20 s and the loop counts 90 attempts, so it runs past both `helm test` and the 30-minute CI job, which is then cancelled. The repository's own kind setup has no such quota or policy, so the second case needs a changed cluster or chart; the run still fails, only later.
- Evidence:
  - fact: At 58316ca6, `e2e-suite` and `parity-suite` ran `kubectl wait --for=condition=Ready pod -l job-name=... --timeout=3m` before `logs -f`.
  - fact: `Makefile:109`: `for i in $$(seq 90); do $(1) logs job/$(3) >/dev/null 2>&1 && break; sleep 2; done` checks neither the clock nor `$$helm_pid`, while the comment at `Makefile:101-102` says it polls for up to three minutes.
  - fact: kubectl v0.34.1 gives `logs` a default `--pod-running-timeout` of 20 s (`defaultPodLogsTimeout`), and for a Job it waits that long for a first Pod. https://github.com/kubernetes/kubectl/blob/v0.34.1/pkg/cmd/logs/logs.go#L117
  - fact: Run against a stub API server and a `helm` stub that fails after 900 s, without a cluster: `make e2e-suite` exited after 900 s with a Pod in ImagePullBackOff and after 2012 s with a Job and no Pod. One `kubectl logs job/runtime-suite` took 20.1 s with no Pod and 0.2 s with the ImagePullBackOff Pod.
  - fact: `.github/workflows/integration-tests.yaml:120` and `:168` give each kind job `timeout-minutes: 30`.
  - inference: On a real cluster, the Job deadline (900 s) or the Helm timeout (15m) would end `helm test`, but the recipe reads its status only after the loop.
- Reproducer:

  ```bash
  # suite Job present, Pod refused at admission
  kubectl logs job/runtime-suite   # takes 20 s, then fails; Makefile:109 runs it up to 90 times
  # current: make e2e-suite returns after about 33 minutes
  # expected: about 3 minutes
  ```

- Proposed solution: F37 fixes this wait together with the harness waits. If F37 is deferred, this finding is deferred with it.
- Retest: With a suite image that cannot be pulled, and separately with the suite Pod refused at admission (for example a ResourceQuota of `pods: 0` in the namespace once the stand is up), `make e2e-suite` and `make parity-suite` exit non-zero within about 4 minutes and print the Pod's or the Job's state or the reason, or the change states which longer wait it accepts and why.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F37 minor: The suite and harness targets each bound their start waits separately, so a Pod that cannot start is reported later than by the recipes they replace (reliability)

`Makefile:105-112` · Confidence: high

- Problem: The suite targets chain a 2-minute create wait, a loop counted in attempts, and a `helm test` of 15 minutes that nothing stops. The harness targets give every Deployment the 10 minutes that Keycloak needs. A fix to one wait leaves the others. Each run still ends in a failure.
- Evidence:
  - fact: The waits that report late are `Makefile:108`, `:109`, and `:111` for the suites, and `Makefile:90` and `:155` for the harnesses.
  - fact: At 58316ca6 the suite targets waited for the Pod with one `kubectl wait --timeout=3m`, and the harness targets waited 2 minutes for each stub and, in `e2e-harness`, the emulator, and 10 minutes for Keycloak.
  - inference: The suite timings come from runs against a stub API server and a `helm` stub, and the harness timing from reading the recipes; no cluster was available.
- Proposed solution: Give the start wait one owner in the Makefile, next to `run-suite`: a definition that takes a workload and a time budget measured by the clock, fails when the workload's Pod has not started (a suite Pod that already finished counts as started) or a Deployment is not ready by then, and prints the Pod's state and events. `run-suite` uses it for the suite Job, gives up early when `helm test` has already failed, and stops `helm test` when the budget runs out. `e2e-harness` and `parity-harness` install the stand without `--wait`, which would otherwise hold all Deployments to one budget, and then use it per Deployment: short for the stubs and the emulator, long for Keycloak. `suite.activeDeadlineSeconds` and `helm test --timeout` still bound a suite that started and does not finish.
- Retest: With an image that cannot be pulled, and separately with a Pod refused at admission, `make e2e-suite` and `make parity-suite` exit non-zero within about 4 minutes, and `make e2e-harness` and `make parity-harness` fail on a stub in about 2 minutes, or the change states which slower failures it accepts.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F29 nit: A stub or tenant-manager Pod that never becomes Ready now fails `make e2e-harness` after 10 minutes instead of 2. (reliability)

`Makefile:89-90` · Confidence: medium

- Problem: One `helm --wait` gives every Deployment Keycloak's budget, in `parity-harness` too. The change does not say it accepts this.
- Evidence:
  - fact: At 58316ca6, `rollout status` waited 2 minutes for each stub and the emulator (parity: each stub) and 10 minutes for Keycloak only.
  - fact: `Makefile:90` and `:155` install the whole stand with one `--wait --timeout 10m`.
- Proposed solution: F37 gives each Deployment its own start budget. If F37 is deferred, this finding is deferred with it.
- Retest: With a stub image that cannot be pulled, `e2e-harness` and `parity-harness` fail in about 2 minutes, or the change states that 10 minutes is accepted.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F38 nit: When `helm test` fails before it creates the Job, the suite targets still wait two minutes for that Job before they exit. (reliability)

`Makefile:107-108` · Confidence: high

- Problem: For example, with `make e2e-suite` before `make e2e-harness`, Helm fails at once on the missing release, and the target then sits for two minutes and prints an unrelated timeout message.
- Evidence:
  - fact: `Makefile:107-108` starts `helm test` in the background and runs `$(1) wait --for=create job/$(3) --timeout=2m` without checking whether that process has exited.
  - fact: `make e2e-suite` with a `helm` stub that prints `Error: release: not found` and exits 1, kubectl v0.34.1, and a stub API server with no Job: the target exited after 120 s.
- Proposed solution: F37 stops the start wait once `helm test` has failed. If F37 is deferred, this finding is deferred with it.
- Retest: With no `authz-test-stand` release, `make e2e-suite` and `make parity-suite` exit non-zero within a few seconds of Helm's error.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Findings without a class

### F1 minor: `make e2e-suite` and `make parity-suite` exit 0 without running any test when the installed test-stand release has no suite Job (least-surprise)

`Makefile:106-111` · Confidence: high

- Problem: This needs installed values that render no suite Job, such as `suite.enabled` false or misspelled (the chart accepts unknown keys); the checked-in values turn the suite on. The CI step then passes although no test ran, while `test/k8s/README.md` promises that the target fails if the Job did not complete.
- Evidence:
  - fact: `Makefile:108-111`: the recipe's status is that of `wait $$helm_pid` alone; the failures of `kubectl wait` and `logs` before it are discarded.
  - fact: `make e2e-suite E2E_HELM=true E2E_KUBECTL=<script that succeeds on delete and reports NotFound otherwise>` prints two NotFound errors and exits 0.
  - inference: `helm test` on a release with no test hook runs nothing and succeeds.
  - fact: `test/k8s/README.md`: "Runs the suite Job with `helm test`, streams its log, and fails if the Job did not complete". The recipe at 58316ca6 ended with `wait --for=condition=Complete job/runtime-suite`.
- Reproducer:

  ```bash
  make e2e-harness E2E_HELM_ARGS='--set suite.enabled=false'
  make e2e-suite; echo $?
  # current: NotFound errors, then 0
  # expected: non-zero
  ```

- Proposed solution: The target must fail when the Job it names was not created and completed by this run, for example by checking `kubectl wait --for=condition=Complete job/<name>` after `helm test` and combining that status with Helm's.
- Retest: `make e2e-suite` and `make parity-suite` against a release that renders no suite Job exit non-zero.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F5 minor: The suite targets now need kubectl 1.31 or later for `wait --for=create`, and no prerequisite says so (compatibility, change-reach, docs-pages)

`Makefile:108` · Confidence: medium

- Problem: An older kubectl rejects the wait, `&&` skips the polling loop, and `logs -f` runs before the Pod can be read, so the run shows no suite log; `helm test` prints none either. The exit status still follows `helm test`.
- Evidence:
  - fact: `Makefile:108`: `$(1) wait --for=create job/$(3) --timeout=2m`.
  - inference: `--for=create` was added to `kubectl wait` in 1.31; not run against an older client.
  - fact: `docs/local-integration-tests.md:37` lists kubectl with no minimum version, and the targets at 58316ca6 used only `wait --for=condition=...`.
- Proposed solution: State the minimum kubectl version in the prerequisites, or wait in a way older clients support.
- Retest: Either the prerequisites name kubectl 1.31 or later, or `make e2e-suite` streams the suite log with kubectl 1.30.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F6 minor: Following the suite timeout comment still kills a suite at 10 minutes, because `suite.args` passes `-test.timeout 600s` (reliability, intent-scope)

`Makefile:49-50` · Confidence: high

- Problem: A suite that needs more than 10 minutes gets a Go test timeout panic, also where it stays within the 15-minute defaults that the comment describes.
- Evidence:
  - fact: `helm-templates/authz-test-stand/values.yaml` and `test/k8s/test-stand-values.yaml` pass `-test.timeout` `600s` in `suite.args`; the parity values inherit the chart's.
  - fact: `Makefile:49-50` names only the `helm test` wait and `suite.activeDeadlineSeconds`.
  - fact: Commit 5dcb6be is titled "let a suite outlast 15 minutes".
- Suggestion:

  ```text
  # How long `helm test` waits for each suite Job. A suite that runs longer than 10
  # minutes raises -test.timeout in suite.args; longer than 15, also this and
  # suite.activeDeadlineSeconds in its values.
  ```

- Retest: The documented way to run a longer suite names every limit that stops it, for a suite of 11 minutes and for one of 16.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

### F7 minor, pre-existing: A changed pip-stub rule file updates the ConfigMap but does not restart the stub Pod, so the stub keeps answering with the old rules (correctness, least-surprise)

`helm-templates/authz-test-stand/templates/pip-stub.yaml:30-33` · Confidence: high

- Problem: After a rule file is edited, `make parity-harness` updates the ConfigMap and reports success while `pip-mock` keeps answering with the old rules, although the same target restarts Keycloak for a changed realm file.
- Evidence:
  - fact: Rendering the chart with the parity values before and after adding one line to `files/pip-stub/requestargs.responses.yaml` changes only that line of the ConfigMap.
  - fact: `test/integration/pipstub/main.go` calls `loadRuleConfig` only from `main`.
  - fact: At 58316ca6, `parity-harness` applied the `pip-mock-config` ConfigMap and an unchanged `test/k8s/parity/pip-mock.yaml`, so the stub did not restart there either.
- Proposed solution: Annotate the Pod template of an instance that sets `config` with a checksum of that rule file, as `idp.yaml` does for the realms.
- Retest: Two renders with different contents of `files/pip-stub/requestargs.responses.yaml` give different `pip-mock` Pod templates.
- Disposition: extend_scope
- Follow-up: not filed

### F8 minor: The transfer-image instructions run `helm test` without installing the charts under test or waiting for the stand (correctness, docs-pages)

`helm-templates/authz-test-stand/README.md:57-67` · Confidence: high

- Problem: A reader who follows the steps starts the suite with no `authz-agent` or `authz-policy-admin` installed and possibly before Keycloak and the stubs are Ready; the Job has `backoffLimit: 0`, so it is not retried. The agent also needs the parity realm as a trusted provider, which `test/k8s/parity/values.yaml` sets and the image does not carry.
- Evidence:
  - fact: Step 2 is `helm upgrade --install authz-test-stand ...` with no `--wait`, and step 3 is `helm test authz-test-stand --timeout 15m`. The Makefile installs with `--wait --timeout 10m`, then runs `parity-install`, then the suite.
  - fact: `values.yaml`: "`helm test <release>` runs it once the stand and the charts under test are up."
  - inference: A suite started against a Keycloak that is not ready cannot get tokens and fails.
- Proposed solution: Add `--wait --timeout 10m` to the stand install, and a step before `helm test` that installs `/charts/authz-policy-admin` and `/charts/authz-agent` with the values the parity suite needs.
- Retest: Following the section from an empty namespace names every chart, value, and wait needed before `helm test`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F9 minor: The e2e guide says `e2e-harness` installs the suite Job and waits for it, but the Job is a test hook that only `helm test` creates (docs-pages)

`docs/local-integration-tests.md:104` · Confidence: high

- Evidence:
  - fact: `templates/suite.yaml` annotates the Job `helm.sh/hook: test`.
  - fact: `test/k8s/README.md:25-26`: "The suite Job is a `helm test` hook of the test-stand release, so installing the stand does not start it."
- Suggestion:

  ```markdown
  | `e2e-harness` | Generates the realm files (`make test-stand-files`), then installs the test-stand chart: Keycloak, the stubs, the tenant-manager emulator, and the client-credentials Secret; waits until they are Ready |
  ```

- Retest: The row no longer lists the suite Job among what the target installs and waits for.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F10 minor: The realm description says Keycloak runs with two realm files, but the chart imports all four, the two tenant realms included (docs-pages)

`test/k8s/authn/REALM-DESCRIPTION.md:82` · Confidence: high

- Evidence:
  - fact: `build/authz-agent-transfer/Dockerfile:27` copies `test/k8s/authn/*-realm.json`, and `files/realms/e2e/` holds four files after `make test-stand-files`.
- Suggestion:

  ```markdown
     which runs Keycloak with every `*-realm.json` file of `test/k8s/authn/`.
  ```

- Retest: The sentence names all the imported realm files or the pattern that selects them.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F11 minor: The new `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` variables are not in the harness README's list of overrides (docs-pages)

`test/k8s/README.md:65-71` · Confidence: high

- Evidence:
  - fact: `Makefile:51-52` defines both with `?=`; `git grep E2E_SUITE_TIMEOUT` finds only the Makefile.
  - fact: The paragraph lists `KIND_CLUSTER`, `E2E_NAMESPACE`, `E2E_HELM_ARGS`, `E2E_BASE_URL`, and the other overrides.
- Retest: The page names both variables, their default of 15m, and their relation to `suite.activeDeadlineSeconds`.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

### F12 minor: `README.md` still says CI builds "both" images, each from a Dockerfile under `build/`, but `docker-dev-config.json` now lists five. (change-reach, docs-pages)

`README.md:59` (outside the diff) · Confidence: high

- Problem: A reader does not learn that dev builds also publish pip-stub, the parity suite, and the transfer image.
- Evidence:
  - fact: `README.md:51`: "Each image has its own Dockerfile under `build/`"; `README.md:59`: "CI builds both via `.github/docker-dev-config.json`".
  - fact: `.github/docker-dev-config.json` at the head lists five components, two of them with Dockerfiles under `test/`.
- Retest: The "Building images" section is true for every component of `docker-dev-config.json`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F13 minor: `test/parity/README.md` still says `test/k8s/parity/` holds the manifests, which this change deletes. (change-reach)

`test/parity/README.md:115-116` (outside the diff) · Confidence: high

- Evidence:
  - fact: `test/parity/README.md:115`: "The harness lives under [`test/k8s/parity/`](../k8s/parity/): the manifests, the chart values, and the realm imports".
  - fact: The change deletes `keycloak.yaml`, `pip-mock.yaml`, `entitlements-mock.yaml`, and `parity-suite-job.yaml` there.
- Proposed solution: Point to the test-stand chart for the manifests.
- Retest: The paragraph names only files that test/k8s/parity/ holds.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F14 minor: The `run-suite` comment says `helm test` prints the log at the end, but it prints no log for a suite Job. (comments)

`Makefile:100` · Confidence: high

- Problem: A maintainer could drop the streaming as redundant, or look for the log in the `helm test` output.
- Evidence:
  - fact: `Makefile:100`: "It prints the log only at the end, so the log is streamed while it runs."
  - fact: `helm-templates/authz-test-stand/README.md`, step 3: "`helm test --logs` prints the logs of test Pods only, and the suite is a Job: Helm 4 prints nothing for it". The recipe does not pass `--logs`.
- Suggestion:

  ```text
  # It prints no Job log, so the log is streamed while the Job runs.
  ```

- Retest: The comment does not claim that `helm test` prints the suite log.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F15 minor: The parity realm's role descriptions cite `TestTenantScopedDecisions`, `t9a`, and a tenant A wildcard policy that do not exist in this repository. (comments)

`test/k8s/parity/idp-seed/parity-realm.json:30-34` · Confidence: high

- Problem: A reader cannot find the test or the policy the roles are for, and cannot tell whether seed data is missing or the cases are still to come. `parity-mt-b-realm.json:14` cites `t9a`.
- Evidence:
  - fact: `git grep 'TestTenantScopedDecisions\|t9a'` finds only `parity-realm.json:30` and `parity-mt-b-realm.json:14`.
  - fact: No policy or test outside `test/k8s/parity/idp-seed/` names a `ROLE_MT_` role.
- Proposed solution: Say in the descriptions, or in `idp-seed/README.md`, that the two-tenant cases and their policies are not in the repository yet, or drop the references until they land.
- Retest: Every test or policy the realm descriptions name exists, or the text says it is still to come.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F16 minor: The change moves the SVT load stack from Keycloak 26.0 to 26.3.5, which no commit message claims (intent-scope)

`test/svt/common/compose/docker-compose.yml:3` · Confidence: high

- Problem: The load stack is outside the kind harness and test-stand chart that the commits describe.
- Evidence:
  - fact: At 58316ca6: `image: quay.io/keycloak/keycloak:26.0`; at the head: `quay.io/keycloak/keycloak:26.3.5@sha256:3578...`.
  - fact: None of the four commit messages mentions `test/svt`, the load stack, or a Keycloak version bump.
  - fact: `.github/workflows/svt-load-test.yaml` runs on `workflow_dispatch` only, so CI of this change does not start the new image with the SVT realm.
- Proposed solution: Claim the bump in a commit message with the SVT run that checks it, or move it to its own change.
- Retest: A commit message or description names the bump and the SVT run that passed with it, or the hunk is gone from this change.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F17 minor, pre-existing: A new realm file in `test/k8s/parity/idp-seed/` is silently left out of the chart, because the Dockerfile lists the parity realms by name (architecture)

`build/authz-agent-transfer/Dockerfile:28-29` · Confidence: high

- Problem: A fourth parity realm builds without error and is never imported, although the `idp-seed` README calls the files of that directory the realms of the parity stand, and the e2e realms are picked up by `*-realm.json`.
- Evidence:
  - fact: `build/authz-agent-transfer/Dockerfile:28-29` and `:42` name the parity realm files; line 27 uses `test/k8s/authn/*-realm.json`.
  - fact: With an added `idp-seed/parity-mt-c-realm.json`, `make test-stand-files` exits 0 and `files/realms/parity/` holds only the three listed files. With `idp-seed/*-realm.json` copied by glob, the added file appears.
  - fact: At 58316ca6, `parity-harness` also listed the parity realm files by name in `create configmap parity-realms`.
- Proposed solution: Copy `idp-seed/*-realm.json` and write the merged `parity-realm.json` over the copy, so that the directory decides which realms exist.
- Retest: A realm file added to `idp-seed/` appears under `files/realms/parity/`, or the build fails naming it.
- Disposition: extend_scope
- Follow-up: not filed

### F18 minor: A duplicate user fails the realm-file build with only `false`, naming neither the check nor the user (telemetry)

`build/authz-agent-transfer/Dockerfile:45-46` · Confidence: high

- Problem: Whoever runs `make test-stand-files`, a harness target, or the release build sees `false` and the whole RUN command, and has to search `parity-realm.json` and every user file for the duplicate.
- Evidence:
  - fact: `build/authz-agent-transfer/Dockerfile:45-46` run `jq -e '... | length == (unique | length)'` for usernames and ids.
  - fact: `make test-stand-files` with two user files that declare `parity-dup` prints `false` and `did not complete successfully: exit code: 1`; no line names the user.
- Reproducer:

  ```bash
  printf '[{"username":"parity-dup"}]\n' > test/parity/suite/testdata/realm/a.json
  cp test/parity/suite/testdata/realm/a.json test/parity/suite/testdata/realm/b.json
  make test-stand-files
  # actual:   'false' ... 'did not complete successfully: exit code: 1'
  # expected: a line naming parity-dup, what is duplicated, and where users are declared
  ```

- Proposed solution: Each check prints the duplicated value before it fails, for example `duplicate username in the parity realm: parity-dup. Declare each user once across test/k8s/parity/idp-seed/parity-realm.json and test/parity/suite/testdata/realm/*.json`, and for ids the same line with `duplicate user id` and the id.
- Retest: Build the chart-files stage with one username declared in two user files, and again with one id on two different usernames. Each build fails, and its output names the duplicated value, says whether it is a username or an id, and names where users are declared.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F21 minor: `clientCredentials.name` is the client name stored in the Secret, while `name` on every other part names the Kubernetes objects (formats)

`helm-templates/authz-test-stand/values.yaml:79-82` · Confidence: high

- Problem: `idp.name`, `tenantManager.name`, and `suite.name` rename resources. A reader who sets `clientCredentials.name` to rename the Secret changes the Secret's `name` entry instead, and nothing reports it. The values file does not say what the member is.
- Evidence:
  - fact: `templates/client-credentials.yaml`: `metadata.name: {{ .Values.clientCredentials.secretName }}` and `stringData.name: {{ .Values.clientCredentials.name | quote }}`.
- Proposed solution: Rename the member to say what it holds, such as `clientName`, and document it.
- Retest: The member's name or its comment states that it is the `name` key of the Secret, distinct from the resource name.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F22 minor: No test covers a route with no responses on a stub without a default route, which must answer 404 and panicked before this change (tests)

`test/integration/pipstub/main_test.go:240` · Confidence: high

- Problem: A later edit of the fallback can bring back the index -1 panic with every test green.
- Evidence:
  - fact: The message of 9d25da7 says "A route with no responses falls through to the default route, or to 404".
  - fact: The table gives a routed path an empty response list only together with a default route (`main_test.go:237`).
  - fact: With `main.go` changed to fall back only when a `*` route exists and to answer 404 for `!ok || (key == defaultRoute && len(route.Responses) == 0)`, `go test ./...` passes; with the row of the suggestion added, it fails. The row passes at the head.
  - inference: `main.go` of 58316ca6 indexes `Responses[-1]` for this request and panics.
- Reproducer:

  ```go
  routes["/routed"] = &pipRoute{Path: "/routed", Responses: []pipResponse{}}
  status, _ := serve(http.MethodGet, "/routed")
  // head: 404; base 58316ca6: panic: index out of range [-1]; no test asserts either
  ```

- Suggestion:

  ```go
  			`{"error":"no rule or route for /users/u-1"}`},
  		{"a routed path with no responses and no default route is 404", "/routed", []pipResponse{}, nil, 404,
  			`{"error":"no rule or route for /routed"}`},
  ```

- Retest: A test requests a path whose route has no responses on a stub with no `*` route and asserts 404; it fails (panics) on main.go of 58316ca6.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F23 minor: The default route and `requestUri` are tested only through package internals, never through `/pip-stub/configure` and `/pip-stub/calls`, which the suites use (tests)

`test/integration/pipstub/main_test.go:276-285` · Confidence: high

- Problem: A wrong JSON name for `requestUri`, or a configure handler that does not store `*` as is, keeps every test green.
- Evidence:
  - fact: The new tests write `routes[defaultRoute]` directly (`main_test.go:249`, `:263`) and read the struct field `calls[0].RequestURI` (`:282-283`).
  - fact: With the tag changed to `json:"requestURI"`, `go test ./...` passes.
  - fact: With `handleConfigure` storing `routes["/"+strings.TrimPrefix(path, "/")]`, so that `*` becomes `/*`, `go test ./...` passes.
- Reproducer:

  ```go
  // PUT /pip-stub/configure  [{"path":"*","responses":[{"statusCode":201}]}]
  // GET /users/a%2Fb         -> 201
  // GET /pip-stub/calls      -> [{"requestUri":"/users/a%2Fb", ...}]
  ```

- Proposed solution: One test configures `*` through handleConfigure with a JSON body, sends a request through handlePIP, and reads the record from handleCalls, asserting the `requestUri` key of the served JSON.
- Retest: A test fails when the served key is not `requestUri` and when a `*` route sent to /pip-stub/configure does not answer an unrouted path.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F24 minor: Nothing exercises the user merge or `profile.jq`: the repository has no user file, so the function never runs in any build or suite (tests)

`build/authz-agent-transfer/Dockerfile:43-46` · Confidence: high

- Problem: A broken merge or a wrong generated profile shows up only when the first user file is added, as `Account is not fully set up` or as golden mismatches in token claims.
- Evidence:
  - fact: `test/parity/suite/testdata/realm/` holds only `README.md`, so `map(profile)` at `Dockerfile:43` maps an empty list in every build.
  - fact: With `profile.jq` replaced by `def profile: .;`, `docker build --target chart-files` succeeds and writes the same files.
- Reproducer:

  ```json
  [{"username": "parity-r29-level-m2m"}, {"username": "parity-x", "email": "keep@x.y"}]
  // expected: lastName "R29LevelM2M", email "parity-r29-level-m2m@example.test"; the second user keeps "keep@x.y"
  // a repeated username must fail the build
  // current: no check feeds any user through the stage
  ```

- Proposed solution: A check in CI feeds a fixture user list through the same jq program and compares firstName, lastName, and email with literals, including a user that declares its own field, and runs the duplicate check on a repeated username and id.
- Retest: A check run by CI fails when profile.jq is replaced by `def profile: .;`, and when the duplicate-username check is removed.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F27 nit: The ownership-metadata troubleshooting row covers `make parity-harness` but tells the reader to run only `make e2e`. (change-reach)

`docs/local-integration-tests.md:190` · Confidence: high

- Evidence:
  - fact: `make e2e` installs nothing in `authz-parity`; after `make e2e-down`, a parity user needs `make parity`.
- Suggestion:

  ```markdown
  | `make e2e-harness` or `make parity-harness` fails with `exists and cannot be imported into the current release: invalid ownership metadata` | The cluster still holds the harness objects an older `make e2e` or `make parity` created with `kubectl apply`. Run `make e2e-down` once, then `make e2e` or `make parity`, whichever failed. |
  ```

- Retest: The row names a next step for both failing commands.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

### F28 nit: `E2E_HELM_ARGS` now reaches the test-stand install, so `--set TAG=...` meant for the agent also retags the stand's images (compatibility)

`Makefile:90` · Confidence: high

- Problem: A caller who built and loaded agent images under another tag now gets a harness install that asks for `local/pip-stub`, `local/tenant-manager`, and `local/authz-runtime-suite` at that tag, which `e2e-images` does not build. The Makefile comment and `test/k8s/README.md` say the arguments reach the stand, but not this effect.
- Evidence:
  - fact: At 58316ca6, `E2E_HELM_ARGS` went only to the two product chart installs, and the harness manifests pinned `local/...:ci`.
  - fact: At the head `Makefile:90` and `:155` end with `$(E2E_HELM_ARGS)`, and the stand's templates build images as `<repository>:{{ .Values.TAG }}`.
  - inference: The stand's Pods would stay in ErrImageNeverPull until the 10-minute timeout.
- Reproducer:

  ```bash
  make -n e2e-harness E2E_HELM_ARGS='--set TAG=dev'
  # current: the test-stand install ends with `--set TAG=dev`, so its images become local/*:dev
  # expected: the stand's images stay local/*:ci
  ```

- Proposed solution: Keep `E2E_HELM_ARGS` from overriding the stand's TAG, or give the stand install its own variable, or document the effect.
- Retest: With `E2E_HELM_ARGS='--set TAG=dev'`, the stand install of both harness targets still renders `local/*:ci` images, or the documentation of the variable says that TAG retags the stand's images too.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F30 nit: Commit 5dcb6be fixes defects that exist only inside this branch (8b85515's hard-coded `--timeout 15m` and `--logs` README step); fold it into 8b85515 before merging. (change-description)

no line · Confidence: high

- Problem: This repository merges with merge commits, so both commits reach `main`, and `git log` then records a chart README step and a fixed timeout that only the branch had. The note about running `make e2e-down` once belongs to 8b85515, the commit that causes the install failure.
- Evidence:
  - fact: `git log --format='%h %p %s' 58316ca` shows two-parent merge commits, such as 58316ca.
  - fact: 5dcb6be changes only the Makefile wait and run notes that 8b85515 added; its message says "The chart README told a stand outside kind to run `helm test authz-test-stand --logs`", a README absent from the base.
- Retest: No commit on the branch only repairs text or behavior that an earlier commit of the branch introduced.
- Introduced by: 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

### F31 nit: The `TAG` comment lists the images the tag applies to and omits `authz-runtime-suite`, which the e2e values run at that tag. (comments)

`helm-templates/authz-test-stand/values.yaml:9-12` · Confidence: high

- Evidence:
  - fact: `test/k8s/test-stand-values.yaml` sets `TAG: ci` and `suite.imageRepository: local/authz-runtime-suite`.
  - fact: The same comment calls the tag "the release version", while the release publishes neither the runtime suite nor tenant-manager.
- Proposed solution: Say that `TAG` applies to every image this repository builds, and that the release publishes only pip-stub and the parity suite.
- Retest: The comment is true for both suites the chart runs.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F32 nit: The `defaultRoute` comment and the package comment omit that a path whose route has no responses also gets the default route. (comments)

`test/integration/pipstub/main.go:122-124` · Confidence: high

- Evidence:
  - fact: `handlePIP` falls back when `!ok || len(route.Responses) == 0`; the comment says "every request whose path has no route of its own".
- Retest: Both comments name the route with no responses among the requests the default route answers.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F33 nit: The comments above the three new pipstub tests retell the test names and table rows (tests)

`test/integration/pipstub/main_test.go:222-225` · Confidence: high

- Evidence:
  - fact: main_test.go:222-224 restates the five row names at lines 235-242; :259-260 and :274-275 restate the names TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths and TestHandlePIP_RecordsTheRequestTargetAsSent with their assertions.
- Proposed solution: Delete the three comments.
- Retest: The new tests carry no comment that only repeats their name or rows.
- Introduced by: 9d25da74f7062c935b9b5cfc7861d72c5d30aa00

### F34 nit: Setting `idp.name` alone leaves the issuer at `http://idp:8080/auth`, and the chart renders without complaint (formats)

`helm-templates/authz-test-stand/values.yaml:18-28` · Confidence: high

- Problem: A stand that renames Keycloak and misses the second member issues tokens for a host that does not resolve to it. The comments of both members state the dependency, but nothing checks it.
- Evidence:
  - fact: `values.yaml`: `name: idp`, `hostname: http://idp:8080/auth`, with the comment "The issuer base, http://<name>:8080/auth."
  - fact: `templates/idp.yaml` passes `.Values.idp.hostname` to `KC_HOSTNAME` and does not compare it with `.Values.idp.name`.
- Proposed solution: Default `idp.hostname` to empty and compute `http://<idp.name>:8080/auth` in the template; keep the member as an override.
- Retest: Rendering with only `idp.name=sso` gives `KC_HOSTNAME=http://sso:8080/auth`, or fails naming `idp.hostname`.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

### F35 nit: `suite.serviceAccount` only creates an account that has no rules and no mounted token, so the option and its two template blocks can go (simplicity)

`helm-templates/authz-test-stand/templates/suite.yaml:2-11` · Confidence: medium

- Evidence:
  - fact: `values.yaml`: "A ServiceAccount of the Job's name, granted no rules. The Job does not mount its token either way."
  - fact: The chart has no Role or RoleBinding, and the suite Job sets `automountServiceAccountToken: false`.
  - inference: The account carries over `test/k8s/runtime-suite-rbac.yaml`, which existed "because the Job names it"; nothing else reads the identity.
- Retest: The chart has no `suite.serviceAccount`, or a comment names what needs the account.
- Introduced by: 8b85515c4f7f63c8306e3082d63913e0e570ecfc

## Needed to complete the review

- Do the release actions accept the `build_context` entries added to `.qubership/docker.cfg`? Their source was not available. If they ignore the key, publishing the new images breaks, which would be a major defect.
- Do the kind harnesses and `helm test` pass on a cluster at this head, including under the restricted Pod Security Standard? No cluster was available, and a failure there would change the result.
