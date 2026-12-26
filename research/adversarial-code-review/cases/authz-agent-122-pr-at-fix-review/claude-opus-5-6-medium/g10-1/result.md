# Review: test(k8s): run the kind harnesses on a test-stand chart with stock Keycloak

Result: REQUEST_CHANGES (4 major, 25 minor, 11 nit)
Revision: 58316ca6ca5d0d91932873de01fb40397d5dd4df...5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2
Not checked:
- **Chart rendering:** I read the test-stand chart but did not render or lint it, because Helm is not installed here. No Helm chart rulebook was available either, so other chart conventions went unchecked.
- **Go code:** I read the pip-stub code and its tests but did not compile or run them, and did not measure coverage, because Go is not installed here.
- **End to end:** no image was built and no suite ran on a cluster. That leaves the realm import, the stand under the restricted Pod Security Standard, and suite log streaming unconfirmed. The suite-target timings come from stand-ins for `kubectl` and `helm`.

Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. **The suite targets never read the state of the suite container** (major): `run-suite` replaced the wait for a Ready Pod with four commands that each judge from their own exit code whether the container has started. One bounded wait that reads the container's state fixes all four findings; F2 describes it. Findings F2, F5, F40, F41.
2. **Fixtures and generator steps arrive before the cases that use them** (minor): nothing exercises them, and their descriptions point to things the repository does not have. Findings F8, F12, F13.
3. **Texts still count two images** (minor): the change adds three image components and a third chart, but texts that give the old number were not updated. Findings F27, F36.

## Findings

**Major**

- **F1 major** `Makefile:49`: Raising the two timeouts the Makefile names still stops a suite after 10 minutes, because `suite.args` passes `-test.timeout 600s` as a third limit.
- **F2 major** `Makefile:105`: A suite Pod that never starts now fails `make e2e-suite` and `make parity-suite` after 15 to 35 minutes instead of 3.
- **F3 major** `helm-templates/authz-test-stand/templates/_helpers.tpl:23`: No check fails when the test-stand chart stops meeting the restricted Pod Security Standard.
- **F4 major** `test/svt/common/compose/docker-compose.yml:2`: The load-test stand moves from Keycloak 26.0 to 26.3.5, and no commit message says so.

**Minor**

- **F5 minor** `Makefile:109`: `run-suite` follows the suite log once without checking that the container has started, so both suite targets can pass without printing it.
- **F6 minor** `Makefile:89`: `make e2e-harness` and `make parity-harness` take 10 minutes to report a stub that cannot start, up from 2.
- **F7 minor, pre-existing** `helm-templates/authz-test-stand/templates/pip-stub.yaml:33`: A changed pip-stub rule file does not restart the stub, so `make parity-harness` leaves it serving the old rules.
- **F8 minor** `build/authz-agent-transfer/Dockerfile:39`: Nothing in the repository runs the user merge, `profile.jq`, or the duplicate checks on a user, because `testdata/realm/` holds no user file.
- **F9 minor** `build/authz-agent-transfer/Dockerfile:45`: When a parity user is declared twice, the chart-files build prints only `false` and names neither the user nor the rule.
- **F10 minor** `test/integration/pipstub/main_test.go:244`: The pip-stub tests stay green if the default route's path `*` or the field `requestUri` is renamed.
- **F11 minor** `test/integration/pipstub/main_test.go:235`: The default-route tests omit two cases: a route with no responses on a stub without a default route, and a rule that matches ahead of the default route.
- **F12 minor** `test/k8s/parity/idp-seed/parity-realm.json:28`: The parity realm gains tenant clients, users, and roles that no test uses. Their descriptions name a test and a policy the repository does not have.
- **F13 minor** `test/parity/README.md:69`: The page says the parity realm holds the users of `suite/testdata/realm/`, but that directory holds none.
- **F14 minor** `helm-templates/authz-test-stand/templates/idp.yaml:2`: A wrong `idp.realms` or stub `config` value fails with advice to run `make test-stand-files`, which does not help.
- **F15 minor** `helm-templates/authz-test-stand/values.yaml:82`: `clientCredentials.name` has no comment, and a reader cannot tell it from `secretName` and `username`.
- **F16 minor** `helm-templates/authz-test-stand/values.yaml:104`: `suite.serviceAccount` is a boolean whose name reads as a ServiceAccount name, and a name given to it is accepted and ignored.
- **F17 minor** `helm-templates/authz-test-stand/values.yaml:18`: `idp.hostname` repeats `idp.name`, so changing only the name leaves the old host in the issuer of every token.
- **F18 minor** `Makefile:53`: `make e2e-suite E2E_BASE_URL=...` and `make parity-suite PARITY_AC_BASE_URL=...` now ignore the address. Neither a commit message nor the comment on the variables says so.
- **F19 minor, medium confidence** `Makefile:46`: `E2E_HELM_ARGS` now also reaches the test-stand chart, where a `TAG` meant for the product images selects stub and suite images that do not exist.
- **F20 minor, medium confidence** `Makefile:105`: Interrupting `make e2e-suite` or `make parity-suite` leaves `helm test` running in the background.
- **F21 minor** `Makefile:100`: The comment on `run-suite` says that `helm test` prints the log at the end, but it prints no log for this suite.
- **F22 minor** `test/integration/pipstub/main.go:122`: The comments on the default route leave out that it also answers a path whose own route has no responses.
- **F23 minor** `test/k8s/README.md:66`: The variable list lacks `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`.
- **F24 minor** `docs/local-integration-tests.md:190`: The troubleshooting row for `invalid ownership metadata` covers `make parity-harness` but tells the user to run only `make e2e` afterwards.
- **F25 minor** `docs/local-integration-tests.md:126`: The iteration guide sends every values change to `make e2e-install e2e-suite`, which does not apply `test-stand-values.yaml`.
- **F26 minor, medium confidence** `docs/local-integration-tests.md:37`: `make e2e-suite` and `make parity-suite` now need kubectl 1.31 or later, and the prerequisites state no version.
- **F27 minor** `README.md:59`: The page still says that CI builds "both" images, that each image has its Dockerfile under `build/`, and that each chart takes a resource profile.
- **F40 minor, medium confidence** `Makefile:107`: `make e2e-suite` and `make parity-suite` pass when the release has no suite Job to run.
- **F41 minor, medium confidence** `Makefile:107`: When `helm test` fails at once, both suite targets still wait 2 minutes for a Job that will not appear.

**Nit**

- **F29 nit, medium confidence** `Makefile:49`: At the defaults `helm test` can give up just before the Job's own deadline fires, because both are 15 minutes.
- **F30 nit** `Makefile:105`: Nothing explains why `run-suite` deletes the Job first, although the chart's hook policy already deletes it.
- **F31 nit** `helm-templates/authz-test-stand/values.yaml:18`: A misspelled key in the test-stand values is ignored with no error, because the chart has no `values.schema.json`.
- **F32 nit** `test/integration/pipstub/main.go:74`: The comment on `RequestURI` is hard to parse.
- **F33 nit** `helm-templates/authz-test-stand/values.yaml:9`: The comment on `TAG` calls it the release version of tenant-manager, whose image the release does not publish.
- **F34 nit** `test/integration/pipstub/main.go:37`: The new paragraph of the package comment compares with an earlier version: "as it did before the default route existed".
- **F35 nit** (commit message of 8b85515c): It says "The parity realm gains a second tenant realm", but the new realm is a sibling, and the parity realm itself gains five clients.
- **F36 nit** `.github/docs-for-publication-task.md:76`: The page still calls `docker-dev-config.json` a "two-entry array", and it now has five entries.
- **F37 nit** `test/k8s/authn/REALM-DESCRIPTION.md:82`: The page lists two realm files for the harness Keycloak, which imports four.
- **F38 nit** `helm-templates/authz-test-stand/values.yaml:102`: No values file, test, or page uses `suite.secretEnv`, and no commit message mentions it.
- **F39 nit** `test/integration/pipstub/main_test.go:222`: The comments above the three new pip-stub tests repeat the test names and the table rows; delete them.

## Needed to complete the review

- **Read-only root filesystem:** does the entrypoint of `qubership-core-base:2.4.2` run with one? The chart now sets it on pip-stub and the suite images; if the entrypoint writes outside `/tmp`, they do not start. A green run of the "Kind end-to-end" and "Parity on kind" CI jobs at this head settles it.
- **arm64:** does the pinned `qubership-core-base:2.4.2` digest include `linux/arm64`? The dev and release builds now build pip-stub and the parity suite for it, and a missing platform fails them.
- **Rendering and Go tests:** does the chart render and lint, and do the Go tests pass? The "Chart lint and render" CI job and the Build workflow at this head settle it.

The ledger has the evidence, proposed fixes and acceptance checks for each finding. I left the checkout unchanged, removed the review's worktrees, and published nothing.

Files are in /var/tmp/eval-247/tmp/tmp.uf9dXZpBr2/cache/adversarial-code-review/github-Netcracker-qubership-authz-agent-122/round-1-5dcb6be8:
- review.json
- ledger.md
