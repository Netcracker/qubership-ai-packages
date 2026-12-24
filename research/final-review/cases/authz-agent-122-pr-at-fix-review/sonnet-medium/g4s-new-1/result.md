# Final review of `58316ca..HEAD` (4 commits)

**Inputs.** I was given no task statement. The claimed cases come from the four commit messages (8b85515, 9d25da7, 17b17fc, 5dcb6be) and the test class comments. No pull request title or description was handed over. There is no previous report. I loaded `test-authoring`. I did not load `english-developer-style` in full, so wording findings are limited to sentences that read wrongly.

**Tools.**
- `comment-drift.py` printed nothing for this range. It does not parse Go, Helm, Make or Dockerfiles, so the members below were read by hand.
- `go test ./...` in `test/integration/pipstub` passes.
- I rendered the chart on a scratchpad copy, with realm and rule files copied in by hand in place of `make test-stand-files`. It ran `helm lint` and `helm template` with both values files and rendered cleanly.
- I ran the `profile` jq filter by hand on sample user files.
- There is no cluster. Docker targets, `helm test`, and the Helm 3 and Helm 4 claims were not run.

## Item 1: comments consistent with the code and with each other

- **`README.md:59`:** "CI builds both via `.github/docker-dev-config.json`" is now false, because the file lists five images. Line 66 of the same file, "Besides the two services…", contradicts it. This is substantive; see Item 7.
- **Makefile `run-suite` comment:** "$(4) is how long helm waits for the Job, no shorter than its `suite.activeDeadlineSeconds`." That is true, but it is not enough for a longer suite; see Item 3.
- **`E2E_SUITE_TIMEOUT` comment:** "A suite that runs longer raises this together with `suite.activeDeadlineSeconds`." This is incomplete and misleads. The suite args carry `-test.timeout 600s`, which fires before either (Item 3). Substantive.
- **`pipstub/main.go` doc comment:** I read the package comment, `defaultRoute`, and `callRecord`. All are consistent with the code. The `handleConfigure` comment and the "Control surface (unchanged)" banner are still true.
- **`main_test.go`, comment above `TestHandlePIP_DefaultRouteAnswersUnroutedPaths`:** it retells the five case names in one sentence (`test-authoring` §7, "restate the name or the rule the rows already show"). This is taste. Deleting the comment loses nothing.
- **Terms:** "default route" is defined once in `main.go`, next to `defaultRoute`, before the comments that use it. The terms "test stand" and "harness" already exist in the base. No coinage.
- **Narration:** no `now` or `no longer` in the added comments.

## Item 2: claimed cases covered

| Claim | Test or evidence |
| --- | --- |
| Unrouted path gets the default answer | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths`, case "an unrouted path gets the default answer" |
| Routed path keeps its answer | case "a routed path keeps its own answer" |
| Routed path with no responses falls through to the default | case "a routed path with no responses gets the default answer" |
| Unconfigured stub answers 404 as before | case "an unrouted path without a default route is 404" |
| Empty default route answers 404 | case "an unrouted path with an empty default route is 404" |
| **A route with no responses falls through "or to 404"** | **No test.** The 404 cases all use an unrouted path. A routed path with empty responses and no default is not exercised. |
| Default route serves its sequence across paths | `…ServesItsSequenceAcrossPaths` |
| `requestUri` is kept as it arrived | `…RecordsTheRequestTargetAsSent` |
| **"`/pip-stub/configure` now takes the path `*`"** | Tests set `routes[defaultRoute]` directly. No test goes through `handleConfigure`. I have labelled this taste: the handler is unchanged and keys by `Path`. |
| Realm merge, profile defaults (`R29LevelM2M`), failure on a duplicate username or id | **No test in the repository.** `testdata/realm/` holds only a README, so CI never runs the merge. I ran the filter by hand and it produced the stated names. A duplicate username failed the `-e` check. A duplicate id was not exercised. This is substantive. |
| Keycloak 26 password grant needs the profile fields | Not exercised. No user file exists. |
| Hardened security context on every Pod and container | `helm template` shows it. No render assertion in `test/scripts/test-chart-render.sh` covers the new chart. Substantive. |
| Kind harness runs on the chart | Exercised only by `make e2e` and `make parity` in CI, which I cannot run. |
| `E2E_SUITE_TIMEOUT` lets a suite outlast 15m | Not exercised, and it does not hold; see Item 3. |
| README says to run `kubectl logs job/<suite.name>` after `helm test` | This is a command claim, and the README form differs from the one that runs. The Makefile runs `helm test` plus `kubectl logs -f`. I could not verify the Helm 3.22.1 and 4.3.1 behavior claims. The local Helm is 4.3.0. The README form has no CI equivalent. Verdict: none (not exercised). |
| `make e2e-down` before the first run clears the "exists and cannot be imported" error | Not run on inherited state. See Item 3. |

**Claims read the other way.**
- **`test/svt/common/compose/docker-compose.yml`:** the Keycloak image goes from `26.0` to `26.3.5@sha256:…`. No commit message claims it. Substantive: move it to its own change or claim it, with the run that checks it.
- **`parity-realm.json`:** it gains the `parity-level-claim` mapper, roles `ROLE_MT_READER` and `ROLE_MT_ADMIN`, the `mt-a` users, the service-account users, and the `parity-r29-scope` and `parity-r30-scope` users. Commit 8b85515 claims only "a second tenant realm, parity-mt-b". The README mentions `TestTenantScopedDecisions`, which exists nowhere in the tree except the realm JSON description. This is substantive for the unclaimed hunks and for the dangling test name. The request is a sentence claiming the hunks, or moving them.
- **`test/k8s/values.yaml` and the testify Dockerfile and `helpers.go`:** comment updates only. No claim needed.

## Item 3: boundaries, partitions, and the negative control

**Limits on the same work (substantive).** Three limits bound the suite Job:

| Limit | Where set | Default |
| --- | --- | --- |
| `-test.timeout` | `values.yaml` `suite.args` and `test/k8s/test-stand-values.yaml` | 600s |
| `activeDeadlineSeconds` | `suite.activeDeadlineSeconds` | 900s |
| `helm test --timeout` | `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` | 15m |

I rendered the chart with `--set suite.activeDeadlineSeconds=1800`. The Job gets `activeDeadlineSeconds: 1800` and still `-test.timeout 600s`. Raising the two documented settings therefore has no effect, because the Go test timeout fires at 10 minutes. Commit 5dcb6be says "a suite given a longer deadline in its values still failed after 15 minutes". That does not hold: it now fails at 10. The inner limit (600s) does fire first at the defaults, which is correct. The finding is that the documented knob stops at 600s.

The request names the two limits, `-test.timeout` and `suite.activeDeadlineSeconds`. It asks that one be derived from the other, for example a `suite.timeout` value that sets both args and deadline. It also asks for a render test asserting the relation. At the defaults, helm's 15m equals the 900s deadline, so the Job's deadline fires first only because helm starts earlier.

**Mechanism replaced (substantive).** The old `e2e-suite` waited for the Pod to be `Ready` for 3m. The most frequent fault is `ErrImageNeverPull`, which `docs/local-integration-tests.md` lists. The old target failed after 3m and printed the `wait` timeout.

The new `run-suite`:
- polls for logs for up to 3m (90 × 2s);
- `kubectl logs -f` then fails at once;
- `wait $helm_pid` blocks until `helm test --timeout` (15m) or the Job's 900s deadline.

By my reading the failure now takes about 15 minutes, and the log stream, which was the output on failure, is gone. No sentence in the change accepts this. The request is a run of that fault on the new target with its duration and output, and a bound at the old 3m for a Job whose Pod never starts. For example, `kubectl wait --for=condition=PodScheduled`-style gating, or `helm test` run with a short `--timeout` until the Pod is Running. I did not run this.

**Inherited state.**
- The change tells users who ran an older `make e2e` to run `make e2e-down`. That deletes the whole kind cluster.
- No run starts from the old state. There is no cluster here, so I could not run one.
- The ConfigMap `keycloak-realms` and the Secret `authz-agent-client-credentials` are named the same by the chart and by the old `kubectl` commands. This is exactly the collision the commit describes.
- Substantive per Item 3: the remedy is documented but never run on that state. The request is a run of `make e2e-down` followed by `make e2e-harness`, or a note that it was run.

**Values users already pass.**
- Both charts define `TAG` and `IMAGE_PULL_POLICY` (`authz-agent/values.yaml:5,88` and `authz-policy-admin/values.yaml:5,50`). `E2E_HELM_ARGS` now reaches the test-stand install too.
- `E2E_HELM_ARGS='--set TAG=1.2.3'` (a release tag, as a user running agents from a release would pass) now also retags `local/pip-stub`, `local/tenant-manager`, and the local suite images, which exist only as `:ci`. The test-stand pods would then fail with `ErrImageNeverPull`.
- This is substantive. The request is a harness-only setting for the stand's tag, or a run with that value.
- I found no other shared key.

**Boundaries and partitions for `pipstub`.**
- Covered: no default, empty default, and routed with its own answer.
- Missing: the routed path with empty responses and no default (see Item 2).

## Item 3a: level, placement, and the environment

- The `pipstub` tests are in-process `go test` tests beside the existing ones, and they reuse `resetState` and `handlePIP`. The new `serve` helper is shared by three tests. None needed a server. None.
- The chart has no `helm template` assertion for the new security context, label set, or `TAG` requirement. `test/scripts/test-chart-render.sh` is the repository's render harness and renders only the agent chart. This is a substantive gap: add render assertions for the hardened context. It is also a sibling of Item 7.
- The CI lint job renders the chart only after `make test-stand-files`. That is sound.
- `go vet` and the existing suite pass. No CI timeout setting was found that a correct run can outlast.
- Each parity case is a subtest under one parent, so each is named. No ordinal names.

## Item 4: names by content, not by position

None. The subtests are named by content. I found no `case 3` or `see below`. One doc comment reads "the first run" in `docs/local-integration-tests.md`, but it was not added by this change.

## Item 5: the failure report

None. `t.Errorf` prints the path, got, and want for the default-route tests. The sequence test prints the slice with `reflect.DeepEqual`, and the `requestUri` test prints both values. The `||` comparison on `RequestURI` and `Path` is acceptable here because the message prints both operands. No index-only case names.

## Item 6: what the writer says it verified

No red-on-base run and no mutation verdict is stated in any commit message. The drift gate's empty output is not evidence. For the Go change the evidence is the writer's to state.

## Item 7: siblings of the change

- **Set grew from 2 to 5 images.** Files that list the images: `README.md`, `.qubership/docker.cfg`, `.github/docker-dev-config.json`, and `docker-release.yaml`.
  - `README.md:59` still says "CI builds both" and lists only the two service images, while line 66 now says "Besides the two services". This is a stale count and a finding.
  - The `docker-release.yaml` header comment was updated. `docker.cfg` and `docker-dev-config.json` agree.
- **Deleted files.** I grepped for the removed manifests and for `m2m-credentials`. No stale reference remains. `docs/local-integration-tests.md` was updated, including the "Re-running e2e-harness" bullet.
- **`pipstub` default route.** `callRecord` readers: I found no other reader of the call records (`requestUri` is new and additive). `handleConfigure` stores `*` like any path.
- **Fix to one path (`E2E_SUITE_TIMEOUT`).** The twin target `PARITY_SUITE_TIMEOUT` was fixed too. The twin helm settings carry the same `-test.timeout 600s` defect in both values files (`values.yaml` and `test/k8s/test-stand-values.yaml`), covered by the Item 3 finding.
- **Behavior change on `E2E_HELM_ARGS`:** see Item 3.

## Item 8: cases added at one site

`--history` lists no member outside test sources with three or more changes in this range. The Go members `handlePIP` and `callRecord` changed once each. The Makefile and the chart are new or rewritten in a single commit, so no member had inputs tried. None.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `suite.activeDeadlineSeconds` and `E2E_SUITE_TIMEOUT` cannot let a suite outlast 10 minutes, because `-test.timeout 600s` fires first; the 5dcb6be claim fails | Substantive | `values.yaml` `suite.args`; `Makefile` `run-suite` | 3 |
| New `run-suite` fails after about 15 minutes with no log on `ErrImageNeverPull`; the old target failed at 3 minutes | Substantive | `Makefile` `run-suite` | 3 |
| `E2E_HELM_ARGS='--set TAG=…'` now reaches the stand's local `:ci` images | Substantive | `Makefile` `e2e-harness`; `values.yaml` `TAG` | 3 |
| Keycloak bump in `docker-compose.yml` (26.0 to 26.3.5) is claimed by no commit | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| Unclaimed `parity-realm.json` hunks (level mapper, MT roles and users, scope users); README names a non-existent `TestTenantScopedDecisions` | Substantive | `idp-seed/parity-realm.json`; `idp-seed/README.md` | 2 |
| Realm merge, profile defaults, and duplicate-id failure have no test in the repository | Substantive | `build/authz-agent-transfer/Dockerfile`; `profile.jq` | 2 |
| Hardened security context has no render assertion | Substantive | `helm-templates/authz-test-stand/templates/_helpers.tpl` | 2, 3a |
| `README.md:59` "CI builds both" contradicts line 66 and the five-image list | Substantive | `README.md:59` | 7 |
| Routed path with empty responses and no default route (404) has no case | Substantive | `main_test.go` | 2 |
| `make e2e-down` remedy for "exists and cannot be imported" never run on inherited state | Substantive | `test/k8s/README.md`; `docs/local-integration-tests.md` | 3 |
| `E2E_SUITE_TIMEOUT` comment omits `-test.timeout` as a limit | Substantive | `Makefile` `E2E_SUITE_TIMEOUT` comment | 1 |
| README `kubectl logs job/<suite.name>` form has no CI run; Helm version claims unverified | Taste | `helm-templates/authz-test-stand/README.md` | 2 |
| `/pip-stub/configure` accepting `*` not tested through the handler | Taste | `main_test.go` | 2 |
| Comment above `…AnswersUnroutedPaths` retells its case names | Taste | `main_test.go` | 1 |

**What could not be checked.** I could not run `make test-stand-files` (needs Docker buildx output), `helm test`, or any kind cluster. The duration and output of the `ErrImageNeverPull` fault, the ownership-metadata remedy, and the Helm 3.22.1 and 4.3.1 claims are untested. The drift script printed nothing, since it does not parse these file types.
