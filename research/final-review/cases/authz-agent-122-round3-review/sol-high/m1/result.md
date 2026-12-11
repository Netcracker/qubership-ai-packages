Reviewed `5dcb6be836474aeecf2c90c9d50541ad6b1bd2f2..f3b64e0`. Two findings need particular attention. The suite startup loop can outlast the 30-minute CI job, and the realm merge can succeed after failing to read a user file.

| Review comment | Result |
| --- | --- |
| Helm 4.3.0 boundary | Addressed. The chart README distinguishes Helm 4.3+ from Helm 3 and 4.0–4.2. |
| Suite timeout overrides | Partly addressed. Both pages name the variables and defaults. The long-run example omits the Go test timeout. |
| Recovery from Helm ownership conflicts | Partly addressed. The guide names both recovery targets. It leaves the reader to match each target to the failed harness. |
| kubectl before 1.31 | Addressed in the recipe. Both suite targets dropped `wait --for=create`. Older-client coverage is still missing. |
| Suite Pod that never starts | Partly addressed. The missing-image path now prints the Pod listing and stops Helm when probes return promptly. Slow probes can defeat the deadline. |
| Realm ordering and filenames with spaces | Addressed by sorting NUL-delimited paths. The new pipeline can hide read failures. |
| Product Helm overrides reaching the stand | Addressed. Dry runs confirmed separate arguments for both harnesses and their product installs. |
| SVT Keycloak version | The commit explains and restores `26.0`. Compose resolves that image. An SVT run is still missing. |
| Five-component build configuration | Addressed in the two reported sentences. The root README’s preceding Dockerfile location still needs narrowing. |

## 1. Comments consistent with the code and with each other

- **Substantive — Helm log attribution.** The comment says `helm test` prints the log at the end, although the recipe invokes it without `--logs` and streams the Job log through kubectl. Replace the sentence with “`kubectl logs -f` streams the suite Job’s log while Helm waits for its outcome.” English developer style §4, “Give the action to the component that performs it.” [Makefile](Makefile:103)
- **Substantive — Dockerfile locations.** “Each image has its own Dockerfile under `build/`” now leads into a paragraph that describes five images. The PIP stub and parity suite Dockerfiles live under `test/`. Scope the opening sentence to the two service images shown in the build commands. [README.md](README.md:51) · [Docker build configuration](.github/docker-dev-config.json:14)

No coined terms surfaced in the changed comments or identifiers. The chart README’s Helm version explanation matches the supplied release behavior, and both checked-in manifests list five image components.

## 2. Claimed cases covered

| Claimed case or command | Named coverage and gap |
| --- | --- |
| `helm test authz-test-stand --logs` for a Job hook | **None for that command.** The base commit records Helm 3.22.1 returning `unable to get pod logs` and Helm 4.3.1 skipping the Job log. The task gives the same error for 4.0–4.2 and identifies 4.3.0 as the boundary. The current jobs use Helm 4.3.1 without `--logs`. |
| `helm test authz-test-stand --timeout 15m`, then `kubectl logs job/parity-suite` | `kind-parity` invokes Helm with that timeout and probes and follows a Job log on kind. **None for the exact transfer-image procedure**, including the `docker create`, `docker cp`, `docker rm`, and published-chart `helm upgrade --install` commands it depends on. The Helm hook is a Job and `kubectl logs job/...` resolves its Pod. The exact procedure still needs a run on the published configuration. |
| `make e2e-suite` and `make parity-suite` stream logs and report the Job outcome | `kind-e2e` runs `TestRuntimeSuite` and `kind-parity` runs `TestParitySuite` through those targets. **None** for the pre-1.31 compatibility claim, an image missing after `kind load`, or the claimed three-minute failure with the Job-specific message and Pod listing. |
| `make e2e-harness`, `make parity-harness`, and the corresponding product installs route Helm overrides | Both kind jobs run the default commands. **None** for product `TAG=x` and `IMAGE_PULL_POLICY=Always` alongside a separate stand override. Local dry runs established argument routing, and a Helm render established that the stand accepts its own tag and pull policy. |
| `make parity-suite PARITY_SUITE_TIMEOUT=5h30m` and the matching E2E override | **None** for an extended suite run. A dry run passed `5h30m` to Helm, and a parity render with `suite.activeDeadlineSeconds=19800` still passed `-test.timeout 600s` to the suite. See item 3. |
| `make e2e-down` followed by `make e2e` or `make parity` after `exists and cannot be imported into the current release: invalid ownership metadata` | **None** for either recovery sequence. The kind jobs run the constituent install and suite steps on fresh clusters. The remedy depends on removing the old cluster that holds the `kubectl apply` objects, then rebuilding the matching harness and namespace. |
| `make test-stand-files`, its `docker build --target chart-files --output type=local,...` recipe, and the final transfer-image build | The `chart` job runs `make test-stand-files`, both harnesses depend on it, and Docker Images Release builds the transfer image. The checkout has zero extra realm JSON files. **None** for reordered discovery, a spaced filename, identical generated bytes and `checksum/realms`, or an unreadable input. |
| Docker 23.0 with BuildKit, Helm 3.14+, and a compatible kubectl and kind | **None** at the documented floors. `docker info`, `kind version`, `kubectl version --client`, and `helm version` identify tools. The local-output build requires an active BuildKit builder, and the chart commands require a real hook Job to exercise the Helm and kubectl behavior. CI pins Helm 4.3.1. |
| SVT on Keycloak `26.0` | `SVT load test` can exercise the Compose stack through `test/svt/scripts/up` and a JMeter cell. **None recorded for this change.** `docker-compose config --images` resolved `26.0`, which establishes the configuration selection. |
| Five build components | `.github/docker-dev-config.json` and `.qubership/docker.cfg` each list the two services, PIP stub, parity suite, and transfer image. The release workflow reads `.qubership/docker.cfg`. |

- **Substantive — Harness and compatibility coverage.** Add named checks for the suite and override gaps in the table. Record the documented transfer-image procedure and the inherited-state recovery on the configurations they act on. Verify the minimum tool combination with the actual build and hook commands. Test-authoring §§3–4 and docs-page-authoring §6. [Makefile](Makefile:92) · [Prerequisites](docs/local-integration-tests.md:35) · [Transfer-image procedure](helm-templates/authz-test-stand/README.md:39)
- **Substantive — Realm merge coverage.** Add a build-level check that varies discovery order, includes a filename with a space, and compares the generated realm bytes and rendered checksum. Keep the empty directory as a control. Local jq checks confirmed stable bytes for the two input orders and preserved the base realm on empty input. The pinned Alpine stage and rendered checksum still need verification. Test-authoring §§3–4. [Dockerfile](build/authz-agent-transfer/Dockerfile:43)
- **Substantive — SVT verification.** Record a smoke cell using the restored image, from realm import and token acquisition through a successful request. The kind jobs use a separate Keycloak image. Test-authoring §3 and change-description-authoring §2, “Verification.” [SVT Compose](test/svt/common/compose/docker-compose.yml:3) · [SVT workflow](.github/workflows/svt-load-test.yaml:94)

The commit message and task statement account for the intentional changes. The PR title, description, and merge base were unavailable, so the review covers the supplied commit range.

## 3. Boundaries, partitions, and the negative control

- **Substantive — The startup deadline counts attempts instead of elapsed time.** Before the chart migration, `ErrImageNeverPull` reached the three-minute Pod Ready timeout. The immediate base waited about 15 minutes for Helm after the log attempt failed. In the new recipe, 90 prompt failures produced the claimed message and Pod listing at **180 simulated seconds**. With a Job present and no matching Pod, kubectl 1.33.9 allows 20 seconds for each Pod lookup. The same recipe reached the diagnostic at **1,980 simulated seconds** with 20-second probes. The immediate base could also exceed 30 minutes on that fault, since it used the same 90 probes and then attempted `logs -f`. A stalled API request has no per-request timeout in either recipe, and the new diagnostic `get pods` runs before Helm is stopped. A log error such as `Forbidden` can also produce the startup message for a running Pod. Bound the startup phase by elapsed time, including the last probe and cleanup. Record elapsed time and diagnostics for a missing image, a Job with no Pod, and a stalled or denied request. Keep a readable, normally starting Job as the control on both targets. Test-authoring §§3–4. [Makefile](Makefile:110)
- **Substantive — Three limits can fire before the advertised suite timeout.** The test binaries have a **600s** runtime limit, the chart Job has a **900s** active deadline, and Helm defaults to **15m per operation**. Both kind jobs have **30m from job start**, with cluster creation, image builds, and installs consuming that budget before the suite starts. At defaults, the Go timer fires first for a normally started test, while the equal Job and Helm deadlines leave no margin to report the Job’s terminal status. Raising either Helm override just past 15m leaves the Job deadline in place. Raising the Job deadline too leaves the 600s binary limit in place. In CI, even `30m1s` exceeds the full job budget. Derive the related limits from a shared duration with reporting and setup margins, or make the independently enforced limits explicit and verify what users see as each takes effect. Fix the `5h30m` example to cover the binary timeout. Test-authoring §4, “A limit set elsewhere on the same work.” [Suite arguments and deadline](helm-templates/authz-test-stand/values.yaml:92) · [CI limits](.github/workflows/integration-tests.yaml:120) · [Timeout example](docs/local-integration-tests.md:196)
- **Substantive — A user file can disappear from a successful build.** The shell returns the status of the final jq command. If `cat` fails before emitting a JSON value, jq can accept the remaining input, and the duplicate checks can pass on the incomplete realm. A local probe printed a missing-file error and returned pipeline status `0`. The base passed that file directly to jq, which fails when it cannot read it. Propagate every pipeline stage’s failure and check a missing or unreadable file separately from malformed JSON, duplicate usernames, and duplicate IDs. The empty directory should still succeed. Test-authoring §4. [Dockerfile](build/authz-agent-transfer/Dockerfile:43)

For override isolation, the shared keys are `TAG` and `IMAGE_PULL_POLICY`. On the base, a product tag `x` also selected stand images such as `local/pip-stub:x`, and `Always` made the stand try to pull its kind-local images. On HEAD the product settings reach only the product installs. The controls are an unset override, which preserves stand `ci`/`Never`, and a populated `TEST_STAND_HELM_ARGS`, which still changes the stand. The inherited-state control is a fresh install beside each recovery run listed in item 2.

## 3a. Level, placement, and the environment

The missing checks in item 2 belong at two levels. The Make recipes can exercise argument routing, retry timing, and exit status locally with controlled commands and a simulated clock. The pinned build stage can exercise filename handling and read failures without Kubernetes. Real kind runs are needed for version-specific hook and log behavior and for the inherited ownership conflict. CI currently covers the normal kind path on Helm 4.3.1. Local Helm 4.3.0 lint passed for the product charts and both stand profiles with generated-file consumers disabled as needed. Compose configuration rendering and `git diff --check` passed. [Chart and kind jobs](.github/workflows/integration-tests.yaml:57)

## 4. Names by content, not by position

**Substantive — “Then the three” follows a list of five parity targets.** Name `parity-harness`, `parity-install`, and `parity-suite` as the targets that `make parity` runs after cluster and image setup. [Kind README](test/k8s/README.md:62)

## 5. The failure report

None. The diff adds no test assertions or parameterized case IDs. The operational diagnostics are covered by the startup and realm-read findings in item 3.

## 6. What the writer says it verified

None. The supplied commit and review comments contain no recorded red run on the base or mutation verdict for this change. The reviewer’s dry runs, renders, and simulations establish the observations above.

## 7. Siblings of the change

- **Substantive — The recovery row leaves the target mapping implicit.** An e2e run needs `make e2e` after `make e2e-down`. A parity run needs `make parity`. State each action beside its failed harness so a reader rebuilding the parity namespace can select the right command directly. [Local integration guide](docs/local-integration-tests.md:193)
- **Substantive — The local guide says the harness starts and waits for the suite Job.** The kind README correctly says installing the stand leaves its test hook idle. Update the local guide’s target table to put Job creation under `e2e-suite`. [Local integration guide](docs/local-integration-tests.md:107)
- **Substantive — Sibling prerequisites omit the new version floors.** The parity README and the root integration instructions each give a complete-looking tool list without the Docker and Helm versions. Link both to the shared prerequisites. [Parity README](test/parity/README.md:24) · [Root README](README.md:121)

The two `run-suite` callers are `e2e-suite` and `parity-suite`, and both share the deadline defect. Both harness installs use `TEST_STAND_HELM_ARGS`, and all four product install commands retain `E2E_HELM_ARGS`. The checkout export and transfer image share the same realm-generation stage. The build-count search found no remaining two-component description.

## 8. Cases added at one site

None. Both drift-script modes returned no entries because the changed files are outside its JVM parser. Manual per-file history showed one commit in the requested range, below the three-change threshold.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Helm log attribution | Substantive | `Makefile:103` | 1 |
| Dockerfile locations | Substantive | `README.md:51` | 1 |
| Harness and compatibility coverage | Substantive | `Makefile:92`, `docs/local-integration-tests.md:35` | 2 |
| Realm merge coverage | Substantive | `build/authz-agent-transfer/Dockerfile:43` | 2 |
| SVT verification | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| Startup deadline can overrun | Substantive | `Makefile:110` | 3 |
| Suite timeout can be cut short | Substantive | `helm-templates/authz-test-stand/values.yaml:92`, `docs/local-integration-tests.md:196` | 3 |
| Realm merge masks read failures | Substantive | `build/authz-agent-transfer/Dockerfile:43` | 3 |
| Unnamed parity targets | Substantive | `test/k8s/README.md:62` | 4 |
| Implicit recovery target mapping | Substantive | `docs/local-integration-tests.md:193` | 7 |
| Harness documentation starts the Job too early | Substantive | `docs/local-integration-tests.md:107` | 7 |
| Sibling prerequisites omit version floors | Substantive | `test/parity/README.md:24`, `README.md:121` | 7 |

The working tree is clean. The JVM drift parser, missing PR metadata, unavailable external workflow source, broken local `yamllint` installation, and absence of a Kubernetes cluster and Docker daemon limited verification to the local checks described above.
