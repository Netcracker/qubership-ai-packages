## 1. Comments consistent with the code and with each other

Reviewed commit `5dcb6be` against `17b17fc`. No files changed.

- **F1. The suite runner comments misstate log behavior.** “It prints the log only at the end” attributes the Job’s log to `helm test`, although the recipe gets the log from `kubectl`. The three-minute polling claim counts only the sleeps. Each `kubectl logs` attempt can also wait for a Pod or an API response. Describe Helm as reporting the test result and `kubectl` as streaming the log. Describe the polling as up to 90 attempts with two-second sleeps. See `english-developer-style` §4 on naming the component that performs the action. [Makefile:99](Makefile:99)
- **F2. The chart README describes `--timeout` as a bound on the whole command.** Helm applies it per Kubernetes operation. Deleting the previous hook and watching the new Job can each use a separate timeout. Describe the per-operation limit and leave time for Helm to observe the Job’s terminal status. [Chart README:69](helm-templates/authz-test-stand/README.md:69)
- **F3. The harness troubleshooting row gives one cause for a chart-wide wait.** `helm upgrade --install --wait` can time out on a stub or another unready resource even when Keycloak is ready. List a slow Keycloak pull as one possibility. Use the harness’s configured kind context and namespace in the diagnostic command so it inspects the same cluster as the failed install. [Local integration guide:191](docs/local-integration-tests.md:191)

## 2. Claimed cases covered

The claims came from the three supplied review comments and the commit message. The PR title, description, and merge base were unavailable. The diff contains no unrelated behavior, version, or dependency change.

| Claimed case or command | Named coverage and evidence |
| --- | --- |
| `make e2e-harness` installs the runtime harness. `make parity-harness` installs the parity harness. | `kind-e2e` and `kind-parity` run the respective commands on fresh clusters with Helm 4.3.1. The recipes select their own namespaces and values files and pass `--wait --timeout 10m`. |
| Older runtime objects (`keycloak`, `keycloak-realms`, `pip-stub`, `entitlements-mock`, `tenant-manager`, the credentials Secret, and the `runtime-suite` ServiceAccount) and older parity objects trigger `exists and cannot be imported into the current release: invalid ownership metadata`. `make e2e-down` followed by `make e2e` or `make parity` recovers. | None for either inherited state or recovery sequence. The pre-chart recipes show `kubectl apply`, and the current recipes install overlapping objects as a Helm release. Local Helm 3 source checks the ownership label and release annotations. Helm 4 help confirms that bypassing ownership checks requires `--take-ownership`, which the default recipes omit. `make e2e-down` deletes the selected kind cluster. See F6 and F8. |
| `make e2e-suite` and `make parity-suite` run the respective Jobs with a default `--timeout 15m`. The shared recipe deletes the previous Job, waits for creation, polls for logs, and follows them with `kubectl logs -f job/<name>`. | `kind-e2e` runs `TestRuntimeSuite` through `make e2e-suite`. `kind-parity` runs `TestParitySuite` through `make parity-suite`. They cover the default path on Helm 4.3.1. A fresh CI run does not exercise deletion of a previous Job. |
| `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` independently let Helm wait past 15 minutes. | None for either override in CI or a recorded integration run. Dry runs passed `17m` and `19m` to the correct targets, and rendering passed the requested deadline to each Job. See F5 and F7. |
| The old `helm test authz-test-stand --timeout 15m --logs` fails to retrieve the Job log. | None on the two stated releases. Local Helm 3.15.2 source requests logs from a Pod named after the hook, which accounts for `unable to get pod logs for parity-suite`. Helm 4.3.0 help limits `--logs` to test Pods. The commit reports the exact observations for 3.22.1 and 4.3.1. |
| Standalone `helm test authz-test-stand --timeout 15m` runs the hook, returns nonzero on failure, and replaces the previous Job on a rerun. `kubectl logs job/parity-suite` prints the log afterward. | None for the exact transfer-image procedure. The chart renders a `batch/v1` test hook with `before-hook-creation`. Local Helm 3 source propagates hook errors, and Helm 4 help describes running the release’s tests. `kubectl logs` resolves a Job to a Pod using the Job selector. CI uses explicit kind context and namespace flags and follows logs during the run. See F4. |
| `kubectl -n authz-e2e get pods` diagnoses the harness wait, then `make e2e-harness` retries. | None for the exact diagnostic and retry sequence. `kubectl` uses the current context when the command omits `--context`. CI runs the harness target once. See F3. |

- **F4. The standalone log example can target the wrong Job.** The guide asks readers to use their own values but gives a literal `job/parity-suite` command. Rendering with `suite.name=renamed-parity-suite` changes the Job name. Keep the default example and explicitly tell readers to substitute their configured `suite.name` and use the release’s context and namespace. Record the exact standalone procedure on Helm 3.22.1 and 4.3.1, including a failing Job whose log remains available and a second invocation that replaces it. [Chart README:61](helm-templates/authz-test-stand/README.md:61)
- **F5. The timeout regression has no named check for either target.** Add a cluster-free check through `make e2e-suite` and `make parity-suite` that observes the Helm arguments for distinct overrides and for the unchanged defaults. Record a Job run that exercises the longer wait after aligning the limits in F7. See `test-authoring` §§3–4. [Makefile:107](Makefile:107)

## 3. Boundaries, partitions, and the negative control

- **F6. The migration remedy has only fresh-cluster coverage.** Verify each pre-chart setup by creating it with the old targets, observing the ownership error on the corresponding new harness install, then running the documented teardown and rebuild on the same `KIND_CLUSTER`. Keep the fresh runtime and parity installs as controls. See `test-authoring` §§3–4. [Local integration guide:190](docs/local-integration-tests.md:190) · [Kind harness README:47](test/k8s/README.md:47)
- **F7. Raising the two documented limits still leaves a 10-minute test timeout.** With a 1,020-second Job deadline and a 19-minute Helm wait, both Go binaries still get `-test.timeout 600s` and panic after 10 minutes of test execution. At the defaults, the Job deadline and Helm watch both get 900 seconds, so Helm has no guaranteed margin to observe a deadline failure. The CI jobs also cap the full run at 30 minutes minus setup. A 30-minute binary timeout, 1,801-second Job deadline, and `30m2s` Helm wait still hit that CI cap first. The two-minute creation wait and log polling govern log startup, and the foreground log stream can keep Make waiting after Helm exits. Derive the binary, Job, and Helm limits from the suite budget with time for startup and status reporting. Account for setup in CI or document the smaller CI budget. Verify which limit fires at the defaults and just past each competing limit. See `test-authoring` §4. [Makefile:49](Makefile:49) · [Runtime values:52](test/k8s/test-stand-values.yaml:52) · [Chart values:86](helm-templates/authz-test-stand/values.yaml:86) · [CI workflow:120](.github/workflows/integration-tests.yaml:120) · [CI workflow:168](.github/workflows/integration-tests.yaml:168)

Dry runs exercised Helm values immediately below and above 15 minutes. Helm 4.3.0 rejected empty and malformed arguments separately. Rendering confirmed Job deadlines of 899, 900, and 901 seconds on both paths. These checks establish argument and template wiring. The default CI suites exercise the same 15-minute path as the base commit.

## 3a. Level, placement, and the environment

The Make invocation is the smallest interface that exposes the changed argument wiring. F5 belongs at that level. Ownership recovery and the standalone hook and log lifecycle require Kubernetes, as covered by F4 and F6. The chart-render job checks manifests. Local lint and rendering passed with the file-backed fixtures disabled because the generated files were absent. [CI workflow:57](.github/workflows/integration-tests.yaml:57)

## 4. Names by content, not by position

None. The new variable names identify their suites, and the procedural ordinals describe execution order.

## 5. The failure report

None. The diff adds or changes no test assertion, failure message, or parameterized case ID.

## 6. What the writer says it verified

The commit records the old Helm log outcomes on two versions. It supplies no named regression test observed red on the base or mutation verdict. The review’s local checks establish consistency and flag wiring.

## 7. Siblings of the change

- **F8. The ownership remedy sends parity users to the runtime suite.** The troubleshooting row names both harnesses but attributes both failures to an older `make e2e` and ends with `make e2e`. The default parity namespace has its own objects from the old parity setup. After `make e2e-down` on the same cluster, tell readers to rerun `make e2e` for runtime or `make parity` for parity. The kind harness README already names both old setups and lists both entry points. [Local integration guide:190](docs/local-integration-tests.md:190) · [Kind harness README:37](test/k8s/README.md:37)
- **F9. The override list and iteration guides omit how to apply the new timeout configuration.** Add both Make variables and their defaults to the override list. The iteration guides send changed chart values through `e2e-install` or `parity-install`, which update the product releases. Tell readers changing suite values to rerun `e2e-harness` or `parity-harness` to update the test-stand release before running the suite. [Kind harness README:66](test/k8s/README.md:66) · [Local integration guide:126](docs/local-integration-tests.md:126) · [Parity README:52](test/parity/README.md:52)

`e2e-suite` and `parity-suite` are the two callers of `run-suite`. Both pass their own timeout. The chart README is the only standalone `helm test` procedure found.

## 8. Cases added at one site

None. Both drift commands completed with empty output. Manual inspection and the per-file history show one commit in the supplied range, below the three-change threshold.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| F1. Misstated log source and polling bound | Substantive | `Makefile:99` | 1 |
| F2. Per-operation timeout described as a command deadline | Substantive | `helm-templates/authz-test-stand/README.md:69` | 1 |
| F3. Harness timeout diagnosis and context | Substantive | `docs/local-integration-tests.md:191` | 1 |
| F4. Standalone log command assumes the default Job name | Substantive | `helm-templates/authz-test-stand/README.md:61` | 2 |
| F5. Timeout override regression has no named check | Substantive | `Makefile:107` | 2 |
| F6. Recovery from inherited objects is unverified | Substantive | `docs/local-integration-tests.md:190` | 3 |
| F7. Test binary, Job, Helm, and CI limits can preempt one another | Substantive | `Makefile:49` | 3 |
| F8. Parity recovery restarts the runtime suite | Substantive | `docs/local-integration-tests.md:190` | 7 |
| F9. Override list and iteration guides omit suite timeout wiring | Substantive | `test/k8s/README.md:66` | 7 |

The drift script does not parse Makefiles or Markdown, `docs-page-authoring` was absent from the supplied skill directory, and live Kubernetes checks on Helm 3.22.1 and 4.3.1 were unavailable.
