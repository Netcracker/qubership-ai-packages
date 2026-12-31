# Review: Netcracker/qubership-authz-agent#122

Result: APPROVE (0 major, 25 minor, 4 nit)
Revision: 58316ca6ca5d0d91932873de01fb40397d5dd4df...5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

Not checked:
- **Tests and chart render:** Go and Helm are not installed here, so no Go tests, chart render or lint ran. The pip-stub changes, the chart templates and the `helm test --logs` claims for Helm 3.22.1 and 4.3.1 were checked by reading only.
- **Cluster behavior:** nothing ran in a cluster. It is unchecked whether the stand starts under the restricted Pod Security Standard with read-only root filesystems, or whether a cluster from the older `make e2e` upgrades as described. How long a failing suite takes to report was not measured in a cluster either.
- **Release pipeline:** it is unchecked whether the external release actions accept the new `build_context` entries in `.qubership/docker.cfg`, and how they tag the three new images.
- **Helm chart conventions:** this check did not run because its rulebook is not installed.
- **Security coverage:** the security pass did not read most of the changed lines in the `Makefile` or `build/authz-agent-transfer/profile.jq`.
- **Value names:** the check of the chart's value names was not blind, because the reviewer had already read the templates.

## Main problems

1. The test-stand chart has no render assertions (minor): CI only lints the new chart. Findings F22, F23.
2. `run-suite` does not act on the state of the Job (minor): it discards the outcome of its `kubectl` steps and takes its result and timing from `helm test` alone. Findings F4, F16.
3. The limits of a long suite are not documented together (minor): the wait, the Job deadline and the test binary's timeout are set in separate places. Findings F6, F14.
4. Parity fixtures and user merging land ahead of the cases that use them (minor). Findings F13, F19, F25.

## Findings

- **F1 minor, pre-existing** `helm-templates/authz-test-stand/templates/pip-stub.yaml:32`: A changed pip-stub rule file does not restart the stub, so `make parity-harness` leaves `pip-mock` running the old rules.
- **F2 minor** `Makefile:114`: `make e2e-suite E2E_BASE_URL=...` and `make parity-suite PARITY_AC_BASE_URL=...` now ignore the address and run against the one set at the last harness install.
- **F3 minor, medium confidence** `docs/local-integration-tests.md:37`: The suite targets now need `kubectl wait --for=create` (kubectl 1.31 or later), and the prerequisites table states no kubectl version.
- **F4 minor, medium confidence** `Makefile:105`: When the suite Pod cannot start, `run-suite` reports it only when the 15-minute `helm test` wait ends, or after about 33 minutes if no Pod is created. The old recipe stopped at its 3-minute Ready wait.
- **F5 minor, medium confidence** `Makefile:89`: A stub or emulator that cannot start now fails `e2e-harness` and `parity-harness` after 10 minutes instead of the old 2-minute per-Deployment `rollout status`.
- **F6 minor** `Makefile:49`: The documented way to run a longer suite (raise `E2E_SUITE_TIMEOUT` and `suite.activeDeadlineSeconds`) still stops at 10 minutes, because `suite.args` passes `-test.timeout 600s`.
- **F7 minor** `helm-templates/authz-test-stand/templates/idp.yaml:2`: A mistyped `idp.realms` or `pipStub.instances.<name>.config` fails with advice to run `make test-stand-files` only, and the message does not name the value to check.
- **F8 minor** `Makefile:99`: The `run-suite` comment says `helm test` prints the log at the end, but Helm prints no log for this Job, as the same change documents.
- **F9 minor** `README.md:59`: The README still says CI builds "both" images from `.github/docker-dev-config.json`, which now lists five.
- **F10 minor** `docs/local-integration-tests.md:190`: The new troubleshooting row covers `make parity-harness`, but its remedy ends with `make e2e`, which does not run the parity targets.
- **F11 minor** `docs/local-integration-tests.md:104`: The page says `e2e-harness` installs the suite Job and waits until it is Ready, but the Job is a `helm test` hook that the install does not create.
- **F12 minor** `test/parity/README.md:115`: The parity README still says the harness directory holds the manifests, which this change deletes.
- **F13 minor** `test/parity/README.md:69`: The parity README says the `parity` realm holds the users of `suite/testdata/realm/` and that cases need them, but that directory holds no user file.
- **F14 minor** `test/k8s/README.md:66`: The new Make variables `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are missing from the list of overridable variables.
- **F15 minor, medium confidence** `helm-templates/authz-test-stand/values.yaml:86`: The chart has no `values.schema.json`, so a misspelled key such as `suite.enable: true` is accepted and `helm test` then succeeds without running any suite.
- **F16 minor, medium confidence** `Makefile:107`: `make e2e-suite` exits 0 when `helm test` runs no suite, because the recipe's status is that of `helm test` alone.
- **F17 minor** `build/authz-agent-transfer/Dockerfile:27`: The Dockerfile lists the parity realm files by name in two places, so a realm file added to `idp-seed/` is left out of the stand without any error.
- **F18 minor** `test/svt/common/compose/docker-compose.yml:3`: The SVT Compose stack moves Keycloak from 26.0 to 26.3.5, and no commit message claims it.
- **F19 minor** `test/k8s/parity/idp-seed/parity-realm.json:28`: The `parity` realm gains tenant clients, users and roles for tests that are not in the repository. Their descriptions cite `TestTenantScopedDecisions` and `t9a`, and no commit message says the existing realm changed.
- **F20 minor** `build/authz-agent-transfer/Dockerfile:45`: A user declared twice fails the image build with only `false` in the log, naming neither the user nor the file.
- **F21 minor** `test/integration/pipstub/main_test.go:242`: No test covers a route with no responses on a stub without a default route, which the change claims answers 404.
- **F22 minor** `helm-templates/authz-test-stand/templates/_helpers.tpl:23`: No check fails if the test-stand chart loses the security settings that the restricted Pod Security Standard requires.
- **F23 minor** `helm-templates/authz-test-stand/templates/idp.yaml:1`: The chart's refusals and off-by-default parts have no render check.
- **F24 minor** `test/integration/pipstub/main_test.go:276`: The `requestUri` test reads the Go field, so renaming the JSON key that `/pip-stub/calls` returns keeps it green.
- **F25 minor** `build/authz-agent-transfer/Dockerfile:43`: No build or test runs the user merge in `chart-files` (profile defaults, duplicate rejection).
- **F26 nit** `helm-templates/authz-test-stand/templates/_helpers.tpl:2`: The comment says the single-label selectors let the Makefile's `deploy/<name>` address a part, but `deploy/<name>` resolves by object name, not by selector.
- **F27 nit, medium confidence** (commit history): Commit 5dcb6be mostly repairs what 8b85515 introduced on this branch, so squash those fixes into it.
- **F28 nit** `helm-templates/authz-test-stand/values.yaml:26`: `idp.hostname` repeats `idp.name`, so renaming the Service without editing `hostname` installs a Keycloak that issues tokens under the old Service name.
- **F29 nit** `test/integration/pipstub/main_test.go:222`: The comments above the three new pipstub tests mostly retell their names and rows.

---

**About the approval:** four findings were first rated major, and the verification pass lowered all four to minor. They are the slow failure when the suite Pod can't start (F4), the unclaimed Keycloak upgrade (F18) and the two missing checks (F21, F22). Look at those first if you weigh them differently.

Nothing was published. The problem, evidence and proposed fix for each finding are in the ledger:

- `/var/tmp/eval-247/tmp/tmp.LO1Javn3Zd/cache/adversarial-code-review/local-repo-5dcb6be8/round-1-5dcb6be8/ledger.md`
- `/var/tmp/eval-247/tmp/tmp.LO1Javn3Zd/cache/adversarial-code-review/local-repo-5dcb6be8/round-1-5dcb6be8/review.json`
