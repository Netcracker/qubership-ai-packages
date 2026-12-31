# Review: PR #122, test-stand chart for the kind harnesses (title taken from the commit messages)

Result: APPROVE (0 major, 26 minor, 10 nit)<br>
Revision: `58316ca6ca5d0d91932873de01fb40397d5dd4df...5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2`<br>
Not checked:
- **Cluster:** nothing ran on Kubernetes. That leaves out the harness targets, `helm test`, Keycloak startup under the restricted Pod Security Standard, both suites, and the upgrade from the `kubectl apply` harness. Failure timings come from the recipes and from stand-in `kubectl` and `helm` commands.
- **Helm version:** templates were rendered with 3.22.1 only, not 4.3.1.
- **Release:** the `build_context` settings for the pip-stub and parity-suite images were not checked against the actions that read them.
- **Realms:** I did not check whether the added parity realm data changes existing parity cases, or import the SVT realm into Keycloak 26.3.5.
- **Security:** the security review did not read most of the changed `Makefile` targets, the release workflow change, or the step that fills in realm user profile fields.
- **Chart conventions:** the chart was not checked against Helm authoring conventions (values schema, upgrades with an operator's own values), because that rulebook was not available.

The counts cover defects this change introduces. F7 and F17 are older than the change and are listed with the rest.

## Main problems

1. **Start waits have no shared owner (minor):** `run-suite` and the harness targets each bound the wait for a Pod to start in their own way. Findings F4, F37, F29, F38.
2. **The suite address is fixed when the harness is installed (minor):** only the `*-harness` targets now read it. Findings F2, F3.
3. **Template failures assume the only cause is ungenerated files (minor):** neither message names the values key. Findings F19, F20, F36.
4. **Nothing asserts what the test-stand chart renders (minor):** CI only lints it. Findings F25, F26.

## Findings

**Make targets and harness behavior**
- **F1 minor** `Makefile:106`: `make e2e-suite` and `make parity-suite` exit 0 without running any test when the installed test-stand release has no suite Job.
- **F2 minor** `Makefile:114`: `make e2e-suite E2E_BASE_URL=...` and `make parity-suite PARITY_AC_BASE_URL=...` now silently ignore the address and test the one set at harness install.
- **F3 minor** (message of commit `8b85515`): it does not say that `E2E_BASE_URL` and `PARITY_AC_BASE_URL` now take effect only at `*-harness`.
- **F4 minor** `Makefile:105`: a suite Pod that never starts fails the suite targets after about 15 minutes instead of 3, and after about 33 where the Job has no Pod. The CI job times out at 30.
- **F5 minor, medium confidence** `Makefile:108`: the suite targets now need kubectl 1.31 or later for `wait --for=create`, and no prerequisite says so.
- **F6 minor** `Makefile:49`: following the suite timeout comment still kills a suite at 10 minutes, because `suite.args` passes `-test.timeout 600s`.
- **F37 minor** `Makefile:105`: the suite and harness targets each bound their start waits separately, so a Pod that cannot start is reported later than before.

**Chart, build, and test data**
- **F7 minor, pre-existing** `helm-templates/authz-test-stand/templates/pip-stub.yaml:30`: a changed pip-stub rule file does not restart the stub Pod, so the stub keeps answering with the old rules.
- **F16 minor** `test/svt/common/compose/docker-compose.yml:3`: the SVT load stack moves from Keycloak 26.0 to 26.3.5, which no commit message mentions.
- **F17 minor, pre-existing** `build/authz-agent-transfer/Dockerfile:28`: a new realm file in `test/k8s/parity/idp-seed/` is silently left out of the chart, because the Dockerfile lists the parity realms by name.
- **F18 minor** `build/authz-agent-transfer/Dockerfile:45`: a duplicate user fails the realm-file build with only `false`, naming neither the check nor the user.
- **F19 minor** `helm-templates/authz-test-stand/templates/idp.yaml:4`: a wrong or unset `idp.realms` is reported as missing generated files, without naming the setting or its accepted values.
- **F20 minor** `helm-templates/authz-test-stand/templates/pip-stub.yaml:6`: a wrong pip-stub `config` name is reported as missing generated files, without naming the values key.
- **F21 minor** `helm-templates/authz-test-stand/values.yaml:79`: `clientCredentials.name` is the client name stored in the Secret, while `name` on every other part names the Kubernetes objects.
- **F36 minor** `helm-templates/authz-test-stand/templates/idp.yaml:2`: the missing-file failure is written separately in two places, and neither picks the remedy that fits.

**Documentation and comments**
- **F8 minor** `helm-templates/authz-test-stand/README.md:57`: the transfer-image instructions run `helm test` without installing the charts under test or waiting for the stand.
- **F9 minor** `docs/local-integration-tests.md:104`: the guide says `e2e-harness` installs the suite Job and waits for it, but only `helm test` creates that Job.
- **F10 minor** `test/k8s/authn/REALM-DESCRIPTION.md:82`: it says Keycloak runs with two realm files, but the chart imports all four.
- **F11 minor** `test/k8s/README.md:65`: `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are missing from the list of overrides.
- **F12 minor** `README.md:59`: it still says CI builds "both" images, but `docker-dev-config.json` now lists five.
- **F13 minor** `test/parity/README.md:115`: it still says `test/k8s/parity/` holds the manifests, which this change deletes.
- **F14 minor** `Makefile:100`: the `run-suite` comment says `helm test` prints the log at the end, but it prints none for a suite Job.
- **F15 minor** `test/k8s/parity/idp-seed/parity-realm.json:30`: role descriptions cite `TestTenantScopedDecisions`, `t9a`, and a tenant A wildcard policy that do not exist in this repository.

**Tests**
- **F22 minor** `test/integration/pipstub/main_test.go:240`: no test covers a route with no responses on a stub without a default route. It must answer 404, and it panicked before this change.
- **F23 minor** `test/integration/pipstub/main_test.go:276`: the default route and `requestUri` are never tested through `/pip-stub/configure` and `/pip-stub/calls`, which the suites use.
- **F24 minor** `build/authz-agent-transfer/Dockerfile:43`: nothing exercises the user merge or `profile.jq`, because the repository has no user file.
- **F25 minor** `helm-templates/authz-test-stand/templates/_helpers.tpl:23`: no check fails if the chart loses its security contexts.
- **F26 minor** `helm-templates/authz-test-stand/templates/idp.yaml:33`: nothing asserts that every part is off by default, or that Keycloak restarts when a realm file changes.

**Nits**
- **F27 nit** `docs/local-integration-tests.md:190`: the ownership-metadata troubleshooting row covers `make parity-harness` but says to run only `make e2e`.
- **F28 nit** `Makefile:90`: `E2E_HELM_ARGS` now reaches the stand install, so `--set TAG=...` meant for the agent also retags the stand's images.
- **F29 nit, medium confidence** `Makefile:89`: a stub or tenant-manager Pod that never becomes Ready now fails `make e2e-harness` after 10 minutes instead of 2.
- **F30 nit** (commit `5dcb6be`): it fixes defects that exist only inside this branch, so fold it into `8b85515` before merging.
- **F31 nit** `helm-templates/authz-test-stand/values.yaml:9`: the `TAG` comment omits `authz-runtime-suite`.
- **F32 nit** `test/integration/pipstub/main.go:122`: the `defaultRoute` and package comments omit that a route with no responses also falls through to the default.
- **F33 nit** `test/integration/pipstub/main_test.go:222`: the comments above the three new tests retell the test names and table rows.
- **F34 nit** `helm-templates/authz-test-stand/values.yaml:18`: setting `idp.name` alone leaves the issuer at `http://idp:8080/auth`, and the chart renders without complaint.
- **F35 nit, medium confidence** `helm-templates/authz-test-stand/templates/suite.yaml:2`: `suite.serviceAccount` creates an account with no rules and no mounted token, so the option can go.
- **F38 nit** `Makefile:107`: when `helm test` fails before creating the Job, the suite targets still wait two minutes for it.

## Needed to complete the review

- **Do the release actions accept `build_context` in `.qubership/docker.cfg`?** Their source was not available. If they ignore the key, publishing the new images could break, which would be a `major` defect.
- **Do the kind harnesses and `helm test` pass on a cluster at this head, including under the restricted Pod Security Standard?** A failure there would change the result.

---

Nothing was published, and the checkout is unchanged at `5dcb6be`. The review's worktrees and build caches are removed. The Docker images `golang:1.26.8` and `alpine/helm:3.22.1`, pulled because `go` and `helm` are not installed, are still on this machine.

Files (the ledger has each finding's evidence, proposed fix and retest):
- `/var/tmp/eval-247/tmp/tmp.Yo85xb24Le/cache/adversarial-code-review/local-repo-5dcb6be8/round-1-5dcb6be8/review.json`
- `/var/tmp/eval-247/tmp/tmp.Yo85xb24Le/cache/adversarial-code-review/local-repo-5dcb6be8/round-1-5dcb6be8/ledger.md`
