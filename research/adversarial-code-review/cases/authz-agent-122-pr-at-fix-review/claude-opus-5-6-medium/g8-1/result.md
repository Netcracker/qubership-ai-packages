# Review: Netcracker/qubership-authz-agent#122, kind harnesses on a test-stand chart

Result: REQUEST_CHANGES (4 major, 26 minor, 9 nit); one more minor, F9, is older than this change
Revision: `58316ca6ca5d0d91932873de01fb40397d5dd4df...5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2`
Not checked:
- The kind harnesses, `helm test`, the Keycloak realm import and the Docker builds were not run, because no cluster was available and Docker was not used. They were judged from the rendered chart, `make -n`, and runs with stand-ins for `kubectl` and `helm`.
- The chart was not checked against a dedicated Helm chart rulebook, because that skill is not installed. Its templates and values were read for correctness, value formats and security.

Held until the code is settled: 1 finding (F30, squash 5dcb6be into 8b85515; in the ledger)

## Main problems

1. **`run-suite` does not tie the background `helm test` to the rest of the recipe** (major): a failed wait does not stop helm, helm's exit does not end the wait or the log stream, and an interrupt reaches only the foreground commands. F1 carries the fix. Findings F1, F5, F39.
2. **The three limits on a suite's run time are neither ordered nor documented together** (major): a run ends at the first of `-test.timeout`, `suite.activeDeadlineSeconds` and the helm wait, and two of the defaults are equal. Findings F2, F23, F40.
3. **Realm content and tooling arrive before the cases that use them** (minor): 8b85515 carries clients, users, a user merge and descriptions for parity cases that are not in the repository yet. Findings F13, F14, F15, F16.

## Findings

**Major**

- **F1 major** `Makefile:107`: `run-suite` does not follow the `helm test` it starts. A suite Pod that cannot start fails `make e2e-suite` and `make parity-suite` after 15 minutes instead of 3, or after about 33 when the Job gets no Pod.
- **F2 major** `Makefile:49`: A suite still cannot outlast 10 minutes after the documented steps, because `suite.args` passes `-test.timeout 600s`.
- **F3 major** `test/svt/common/compose/docker-compose.yml:3`: The change moves the load-test stack from Keycloak 26.0 to 26.3.5, and no commit message says so.
- **F4 major** `helm-templates/authz-test-stand/templates/_helpers.tpl:23`: No check fails if the test-stand chart loses its restricted Pod Security settings.

**Minor**

- **F5 minor** `Makefile:107`: Interrupting `make e2e-suite` with Ctrl-C leaves `helm test` running in the background for up to 15 minutes.
- **F6 minor** `Makefile:53`: `make e2e-suite E2E_BASE_URL=…` now silently runs the suite against the address set at `e2e-harness`, and no commit message says so.
- **F7 minor** `Makefile:46`: `E2E_HELM_ARGS='--set TAG=…'` now also retags the stubs and the suite, whose images exist in the node only as `:ci`.
- **F8 minor** `helm-templates/authz-test-stand/templates/suite.yaml:45`: A number in the chart values reaches the Pods garbled, such as `1e+06` or `%!s(float64=12345)`.
- **F9 minor, pre-existing** `helm-templates/authz-test-stand/templates/pip-stub.yaml:33`: A changed pip-stub rule file does not restart the stub, so `make parity-harness` leaves `pip-mock` answering with the old rules. The author can fix it here or separately.
- **F10 minor** `test/integration/pipstub/main.go:34`: The `*` default route and `requestUri` miss a request whose path has an empty or `..` segment, because `ServeMux` redirects it before `handlePIP` runs.
- **F11 minor** `helm-templates/authz-test-stand/values.yaml:15`: Setting `idp.name` alone leaves `idp.hostname` at `http://idp:8080/auth`, so the issuer names a Service that does not exist.
- **F12 minor** `helm-templates/authz-test-stand/templates/idp.yaml:2`: For a misspelled `idp.realms` or pip-stub `config`, the chart tells the reader to run `make test-stand-files`, which does not help.
- **F13 minor** `build/authz-agent-transfer/Dockerfile:32`: The realm merge and `profile.jq` run on no input, so nothing checks them until the first user file arrives.
- **F14 minor** `test/k8s/parity/idp-seed/parity-realm.json:28`: The `parity` realm gains five clients, four users, two roles and a `level` mapper that no commit message names and no test uses.
- **F15 minor** `test/k8s/parity/idp-seed/parity-mt-b-realm.json:12`: The realm descriptions cite `TestTenantScopedDecisions` and `t9a`, which do not exist in the repository.
- **F16 minor** `test/parity/README.md:69`: The page says the `parity` realm holds the users of `suite/testdata/realm/`, but that directory has no user file.
- **F17 minor** `test/integration/pipstub/main_test.go:276`: No test configures the `*` route over `/pip-stub/configure` or reads `requestUri` from `/pip-stub/calls`.
- **F18 minor** `test/integration/pipstub/main_test.go:235`: No case covers a route with no responses on a stub that has no default route, which used to panic.
- **F19 minor** `test/integration/pipstub/main_test.go:263`: The sequence test passes when the default route skips every second response.
- **F20 minor** `test/integration/pipstub/main.go:122`: The `defaultRoute` comment does not say that a route with no responses also falls through to it, or that `/pip-stub/reset` leaves it registered.
- **F21 minor** `test/parity/suite/pip_control.go:29`: The parity suite's notes on pip-stub still say path matching is literal with "No wildcards", but `*` is now a default route.
- **F22 minor** `Makefile:100`: The `run-suite` comment says `helm test` prints the log at the end, but it never prints the log of a suite that is a Job.
- **F23 minor** `test/k8s/README.md:66`: The list of variables that override the harness defaults lacks the new `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`.
- **F24 minor** `docs/local-integration-tests.md:190`: The fix for the `invalid ownership metadata` error tells a `make parity-harness` user to run `make e2e`, which does not install the parity stand.
- **F25 minor** `test/k8s/README.md:20`: The README says a changed realm file takes effect with the next harness run, but the agent keeps the old realm keys until it is restarted.
- **F26 minor** `README.md:59`: The README still says CI builds "both" images from `.github/docker-dev-config.json`, which now lists five.
- **F27 minor** `helm-templates/authz-test-stand/README.md:57`: The chart README runs the suite without saying that `authz-policy-admin` and the agent have to be installed first.
- **F28 minor** `test/parity/README.md:109`: The directory layout lacks `testdata/realm/`, and the line below it still lists "the manifests" the change deleted.
- **F29 minor, medium confidence** `docs/local-integration-tests.md:37`: `make e2e-suite` and `make parity-suite` now need kubectl 1.31 or later, and no prerequisites list says so.
- **F39 minor** `Makefile:110`: `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` stop only helm: the target keeps streaming the log until the suite ends by itself, and then fails.

**Nit**

- **F31 nit** `helm-templates/authz-test-stand/README.md:5`: A misspelled key in the test-stand values is accepted silently, because the chart has no `values.schema.json`.
- **F32 nit, medium confidence** `Makefile:90`: A stub that cannot start now fails `e2e-harness` and `parity-harness` after 10 minutes instead of 2.
- **F33 nit** `helm-templates/authz-test-stand/templates/suite.yaml:2`: `suite.serviceAccount` creates a ServiceAccount that has no effect and can be removed.
- **F34 nit** `Makefile:105`: `run-suite` deletes the Job that `helm test` would delete itself, and no comment says why.
- **F35 nit** `helm-templates/authz-test-stand/values.yaml:77`: `clientCredentials.name` has no description, and a reader cannot tell it from `username`.
- **F36 nit** `docs/local-integration-tests.md:104`: The page says `e2e-harness` installs the suite Job and waits until it is Ready, while the Job is not created until `helm test`.
- **F37 nit** `test/integration/pipstub/main.go:74`: The `RequestURI` comment explains the field by "a caller that encodes a value in the path differently from one that does not", which can be read two ways.
- **F38 nit** `test/integration/pipstub/main.go:37`: The package comment ends the default-route paragraph with history: "as it did before the default route existed".
- **F40 nit, medium confidence** `Makefile:51`: The default helm wait equals the Job's deadline of 900 seconds, so helm can give up just before the Job reports `DeadlineExceeded`.

## Needed to complete the review

- **Do all the stand's Pods start under the restricted Pod Security Standard and with a uid that OpenShift assigns?** This includes the read-only root filesystem where the chart sets it. A Pod that fails to start there would be another major finding, against 17b17fc.
- **Does `make test-stand-files` build?** The `chart-files` stage was read but not built, and the chart was rendered from copied source files. A failure there would break both harnesses.

## Notes on the run

- **Possible network access:** a quoting mistake in one reviewer's probe ran `make lint` in a temporary worktree. That target calls `npx --yes markdownlint-cli2`, so it may have contacted the npm registry. No finding uses its output.
- **Not re-tested:** a second Ctrl-C probe was denied permission. F5 rests on an earlier run with real helm. The supervised recipe that F1 proposes has not been run.
- **Cleanup:** the temporary worktrees are removed. I also deleted `go.work.sum`, an ignored file that appeared in this checkout during the review. The checkout is clean at the reviewed head, and nothing was published.

Each finding's evidence, proposed fix and acceptance check are in the ledger:

- `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.7nAfjTinn5/cache/adversarial-code-review/local-repo-5dcb6be8/round-1-5dcb6be8/ledger.md`
- `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.7nAfjTinn5/cache/adversarial-code-review/local-repo-5dcb6be8/round-1-5dcb6be8/review.json`
