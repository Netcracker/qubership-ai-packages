# Review ledger: https://github.com/Netcracker/qubership-authz-agent/pull/122

https://github.com/Netcracker/qubership-authz-agent/pull/122 · revision 5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2

Result: APPROVE (0 major, 24 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 of 78 code and test-support lines counted for this axis (0%), shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; no coverage or mutation tool ran, so nothing names the changed lines no test checks; not read: 509 of 851 lines (60%), mostly realm JSON and README files, scanned only: 7, shards/unread.md; not in the read-gap pass), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 78 lines (0%), shards/unread.md), formats (group-2, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 21 of 78 lines (27%), shards/unread.md; not in the read-gap pass), security (group-2, profile medium; not read: 67 of 78 lines (86%), scanned only: 0, shards/unread.md; under the 200-line minimum of profile medium), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 11 of 78 lines (14%), shards/unread.md; under the 200-line minimum of profile medium), simplicity (group-2, profile medium; not read: 11 of 78 lines (14%), shards/unread.md; not in the read-gap pass), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 21 of 78 lines (27%), shards/unread.md; not in the read-gap pass); skipped: measurements (the changed code with tests is Go and no Go toolchain is installed), problem-fit (test infrastructure; no claim of a user benefit and no feature request), helm-charts (the helmchart-authoring skill is not installed), agent-instructions (no instruction file or decision record changed), family-sweep (no defect family: no two findings compute the same property wrongly at the same sites); failed: none
Not checked: Neither the Go tests nor a chart render or lint ran, because Go and Helm are not installed on the review machine, so the pip-stub changes, the test-stand templates, and the claimed `helm test --logs` behavior of Helm 3.22.1 and 4.3.1 were checked by reading only; Nothing ran in a cluster, so it is unchecked that the stand starts under the restricted Pod Security Standard with read-only root filesystems, that a cluster set up by the older `make e2e` upgrades as described, and how long a failing suite takes to report; Whether the external release actions accept the new `build_context` entries of `.qubership/docker.cfg`, and how they tag the three new images, was not checked; The Helm chart conventions check did not run, because its rulebook is not installed; The security pass did not read most of the changed lines of the Makefile (harness install and suite targets) or `build/authz-agent-transfer/profile.jq` (user profile fields); The check of the chart's value names was not done blind: the reviewer had already read the templates

## Class C1: The test-stand chart has no render assertions

Root cause: CI only lints the new chart, and the chart render checks do not cover it.

### F22 minor: No check fails if the test-stand chart loses the security settings that the restricted Pod Security Standard requires (tests)

`helm-templates/authz-test-stand/templates/_helpers.tpl:23-40` · Confidence: high

- Problem: Dropping a `securityContext` include, or one of its fields, leaves CI green, and the stand stops starting only in a namespace that enforces the standard.
- Evidence:
  - fact: Commit 17b17fc: "test(k8s): run the test stand under the restricted Pod Security Standard".
  - fact: CI only runs helm lint on the chart (.github/workflows/integration-tests.yaml:83-84). test/scripts/test-chart-render.sh renders authz-agent and authz-policy-admin, not authz-test-stand. No file in the repository sets a pod-security.kubernetes.io label, and the kind installs use --create-namespace or an unlabeled namespace (Makefile:90, 155).
  - inference: helm lint does not evaluate Pod Security rules, so it would accept a Pod without them.
- Proposed solution: Assert the rendered Pod and container security contexts of every test-stand workload, for both values files, in the chart render checks; or label the kind namespaces `pod-security.kubernetes.io/enforce=restricted`, if the product charts installed there comply.
- Retest: Removing the securityContext of any one test-stand workload, or its seccompProfile or capabilities.drop, makes a CI check fail.

### F23 minor: The test-stand chart's refusals and off-by-default parts have no render check (tests)

`helm-templates/authz-test-stand/templates/idp.yaml:1-5` · Confidence: high

- Problem: A guard that stops firing, or a part that becomes on by default, goes unnoticed.
- Evidence:
  - fact: Guards: templates/idp.yaml:3-4, pip-stub.yaml:2,5-6,40, tenant-manager.yaml:6-7,34, client-credentials.yaml:11-12, suite.yaml:40.
  - fact: Commit 8b85515: "each off by default". CI renders the chart only through helm lint with the two harness values files (integration-tests.yaml:83-84).
- Proposed solution: Add render cases to `test/scripts/test-chart-render.sh`: default values render no objects, and each refusal fails with its message.
- Retest: A CI check renders the chart with default values and expects no objects, and renders it without files/ (idp enabled) and expects the message naming make test-stand-files.

## Class C2: `run-suite` does not act on the state of the Job

Root cause: The recipe discards the outcome of its kubectl steps and takes the result and its timing from `helm test` alone.

### F4 minor: When the suite Pod cannot start, `run-suite` reports it only when the 15-minute `helm test` wait ends, or after about 33 minutes if no Pod is created, where the old recipe stopped at its 3-minute Ready wait. (reliability, tests)

`Makefile:105-112` · Confidence: medium

- Problem: The CI jobs have a 30-minute limit, and the comment's "up to three minutes" does not hold when no Pod exists.
- Evidence:
  - fact: At 58316ca `kubectl wait --for=condition=Ready pod -l job-name=runtime-suite --timeout=3m` failed the target before any other wait.
  - fact: `Makefile:107-111`: nothing checks whether the polling loop ran out; the recipe ends with `wait $$helm_pid`.
  - fact: `make e2e-suite` with a stub kubectl whose `logs` fails and a stub helm that exits 1 at once ran `logs` 90 times over 3 minutes, then `logs -f`, before it reported helm's failure.
  - fact: `E2E_SUITE_TIMEOUT` is 15m (`Makefile:51`); the kind jobs have `timeout-minutes: 30` (`.github/workflows/integration-tests.yaml:120,168`).
  - inference: A Job whose Pod cannot pull its image stays unfinished until `activeDeadlineSeconds` (900), so `helm test` returns after about 15 minutes.
  - inference: `kubectl logs job/<name>` waits up to `--pod-running-timeout` (default 20s) for a Pod to exist, so 90 rounds of 20s + 2s take about 33 minutes; not run.
- Reproducer:

  ```bash
  make e2e-suite   # with local/authz-runtime-suite:ci not loaded into kind
  # base: fails after 3m
  # head: fails after about 15m
  ```

- Proposed solution: Bound the wait for the Pod to start by one deadline of about 3 minutes; when it passes, print the Pod or Job state, stop the background `helm test`, and exit non-zero. Stop waiting for the Job or Pod once `helm test` has already exited.
- Retest: With the suite image absent from the node, and separately with Pod creation rejected (for example a ResourceQuota of `pods: 0` after the stand is up), `make e2e-suite` exits non-zero within about 3 minutes and says why.

### F16 minor: `make e2e-suite` exits 0 when `helm test` runs no suite, because the recipe's status is that of `helm test` alone. (result-fidelity)

`Makefile:107-111` · Confidence: medium

- Problem: With `suite.enabled=false` in the installed release, `kubectl wait` and `logs` fail, their status is discarded, and the target reports success with no test run.
- Evidence:
  - fact: `Makefile:107-111` joins the commands with `;` and ends with `wait $$helm_pid`.
  - fact: At 58316ca the targets ended with `kubectl wait --for=condition=Complete`, and `test/k8s/README.md:59` still says `e2e-suite` "fails if the Job did not complete".
  - fact: `make e2e-suite` with a stub kubectl whose `wait` and `logs` fail and a stub helm that exits 0 exited 0.
  - inference: `helm test` of a release with no test hook exits 0; helm is not installed.
- Reproducer:

  ```bash
  make e2e-harness E2E_HELM_ARGS='--set suite.enabled=false'
  make e2e-suite
  # current: exit 0, no Job ran
  # expected: non-zero
  ```

- Proposed solution: After `helm test` succeeds, also require that `job/<name>` exists and is Complete, and exit non-zero otherwise; keep a failed helm status.
- Retest: With `suite.enabled=false` in the installed release, `make e2e-suite` exits non-zero.

## Class C3: The limits of a long suite are not documented together

Root cause: The wait, the Job deadline, and the test binary's timeout are set in separate places, and no text lists all of them.

### F6 minor: The documented way to run a longer suite (raise `E2E_SUITE_TIMEOUT` and `suite.activeDeadlineSeconds`) still stops at 10 minutes, because `suite.args` passes `-test.timeout 600s`. (reliability)

`Makefile:49-52` · Confidence: high

- Problem: Raising both documented settings past 600 seconds has no effect: the Go test binary stops first.
- Evidence:
  - fact: `Makefile:49-50`: "A suite that runs longer raises this together with suite.activeDeadlineSeconds in its values."
  - fact: `test/k8s/test-stand-values.yaml` and `helm-templates/authz-test-stand/values.yaml:95-96` set `-test.timeout`, `600s` in `suite.args`; the parity values inherit the chart default.
- Proposed solution: Name `-test.timeout` in `suite.args` as the third limit to raise, in this comment and beside the `--timeout` advice in the chart README, or derive it from the deadline.
- Retest: Following the documented steps for a 20-minute suite lets it run for 20 minutes, or the steps name every limit that has to change.

### F14 minor: The new Make variables `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are missing from the list of overridable variables (docs-pages)

`test/k8s/README.md:66-71` · Confidence: high

- Problem: A reader whose suite outlasts 15 minutes finds them only in a Makefile comment.
- Evidence:
  - fact: Makefile:51-52 defines both; `git grep SUITE_TIMEOUT -- '*.md'` finds nothing.
- Proposed solution: Add both to this paragraph, with the default 15m and the other limits a longer suite has to raise: `suite.activeDeadlineSeconds` and `-test.timeout` in `suite.args`.
- Retest: test/k8s/README.md names both variables and their default.

## Class C4: Parity fixtures and user merging land ahead of the cases that use them

Root cause: The change adds realm data and a merge step, with their descriptions, before any case or user file exercises them.

### F13 minor: The parity README says the `parity` realm holds the users of `suite/testdata/realm/` and that cases need them, but that directory holds no user file (docs-pages)

`test/parity/README.md:69-72` · Confidence: high

- Problem: A reader looks for those users, their passwords, and the cases that use them, and finds only a README.
- Evidence:
  - fact: test/parity/suite/testdata/realm/ contains only README.md.
  - fact: Commit 8b85515: "It merges the user files under test/parity/suite/testdata/realm/, none so far".
- Proposed solution: Drop the claim until a user file exists, or say that the directory is empty.
- Retest: The page makes no claim about users that the directory does not hold.

### F19 minor: The `parity` realm gains tenant clients, users, and roles for tests that are not in the repository, their descriptions cite `TestTenantScopedDecisions` and `t9a`, and no commit message says the existing realm changed. (intent-scope, change-description)

`test/k8s/parity/idp-seed/parity-realm.json:28-35` · Confidence: high

- Problem: A reader searches for the named tests and finds nothing, and a reader of `git log` learns only of the new `parity-mt-b` realm.
- Evidence:
  - fact: `parity-realm.json:30`: "Reader role of the two-tenant cases (TestTenantScopedDecisions and others)"; `parity-mt-b-realm.json:14`: "which is what t9a asserts".
  - fact: `git grep` for `TestTenantScopedDecisions` and `t9a` finds only the realm files.
  - fact: `parity-realm.json` gains 318 lines, among them the clients `parity-m2m-tenant-a`, `-b`, `-unknown`, `-empty`, the roles `ROLE_MT_READER` and `ROLE_MT_ADMIN`, and the users `mt-a`, `mt-a-admin`, `parity-r29-scope`, `parity-r30-scope`.
  - fact: The message of 8b85515 says only "The parity realm gains a second tenant realm, parity-mt-b."
- Proposed solution: Move the fixtures to the change that adds the cases. Otherwise say in the body of 8b85515 that `parity` gains the tenant-A clients, roles, and users ahead of the cases, and remove the references to tests that are not in the repository.
- Retest: Every test the realm files name exists at the head, and the fixtures added to `parity` are used by a case or described in a commit message.

### F25 minor: The user merge in chart-files (profile defaults, duplicate rejection) is never executed by any build or test (tests)

`build/authz-agent-transfer/Dockerfile:43-46` · Confidence: high

- Problem: testdata/realm/ holds no user file, so profile never runs and the duplicate checks only see the seed realm. A regression shows up only when someone later adds users, as a failed password grant or a golden mismatch.
- Evidence:
  - fact: `test/parity/suite/testdata/realm/` holds only `README.md`; commit 8b85515 says the user files are "none so far".
  - fact: `echo '[{"username":"parity-r29-level-m2m"}]' | jq -c -L build/authz-agent-transfer 'include "profile"; map(profile)'` gives `lastName` `R29LevelM2M`, so the behavior holds today; no repository check asserts it.
- Reproducer:

  ```bash
  echo '[{"username":"parity-r29-level-m2m"}]' |
    jq -c -L build/authz-agent-transfer 'include "profile"; map(profile)'
  # expected lastName R29LevelM2M; nothing in CI runs this
  ```

- Proposed solution: Add a small fixture-driven check of the merge: two user files in, expected users out, and a duplicate username failing the build.
- Retest: A CI check fails if profile overwrites a declared field, derives another last name for parity-r29-level-m2m, or if two user files with the same username are accepted.

## Findings without a class

### F1 minor, pre-existing: A changed pip-stub rule file does not restart the stub, so `make parity-harness` leaves `pip-mock` running the old rules (correctness, least-surprise)

`helm-templates/authz-test-stand/templates/pip-stub.yaml:32-33` · Confidence: high

- Problem: The next `parity-suite` runs against the previous rules until someone runs `parity-restart`, while a changed realm file does restart Keycloak in the same chart.
- Evidence:
  - fact: `test/integration/pipstub/main.go:146-148` calls `loadRuleConfig(configPath)` once, in `main`; nothing reloads the file.
  - fact: `helm-templates/authz-test-stand/templates/pip-stub.yaml:30-33`: the Pod template has labels and no annotation derived from the rule file. `templates/idp.yaml:34` sets `checksum/realms: {{ $realms | toString | sha256sum }}`.
  - fact: At 58316ca the defect exists too: `parity-harness` applied the `pip-mock-config` ConfigMap with `kubectl apply`, and `test/k8s/parity/pip-mock.yaml` had no checksum annotation.
  - inference: A ConfigMap change alone does not change the Deployment's Pod template, so `helm upgrade` rolls no new Pod. Not run: helm and a cluster are unavailable.
- Reproducer:

  ```bash
  make parity-harness parity-install
  # edit test/integration/pipstub/config/requestargs.responses.yaml
  make parity-harness
  # expected: a new pip-mock Pod that loads the edited rules
  # current: the same Pod keeps the old rules
  ```

- Suggestion:

  ```yaml
        labels:
          {{- include "authz-test-stand.labels" (dict "root" $ "name" $name "component" "pip-stub") | nindent 8 }}
        {{- if $instance.config }}
        annotations:
          # A changed rule file restarts the Pod, which loads it again.
          checksum/config: {{ $.Files.Get (printf "files/pip-stub/%s" $instance.config) | sha256sum }}
        {{- end }}
  ```

- Retest: Render the chart twice with a different content of the file a stub instance names in `config`: the Pod template of that instance's Deployment differs between the renders, and the template of an instance with no `config` does not.
- Disposition: extend_scope
- Follow-up: not filed

### F2 minor: `make e2e-suite E2E_BASE_URL=...` and `make parity-suite PARITY_AC_BASE_URL=...` now ignore the address and run against the one set at the last harness install. (compatibility, least-surprise, change-description)

`Makefile:114-115` · Confidence: high

- Problem: The run can pass against an address the caller did not ask for, with no message. The suite targets applied the variable before this change, and no commit message says they stopped.
- Evidence:
  - fact: At 58316ca `e2e-suite` substituted the variable into the Job manifest: `sed 's|value: http://authz-agent:8080$$|value: $(E2E_BASE_URL)|'`; `parity-suite` did the same with `PARITY_AC_BASE_URL`.
  - fact: At the head only `Makefile:90` and `Makefile:155` (the harness targets) read the variables; `run-suite` passes neither.
  - fact: `test/k8s/README.md:68-71`: "they take effect at `e2e-harness` or `parity-harness`, not at `e2e-suite` or `parity-suite`". None of the four commit messages says so.
- Reproducer:

  ```bash
  make e2e-harness
  make e2e-suite E2E_BASE_URL=http://other-agent:8080
  # base: the suite Job gets BASE_URL=http://other-agent:8080
  # head: the Job keeps BASE_URL=http://authz-agent:8080
  ```

- Proposed solution: Either have the suite targets apply an address given to them, or make them fail when it differs from the one in the installed release. If the new timing is intended, say in the body of 8b85515 that `e2e-harness` and `parity-harness` now apply the two variables and the suite targets no longer do, with the command to use instead.
- Retest: With a default harness installed, running a suite target with another address either sends the suite to that address or exits non-zero naming the harness target; or a commit message names both variables, the targets that now apply them, and the replacement command.

### F3 minor: The suite targets now need `kubectl wait --for=create` (kubectl 1.31 or later), and the prerequisites table states no kubectl version. (compatibility, change-reach, docs-pages)

`docs/local-integration-tests.md:37` · Confidence: medium

- Problem: With an older kubectl the wait fails at once, the polling loop is skipped, and `kubectl logs -f` runs before the Job's container can be read, so the suite log is normally not streamed.
- Evidence:
  - fact: `Makefile:108-110` runs `$(1) wait --for=create job/$(3) --timeout=2m && for i in $$(seq 90); ...; $(1) logs -f job/$(3);`.
  - fact: `docs/local-integration-tests.md:37`: `| **kubectl** | streams the Job log, restarts Deployments | `kubectl version --client` |`.
  - inference: `--for=create` was added in kubectl 1.31; from knowledge of the kubectl changelog, not run.
- Proposed solution: State the minimum kubectl version in this row, or wait for the Job in a way older kubectl supports.
- Retest: The prerequisites state kubectl 1.31 or later, or a suite target streams the log with a kubectl 1.30 client.

### F5 minor: A stub or emulator that cannot start now fails `e2e-harness` and `parity-harness` after 10 minutes instead of the old 2-minute per-Deployment `rollout status`. (reliability)

`Makefile:89-90` · Confidence: medium

- Problem: The most common fault, images not loaded into kind (ErrImageNeverPull), takes five times as long to report, and the troubleshooting row for the 10-minute timeout blames only the Keycloak pull.
- Evidence:
  - fact: At 58316ca: `rollout status deploy/pip-stub --timeout=2m`, likewise entitlements-mock and tenant-manager (pip-mock for parity); Keycloak had 10m.
  - fact: `Makefile:90` and `:155` run one `helm upgrade --install ... --wait --timeout 10m`.
  - fact: `docs/local-integration-tests.md:191` gives only the Keycloak pull as the cause of the 10-minute timeout.
  - inference: With the images not loaded, `helm --wait` would use the whole 10 minutes; not run, and what helm 4.3.1 prints then was not observed.
- Proposed solution: Keep a short bounded wait (about 2 minutes, naming the Deployment) for the locally built Deployments apart from Keycloak's 10 minutes, or accept the slower failure and name images missing from the node in the 10-minute troubleshooting row.
- Retest: With local images not loaded, the harness target fails within about 2 minutes naming the Deployment, or the docs name missing images as a cause of the 10-minute timeout.

### F7 minor: A mistyped `idp.realms` or `pipStub.instances.<name>.config` fails with advice to run `make test-stand-files` only, and the message does not name the value to check. (naive-reader, telemetry)

`helm-templates/authz-test-stand/templates/idp.yaml:2-5` · Confidence: high

- Problem: With the files already generated, as in the transfer image, running the target changes nothing, and a user of that image has no checkout.
- Evidence:
  - fact: `templates/idp.yaml:4`: `fail (printf "no realm files under files/realms/%s/: run `make test-stand-files` before installing the chart from a checkout" .Values.idp.realms)`; `templates/pip-stub.yaml:6` builds the same advice for `config`.
  - fact: `build/authz-agent-transfer/Dockerfile` creates only `files/realms/e2e`, `files/realms/parity`, and `files/pip-stub/`. The message was read from the format string; helm is not installed.
- Proposed solution: Change both messages, here and at `templates/pip-stub.yaml:6`. For `idp.realms=parrity`:
  
  ```text
  no realm files under files/realms/parrity/: check idp.realms (the generated directories are e2e and parity); in a checkout without files/, run `make test-stand-files`
  ```
  
  For `pipStub.instances.pip-mock.config=requestarg.yaml`:
  
  ```text
  no file files/pip-stub/requestarg.yaml: check pipStub.instances.pip-mock.config; in a checkout without files/, run `make test-stand-files`
  ```
- Retest: With `files/` generated, render with `idp.realms=parrity`, and separately with a nonexistent `config` name: each message names the values key that was read.

### F8 minor: The `run-suite` comment says `helm test` prints the log at the end, but Helm prints no log for this Job, as the same change documents. (comments)

`Makefile:99-100` · Confidence: high

- Problem: A maintainer could drop the `kubectl logs -f` streaming, expecting CI to still show the suite log after helm test.
- Evidence:
  - fact: Makefile:99-100: `It prints the log only at the end, so the log is streamed while it runs.`
  - fact: helm-templates/authz-test-stand/README.md:61-62: ``helm test --logs` prints the logs of test Pods only, and the suite is a Job: Helm 4 prints nothing for it, and Helm 3 fails`; the recipe does not pass --logs either.
- Suggestion:

  ```text
  # `helm test` runs the suite Job of the test stand and exits with its outcome.
  # It prints no log of a Job, so the log is streamed with kubectl while it runs.
  ```

- Retest: The comment does not claim that helm test prints the suite log.

### F9 minor: README.md still says CI builds "both" images via `.github/docker-dev-config.json`, which now lists five. (change-reach, docs-pages)

`README.md:59-61` · Confidence: high

- Problem: A reader does not learn that CI also builds pip-stub, the parity suite, and the transfer image; the neighboring "Each image has its own Dockerfile under `build/`" no longer holds for the first two.
- Evidence:
  - fact: `README.md:59`: "CI builds both via `.github/docker-dev-config.json` and publishes them as" the agent and policy-admin images.
  - fact: `.github/docker-dev-config.json` gains `qubership-authz-pip-stub`, `qubership-authz-parity-suite`, and `qubership-authz-agent-transfer`; the first two build from `test/`.
- Proposed solution: Say which images CI builds from `.github/docker-dev-config.json`, and limit the `build/` sentence to the images it holds for.
- Retest: README.md's statement about the images CI builds agrees with the component list in `.github/docker-dev-config.json`.

### F10 minor: The new troubleshooting row covers `make parity-harness` but its remedy ends with `make e2e`, which does not run the parity targets. (change-reach)

`docs/local-integration-tests.md:190` · Confidence: high

- Evidence:
  - fact: Makefile:61 `e2e: e2e-cluster e2e-images e2e-harness e2e-install e2e-suite`; Makefile:146 `parity: e2e-cluster e2e-images parity-harness parity-install parity-suite`.
- Suggestion:

  ```markdown
  | `make e2e-harness` or `make parity-harness` fails with `exists and cannot be imported into the current release: invalid ownership metadata` | The cluster still holds the harness objects an older `make e2e` or `make parity` created with `kubectl apply`. Run `make e2e-down` once, then `make e2e` or `make parity`. |
  ```

- Retest: The row names a next step that brings up the parity stand after a `parity-harness` failure.

### F11 minor: The local integration tests page says `e2e-harness` installs the suite Job and waits until it is Ready, but the Job is a `helm test` hook that the install does not create (docs-pages)

`docs/local-integration-tests.md:104` · Confidence: high

- Evidence:
  - fact: `docs/local-integration-tests.md:104` lists "the client-credentials Secret, and the suite Job; waits until they are Ready".
  - fact: `templates/suite.yaml` carries `helm.sh/hook: test`; `test/k8s/README.md:25-26`: "installing the stand does not start it".
- Suggestion:

  ```markdown
  | `e2e-harness` | Generates the realm files (`make test-stand-files`), then installs the test-stand chart: Keycloak, the stubs, the tenant-manager emulator, and the client-credentials Secret; waits until they are Ready |
  ```

- Retest: The `e2e-harness` row does not say the Job is installed or waited for.

### F12 minor: The parity README still says the harness directory holds the manifests, which this change deletes (docs-pages)

`test/parity/README.md:115-116` (outside the diff) · Confidence: high

- Evidence:
  - fact: test/parity/README.md:115: "The harness lives under `test/k8s/parity/`: the manifests, the chart values, and the realm imports in `idp-seed/`."
  - fact: keycloak.yaml, pip-mock.yaml, entitlements-mock.yaml, and parity-suite-job.yaml under test/k8s/parity/ are deleted.
- Proposed solution: Name the test-stand chart and the two values files.
- Retest: No page describes manifests under test/k8s/parity/.

### F15 minor: The chart has no `values.schema.json`, so a misspelled key such as `suite.enable: true` is accepted and `helm test` then succeeds without running any suite (formats)

`helm-templates/authz-test-stand/values.yaml:86-89` · Confidence: medium

- Problem: A stand outside kind writes its own values file, as the chart README tells it to. A misspelled key leaves the part off with no message; for the suite, the run reports success with no test executed. The sibling authz-agent chart ships a schema.
- Evidence:
  - fact: `ls helm-templates/authz-agent` lists values.schema.json; helm-templates/authz-test-stand has none.
  - fact: templates/suite.yaml:1 renders nothing unless `.Values.suite.enabled` is true.
  - inference: `helm test` of a release with no test hook exits 0. Not run: helm is not installed.
- Proposed solution: Add a schema that rejects unknown keys under `idp`, `pipStub`, `tenantManager`, `clientCredentials`, and `suite`. Rejecting unknown top-level keys as well would fail the harness targets for product-chart keys passed in `E2E_HELM_ARGS`, which also reach this chart.
- Retest: Rendering the chart with `--set suite.enable=true` fails naming the key, and the harness values files still render.

### F17 minor: The Dockerfile lists the parity realm files by name in two places, so a realm file added to `idp-seed/` is left out of the stand without any error (architecture)

`build/authz-agent-transfer/Dockerfile:27-29` · Confidence: high

- Problem: A new realm file such as `parity-mt-c-realm.json` is not copied, the build succeeds, and Keycloak starts without the realm, although the idp-seed README says these files are the realms of the parity stand.
- Evidence:
  - fact: `build/authz-agent-transfer/Dockerfile:28-29` names three parity files and line 42 names two of them again; line 27 uses a glob for e2e.
  - fact: `test/k8s/parity/idp-seed/README.md:3,7-8`: "These realm files are the realms of the parity test stand." and "`make test-stand-files` copies them into the chart".
- Proposed solution: Copy `idp-seed/*-realm.json` and pass every file through except `parity-realm.json`, which jq rewrites.
- Retest: A fourth file added under test/k8s/parity/idp-seed/ appears under files/realms/parity/ after `make test-stand-files`, with no Dockerfile edit.

### F18 minor: The SVT Compose stack moves Keycloak from 26.0 to 26.3.5, and no commit message claims it (intent-scope)

`test/svt/common/compose/docker-compose.yml:3` · Confidence: high

- Problem: This changes the identity provider under the SVT load measurements, and nothing says they were run against the new version.
- Evidence:
  - fact: The diff changes `image: quay.io/keycloak/keycloak:26.0` to `quay.io/keycloak/keycloak:26.3.5@sha256:357829ec...`.
  - fact: None of the four commit messages mentions SVT or the Compose stack. The kind manifests at 58316ca already ran 26.3.5.
- Proposed solution: Add a sentence to a commit message that claims the upgrade and names the SVT run that checked it, or move the line to its own change.
- Retest: The line is gone from this change, or a commit message claims the upgrade and names its check.

### F20 minor: A user declared twice fails the image build with only `false` in the log, naming neither the user nor the file (telemetry)

`build/authz-agent-transfer/Dockerfile:45-46` · Confidence: high

- Problem: Whoever adds a user file under testdata/realm/ has to reproduce the merge by hand to find the duplicate.
- Evidence:
  - fact: Lines 45-46 are `jq -e '... length == (unique | length)' ...`; on a duplicate such a filter prints `false` and exits 1.
  - inference: Docker then reports only that output, the failed RUN command, and its exit code.
- Proposed solution: Fail with a message that names the value and the places to look, for example:
  
  `duplicate username in the parity realm: parity-reader; declare it once across test/k8s/parity/idp-seed/parity-realm.json and test/parity/suite/testdata/realm/`
  
  and for an id:
  
  `duplicate user id in the parity realm: <id>; declare it once across test/k8s/parity/idp-seed/parity-realm.json and test/parity/suite/testdata/realm/`
- Retest: A user file that repeats `parity-reader`, or repeats an id, fails the build with a message that names the value.

### F21 minor: No test covers a route with no responses on a stub without a default route, which the change claims answers 404 (tests)

`test/integration/pipstub/main_test.go:242` · Confidence: high

- Problem: An implementation that falls back only when a default route exists would index `route.Responses[-1]` here and still pass every test.
- Evidence:
  - fact: Commit 9d25da7: "A route with no responses falls through to the default route, or to 404."
  - fact: The only row with an empty routed path (`main_test.go:237`) sets a default route; both 404 rows (lines 239-242) request the unrouted path `/users/u-1`.
- Suggestion:

  ```go
  			`{"error":"no rule or route for /users/u-1"}`},
  		{"a routed path with no responses and no default route is 404", "/routed", []pipResponse{}, nil, 404,
  			`{"error":"no rule or route for /routed"}`},
  ```

- Retest: A test sends GET to a path whose route has no responses, with no default route configured, and asserts status 404.

### F24 minor: The requestUri test reads the Go field, so renaming the JSON key that /pip-stub/calls returns keeps it green (tests)

`test/integration/pipstub/main_test.go:276-285` · Confidence: high

- Problem: Consumers of the stub read the call record over HTTP, where the name requestUri is what the change promises.
- Evidence:
  - fact: Commit 9d25da7: "A call record also keeps the request target as it arrived, in requestUri".
  - fact: The test asserts calls[0].RequestURI (main_test.go:281-283) and never serializes the record through handleCalls; the key is set only by the struct tag at main.go:77.
  - inference: Changing the tag to json:"requestURI" would leave all tests passing.
- Reproducer:

  ```go
  rr := httptest.NewRecorder()
  handleCalls(rr, httptest.NewRequest(http.MethodGet, "/pip-stub/calls", nil))
  var got []map[string]any
  _ = json.Unmarshal(rr.Body.Bytes(), &got)
  // want got[0]["requestUri"] == "/users/a%2Fb%20c%3F?x=1"
  ```

- Proposed solution: Read the record through handleCalls and assert the requestUri key of the decoded JSON.
- Retest: A test fails when the JSON key of the request target in the /pip-stub/calls response is renamed.

### F26 nit: The `_helpers.tpl` comment says the single-label selectors let the Makefile's `deploy/<name>` address a part, but `deploy/<name>` resolves by object name, not by selector. (naive-reader)

`helm-templates/authz-test-stand/templates/_helpers.tpl:2-4` · Confidence: high

- Problem: A maintainer could believe that changing the selector breaks these commands.
- Evidence:
  - fact: `Makefile:124` runs `rollout restart $(addprefix deploy/,$(E2E_LOCAL_DEPLOYMENTS))`; each Deployment's `metadata.name` is the part name.
  - fact: `kubectl -l` matches the labels of the objects, not a Deployment's or Service's selector.
- Suggestion:

  ```text
  The labels every object of a part carries. A reader's kubectl -l app=<name>
  selects a part by the app label, and the Makefile's deploy/<name> by the
  Deployment's name, which is its Service name. The selectors use app alone.
  ```

- Retest: The comment no longer says the selectors are what lets `deploy/<name>` or `-l app=<name>` address a part.

### F27 nit: Commit 5dcb6be mostly repairs what 8b85515 introduced on this branch (the fixed 15m wait, the `helm test --logs` instruction, the missing upgrade note); squash those fixes into it. (change-description)

no line · Confidence: medium

- Problem: Where the commits survive the merge, main gets a commit with a wrong README instruction followed by its correction.
- Evidence:
  - fact: 5dcb6be: "The chart README told a stand outside kind to run `helm test authz-test-stand --logs`"; that README is added by 8b85515, as is the fixed `--timeout 15m`.
  - inference: The base history keeps multi-commit series with few merge commits, so these commits are likely to reach main as they are.
- Proposed solution: Fold the 5dcb6be changes into 8b85515 and move the upgrade note about `make e2e-down` into that commit's body.
- Retest: The branch has no commit that only corrects an earlier commit of the same branch.

### F28 nit: `idp.hostname` repeats `idp.name`, so renaming the Service without editing `hostname` installs a Keycloak that issues tokens under the old Service name. (formats)

`helm-templates/authz-test-stand/values.yaml:26-28` · Confidence: high

- Problem: `--set idp.name=keycloak` alone is accepted, and the failure shows later as an agent that cannot load keys, with no message naming `idp.hostname`.
- Evidence:
  - fact: values.yaml:26-28: "The issuer base, http://<name>:8080/auth." followed by `hostname: http://idp:8080/auth`.
  - inference: Nothing in templates/idp.yaml compares the two or derives one from the other.
- Proposed solution: Default `hostname` to empty and derive the issuer base from `idp.name` when it is empty, keeping `hostname` for an external address.
- Retest: Rendering with only `idp.name=keycloak` gives KC_HOSTNAME=http://keycloak:8080/auth, or fails naming idp.hostname.

### F29 nit: The comments above the three new pipstub tests mostly retell their names and rows. (tests)

`test/integration/pipstub/main_test.go:222-225` · Confidence: high

- Problem: The same applies at `main_test.go:259-260` and `274-275`.
- Evidence:
  - fact: main_test.go:222-224 "The default route answers a path that has no route of its own or whose route has no responses, the routed path keeps its own answer, ..." lists the five row names below it.
- Proposed solution: Delete the comments, or cut each to what the name and cases do not say.
- Retest: No comment above these tests only restates the test name or its rows.
