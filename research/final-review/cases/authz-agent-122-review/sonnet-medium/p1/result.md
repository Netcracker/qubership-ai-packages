# Final review of `58316ca..HEAD`

**Sources.** There was no task statement. The claimed cases come from the three commit messages: `8b85515` (test-stand chart), `9d25da7` (pip-stub default route) and `17b17fc` (restricted Pod Security Standard). No pull request title, description or merge base was handed over, so I read nothing against a pull request. I loaded the `test-authoring` and `english-developer-style` copies from the given directory but read only their opening sections, so the wording items rest on the form's own rules.

**What I ran.**
- `comment-drift.py` and `--history` printed nothing for this change (Go, YAML, Makefile, Dockerfile).
- `go test` and `go vet` on `test/integration/pipstub` pass.
- `helm lint` and `helm template` pass for both values files. I rendered from a scratch copy with the `files/` directory assembled by hand, because I had no Docker.
- I ran `profile.jq` on two sample users and it fills the fields as documented.
- Nothing ran against a cluster.

Most of this change is configuration (chart, Makefile, Dockerfile, docs). The Go stub is code, and I read it as code.

## Item 1: Comments consistent with the code and with each other

- **Default-route comments are narrower than the code.** `pipstub/main.go:30-38` says the default route "answers every request whose path has no route of its own", and the `defaultRoute` comment at `:122` says the same. The code at `:232-246` also falls through to the default route when a route exists but has no responses. A reader who configures a route with empty responses expects a 404 and gets the default answer. The request is to add "or whose route has no responses" to both comments. Substantive; the finding is indexed as F7.
- **Fixture description cites a test that does not exist.** The `ROLE_MT_READER` description in `test/k8s/parity/idp-seed/parity-realm.json:30` says "the two-tenant cases (TestTenantScopedDecisions and others)". `git grep` finds no such test. The commit message defers the cases "with the cases that use it", so the description claims a test that is not there. The request is to delete the name or add the test. Substantive (F6).
- **Terms.** The change coins no term without a definition. "Test stand" is defined in `Chart.yaml`, "transfer image" in the Dockerfile header, and "default route" in the package comment. One taste point: the same concept is called "harness" in the Makefile targets and "stand" in the chart. "Part" in `_helpers.tpl` and `values.yaml` has no definition beyond the list in the chart README. I would not request either change.
- **Narrating comments:** none. **Inline comments restating a callee:** none found. **Unexplained expressions:** `dig "ephemeral-storage" "256Mi"` in `suite.yaml` sizes the `/tmp` emptyDir from the ephemeral-storage limit. It carries no comment, but the comment above it says the root filesystem is read-only, so it can be read. Taste, not requested.
- **Dense sentences:** one. The Dockerfile comment "The user files under testdata/realm/, if any, hold no first name…" parses two ways. The request is to split it: "If there are user files, they declare no first name, last name, or email." Substantive but minor (F8).

## Item 2: Claimed cases covered

| Claimed case | Test | Status |
| --- | --- | --- |
| An unrouted path gets the default answer | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` | covered |
| A routed path keeps its own answer | `…/a routed path keeps its own answer` | covered |
| A route with no responses falls through to the default route | `…/a routed path with no responses gets the default answer` | covered |
| No default route gives 404 as before | `…/an unrouted path without a default route is 404` | covered |
| A route with no responses and no default route gives 404 (the old index `-1` panic) | none | **missing** (F3) |
| A default route with no responses gives 404 | `…/an unrouted path with an empty default route is 404` | covered |
| `/pip-stub/configure` takes `*` | none; tests write `routes[defaultRoute]` directly | **missing** (F3) |
| `requestUri` keeps the target as it arrived | `TestHandlePIP_RecordsTheRequestTargetAsSent` | covered |
| The default route's sequence runs across paths | `…ServesItsSequenceAcrossPaths` | covered |
| The stand starts under the `restricted` Pod Security Standard | none | **missing** (F2) |
| The selectors keep `app: <name>` | none; I checked this in the rendered output | untested |
| Keycloak imports the realms and restarts on a change (`checksum/realms`) | none | untested, taste |
| The parity realm gains a second tenant realm, `parity-mt-b` | no suite uses it; the realm is imported only | untested; the commit defers the cases (see F6) |
| The Dockerfile fills user profiles and fails on duplicates | none; there are no user files ("none so far") | untested; I ran `profile.jq` once by hand |

**Commands the change tells someone to run.**
- `make test-stand-files`: run by the `integration-tests.yaml` lint job and by `e2e-harness` and `parity-harness`.
- `helm lint helm-templates/authz-test-stand -f …`: run by CI.
- `make e2e-suite` and `make parity-suite`: run by CI. They run `helm test authz-test-stand --timeout 15m` and stream the log with `kubectl logs -f`.
- `docker create … true`, `docker cp`, `docker rm` and `helm upgrade --install … --set TAG=<version> -f my-test-stand-values.yaml` (chart README, "Install from the transfer image"): `none`. The chart README gives `helm test … --timeout 15m --logs`, and CI runs the form without `--logs`.
- The subset command in `docs/local-integration-tests.md` (`helm upgrade … --reuse-values --set suite.env.RUNTIME_SUITE_RUN=…`): `none`.

For each `none`, the outcome depends on two things the change does not run:
1. The release has to exist with values from `-f` and `--set`, which `--reuse-values` carries over.
2. The transfer image has to be a scratch image whose charts hold `files/`.

I could not run either. It is substantive that none of these four commands has a run (F9). The request is a CI step that installs from the extracted charts, or the documented forms replaced by the forms that run.

**Hunks no commit message claims.** `test/svt/common/compose/docker-compose.yml` moves Keycloak from `26.0` to `26.3.5@sha256:…`. That is a version bump in a file the change otherwise does not touch, and the svt stack runs a different Keycloak minor. No message claims it. Substantive (F5). The request is a sentence that claims it, with an svt run, or the hunk moved to its own change.

## Item 3: Boundaries, partitions, and the negative control

**pip-stub.** The control is present: the stub with no default route stays 404, and a routed path keeps its own answer. The empty-responses boundary exists for the default route but not for a routed path with no default (F3).

**Chart.** The partitions are the `e2e` and `parity` realms, which both lint and render. Every part is off by default, and no test renders the defaults (`helm template` with no values), so the "off by default" claim is unchecked.

**Pre-existing state (F1).** `e2e-cluster` reuses an existing kind cluster. A namespace left by the old `make e2e-harness` holds objects created with `kubectl`: the Deployments `keycloak`, `pip-stub` and `tenant-manager`, the Secret `authz-agent-client-credentials`, and the `keycloak-realms` ConfigMap. Helm refuses to adopt objects that carry no `meta.helm.sh/release-name` annotation: `helm upgrade --install` fails with "exists and cannot be imported into the current release". All test runs and CI start from a fresh cluster, and no sentence documents the remedy. Substantive. The request is a run of `make e2e-harness` over the old harness's namespace, or a documented remedy (`make e2e-down`, or deleting the namespace).

**Values users already pass (F4).** `TAG` and `IMAGE_PULL_POLICY` are keys of the agent and policy-admin charts, and the test-stand chart reads the same names. Before this change `E2E_HELM_ARGS` reached only those two installs. Now it also reaches the stand. A value that means "the agent image tag" for the old consumers, such as `E2E_HELM_ARGS='--set TAG=dev'`, makes the stand ask for `local/pip-stub:dev`, `local/tenant-manager:dev` and the suite image at that tag. Those images are never built or loaded, so the Pod ends in `ErrImageNeverPull` and `--wait` ends after 10 minutes. `IMAGE_PULL_POLICY` keeps its meaning, which is the documented example. Substantive. The request is stand keys of its own, or a run with that value.

**Replaced mechanism: the suite run (F10).**
- Old: `kubectl wait --for=condition=Ready pod -l job-name=… --timeout=3m`, then `logs -f`, then `wait --for=condition=Complete --timeout=1m`.
- New: `helm test --timeout 15m` in the background, a poll for the log of at most 180 s, then `kubectl logs -f`, then `wait $helm_pid`.
- On a suite image that is not loaded, the old mechanism failed after 3 minutes with `timed out waiting for the condition on pods/…`. The new one polls for 180 s, `logs -f` fails once, and `wait` blocks until helm's 15-minute timeout. The Job's `activeDeadlineSeconds` (900 s) is the same limit, so it adds no earlier exit.
- The failure is about 12 minutes later, and the output is helm's timeout line rather than the pod condition. No sentence accepts this.
- Substantive. The request is a run of that fault with its duration and output, and a bound on the wait at the old 3 minutes for a Pod that never starts.

**Limits on the same work (F11).** Four limits bound the suite:
- `-test.timeout 600s` is fixed in `suite.args`.
- `suite.activeDeadlineSeconds` defaults to 900.
- `helm test --timeout 15m` is fixed in the Makefile and in the chart README.
- The Pod's start time counts against the deadline.

The inner limit fires first at the defaults. But `suite.activeDeadlineSeconds` is documented as a setting, and raising it past 900 has no effect: the fixed `--timeout 15m` fails the run first. Raising it also leaves `-test.timeout 600s` in force. Substantive. The request is to derive the 15-minute timeout and the `-test.timeout` argument from `activeDeadlineSeconds`.

**Bug-fix rule (`test-authoring` §4).** The bug is the `-1` index of a route with no responses. The rule is "a route that cannot answer falls through". Its axes are the route kind (routed or default) and whether a default exists. The one untested corner is a routed path with no responses and no default route (F3).

## Item 3a: Level, placement, and the environment

- **Go tests:** none. They run in-process, sit beside `TestHandlePIP_RespondSequence`, and reuse `resetState`.
- **Chart:** only lint and render run, and `test/scripts/test-chart-render.sh` has no assertion for the new chart (F2).
- **Skip policy:** n/a.

## Item 4: Names by content, not by position

None. The Go cases are named by content. I found no "see below" or ordinal references in the added text.

## Item 5: The failure report

None. The `t.Errorf` calls print the path, the status and body, or both URI forms, with the wanted values. The parameterized case names are content sentences.

## Item 6: What the writer says it verified

No commit states a red run on the base commit or a mutation verdict for the three pip-stub tests, so I cannot tell whether they fail on the old code. I did not run the suite on the base. The chart commits state no evidence that the stand starts under `restricted`. The restricted claim also leans on images I could not inspect: `qubership-core-base:2.4.2` (pip-stub and the parity suite) runs its base entrypoint with a read-only root filesystem. `tenantmanager/Dockerfile` overrides that entrypoint because it "loads certificates", and only the agent's `alpine-2.5.8` is shown to work read-only. This is stated for completeness, not as a finding.

## Item 7: Siblings of the change

- **Lists that name every image** (`.qubership/docker.cfg`, `docker-dev-config.json`, the `docker-release.yaml` header, `README.md:66`) all carry the three new images. I found no sentence that still counts "two" images, and `test/k8s/README.md:52` ("the two product images") is accurate.
- **Texts that state the old pip-stub behavior** ("unrouted → 404"): `git grep` outside the stub finds none.
- **References to the deleted files** (`test/k8s/keycloak.yaml`, `runtime-suite-job.yaml`, `m2m-credentials/`, and the others): `git grep` finds none. The comments in `testify/Dockerfile` and `helpers.go` were updated.
- **Chart-render assertions:** `test-chart-render.sh` covers the other charts and not this one. See F2.
- No site shows the defect of F4 beyond the `E2E_HELM_ARGS` path itself.

## Item 8: Cases added at one site

`--history` printed nothing. In this range `git log` shows one commit for `handlePIP`, so it has fewer than three steps and the item is `none`. No merge base was handed over, so earlier branch commits were not counted.

## Findings index

| # | Finding | Label | File and line | Item |
| --- | --- | --- | --- | --- |
| F1 | `helm upgrade --install` fails on a namespace left by the old `kubectl` harness, and no run or remedy covers it | Substantive | `Makefile:85-86,149-150` | 3 |
| F2 | The `restricted` claim has no test: no namespace label, no render assertion, no start | Substantive | `17b17fc`; `test/scripts/test-chart-render.sh` | 2 |
| F3 | No test for a routed path with no responses and no default (the old `-1` index), or for configuring `*` through `/pip-stub/configure` | Substantive | `pipstub/main_test.go:223-246` | 2, 3 |
| F4 | `E2E_HELM_ARGS='--set TAG=…'` now reaches the stand and asks for images that nothing builds | Substantive | `Makefile:45-47`; `values.yaml` `TAG` | 3 |
| F5 | Unclaimed Keycloak bump from 26.0 to 26.3.5 in svt compose | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| F6 | Realm description names `TestTenantScopedDecisions`, which does not exist; the added tenant clients and the `parity-mt-b` realm have no user | Substantive | `parity-realm.json:30` | 1, 2 |
| F7 | The default-route comments omit the empty-responses fall-through the code has | Substantive | `pipstub/main.go:30-38,122` | 1 |
| F8 | Two-way reading of "if any, hold no first name" | Substantive (minor) | `build/authz-agent-transfer/Dockerfile` comment above the `profile.jq` copy | 1 |
| F9 | The install-from-image commands, the subset `helm upgrade` in the docs, and `helm test --logs` have no run | Substantive | `helm-templates/authz-test-stand/README.md`; `docs/local-integration-tests.md` | 2 |
| F10 | A missing suite image now fails after about 15 minutes instead of 3, with different output | Substantive | `Makefile` `define run-suite` | 3 |
| F11 | `suite.activeDeadlineSeconds` raised past 900 has no effect; `--timeout 15m` and `-test.timeout 600s` are fixed elsewhere | Substantive | `values.yaml` `suite.activeDeadlineSeconds`; `Makefile` | 3 |
| T1 | "Harness" and "stand" name one concept; "part" has no definition | Taste | `_helpers.tpl`, `Makefile` | 1 |

One check I could not do: the drift script does not parse Go, YAML, shell or Makefile for this range, so I found the comment-drift cases by reading the diff. I did not read the whole `idp-seed` JSON realm files, only the parts that the README and the new fixtures claim.
