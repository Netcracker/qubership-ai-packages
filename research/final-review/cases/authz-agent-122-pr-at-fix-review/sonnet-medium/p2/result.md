# Final review of `58316ca..HEAD`

**Inputs.**
- No task statement was handed over, so the claimed cases come from the four commit messages (`8b85515`, `9d25da7`, `17b17fc`, `5dcb6be`) and the comments and test names in the diff. No pull request title or description was handed over.
- No previous report exists.
- `comment-drift.py` and `--history` both printed nothing. The change is Go, YAML, Make and Markdown, which the script does not parse, so I read the members by hand.
- I ran `go test` in `pipstub` (it passes) and `helm lint` on both values files, using a scratchpad copy of the chart with `files/` filled in by hand (`make test-stand-files` needs Docker pulls). I rendered the chart and checked every workload's security context and the Job's volumes. I also ran `profile.jq` on sample users.
- There is no cluster, so no `helm test`, `make e2e-*` or `make parity-*` run was possible. `helm` here is 4.3.0. I could not check what Helm 3.22.1 does.
- Skills loaded: `final-review`, `english-developer-style`, `test-authoring`.

## Item 1: comments consistent with the code and with each other

- **Narration (taste).** `test/integration/pipstub/main.go:37` says an unconfigured stub answers 404 "as it did before the default route existed". A comment that outlives the change should drop that clause. The commit message already says it.
- **Over-compressed sentence (substantive).** `main.go` doc of `callRecord.RequestURI` (lines 73-75): "so that a caller that encodes a value in the path differently from one that does not can be told apart" takes two reads. Request: "so that a test can tell `/users/a%2Fb` from `/users/a/b`, which `path` makes identical".
- **Comment that omits a limit (substantive).** Both comments that say how to lengthen a suite give an incomplete list: the Makefile comment above `E2E_SUITE_TIMEOUT` (line 49) and `helm-templates/authz-test-stand/README.md:69`. They name `suite.activeDeadlineSeconds` and the helm timeout but not `-test.timeout`, which is the real cap. Details are in Item 3.
- **Expression with no comment (taste).** `templates/suite.yaml:68`: the `/tmp` emptyDir `sizeLimit` is taken from the container's `ephemeral-storage` limit, with a `256Mi` fallback. A reader will ask why it equals the limit. One line would answer that.
- **Terms.** No coinage found. `default route` is defined once, in the package comment. `transfer image` is defined in the Dockerfile header. `stand`, `harness` and `hook` match the base's words.
- **Inline comments that restate a callee.** None.
- **Sibling comments.** I found no contradiction in the `pipstub` comments: the package comment, the `defaultRoute` comment and the code in `handlePIP` agree. `profile.jq` and the Dockerfile comment about it agree.

## Item 2: claimed cases covered

| Claimed case | Test or run |
|---|---|
| `*` answers an unrouted path | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` |
| A routed path keeps its own answer | `.../a routed path keeps its own answer` |
| Unconfigured stub and empty default route answer 404 | `.../an unrouted path without a default route is 404` and `.../with an empty default route is 404` |
| A route with no responses falls through to the default route, or to 404 | `.../a routed path with no responses gets the default answer` (the 404 arm is covered by the empty-default case) |
| A route with no responses no longer indexes at -1 | the same two cases |
| Default route serves its sequence across paths | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` keeps the target as it arrived | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| `/pip-stub/configure` takes the path `*` | no test; the tests write `routes[defaultRoute]` directly |
| Rules still run before the default route | no test |
| Every Pod is non-root with the RuntimeDefault seccomp profile; every container drops all capabilities and cannot escalate; all but Keycloak are read-only; the suite has a `/tmp` emptyDir; all objects carry the new labels; selectors keep `app` | no test. I checked the rendered output by hand (see Item 3a). |
| The realm files are imported at every start and a changed realm file restarts the Pod | no test (`checksum/realms` is only read) |
| `profile.jq` fills in the profile fields, and the build fails on a duplicate username or id | `profile.jq` checked by hand on four sample users. The merge path never runs, because `testdata/realm/` holds no user file. |
| Parity realm gains a second tenant realm | no test of its own. `parity-mt-b-realm.json` has no consumer outside the docs. |
| `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` set the wait | no run |
| A suite given a longer deadline outlasts 15 minutes | no run, and the claim fails (Item 3) |
| The Helm 4.3.1 and 3.22.1 log behaviours | not reproducible here (I have Helm 4.3.0). CI pins 4.3.1, and nothing runs `helm test --logs`. |
| `make e2e-down` cures the "invalid ownership metadata" failure | no run on an older cluster |

**Command lines the change tells someone to run:**

| Command | Runner | Outcome |
|---|---|---|
| `make test-stand-files` (README, docs) | CI "Generate the test-stand files" | yes |
| `helm lint ... -f test/k8s/test-stand-values.yaml` | CI | yes (also run here) |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` (chart README step 3) | Makefile `run-suite` runs `helm test` and `logs -f` on kind | none for the exact form, which has no `delete job` step and no concurrent log |
| `docker create/cp/rm` of the transfer image, then `helm upgrade --install ./charts/authz-test-stand --set TAG ... -f my-test-stand-values.yaml` | none | none |
| `helm upgrade ... --reuse-values --set suite.env.RUNTIME_SUITE_RUN=...` then `make e2e-suite` (`docs/local-integration-tests.md:139-140`) | none | none |
| `make e2e-down` once before the first run of the new chart | none | none |

For each `none`, the property the outcome depends on is the cluster state it acts on: an install made from a copy that is not a checkout, a release already carrying `--reuse-values`, and objects left by `kubectl apply`. The first two are plausible from the templates, but no run supports them. For the third, the objects the old harness created that the new chart also creates are:
- Deployments, Services and the Secret;
- the ConfigMaps (`keycloak-realms` and `*-config` under old names);
- the `runtime-suite` ServiceAccount, which is created without a hook annotation.

Those objects are the ones Helm will refuse to adopt. The Job is a test hook, so it is not imported, and `run-suite` deletes it. This matches the documented remedy. I could not run it.

**Hunks no commit message claims** (both substantive):
- `test/svt/common/compose/docker-compose.yml:3` moves Keycloak from `26.0` to `26.3.5@sha256…`, copied from the chart. The SVT stack is not part of this change. Request: a sentence claiming it, plus an SVT run, or move it to its own commit.
- `test/k8s/parity/idp-seed/parity-realm.json` gains 318 lines. The commit claims "a second tenant realm". The additions are:
  - clients `parity-m2m-tenant-a`, `-unknown` and `-empty`;
  - users `parity-r29-scope` and `parity-r30-scope`;
  - the `mt-a` users.

  None of `parity-m2m-tenant-a`, `-unknown`, `-empty`, `parity-r29-scope` or `parity-r30-scope` is referenced anywhere outside the JSON (`git grep` is empty). Request: a claim and a consuming test, or remove them.

## Item 3: boundaries, partitions, and the negative control

**`pipstub` (covered).**
- Each invalid partition is tested alone: no default route, an empty default route, and a routed path with no responses.
- The control (a routed path with its own answer) is present.
- The sequence is clamped at the last response.

**The suite deadline (substantive).** `5dcb6be` claims that `E2E_SUITE_TIMEOUT` lets a suite outlast 15 minutes. Three limits sit on the same work:

| Limit | Value | Where it is set |
|---|---|---|
| `-test.timeout` | `600s` | `helm-templates/authz-test-stand/values.yaml:95-96` and `test/k8s/test-stand-values.yaml:55-56` |
| Job `activeDeadlineSeconds` | `900` | chart `values.yaml` |
| `helm test --timeout` | `15m` | Makefile lines 51-52 |

The first is also fixed in the args and is not mentioned anywhere. I rendered with `--set suite.activeDeadlineSeconds=3000`, and the Job still gets `-test.timeout 600s`, so `go test` kills the run at 10 minutes. Raising either documented setting past 900s therefore has no effect. The inner limit already fires first at the defaults. Request: derive `-test.timeout` from `activeDeadlineSeconds`, or name it beside the other two in the Makefile comment and the chart README. Then run a suite with the three values raised.

**The replaced mechanism: a suite Job that cannot start (substantive).** The old `e2e-suite` and `parity-suite` ran `kubectl wait --for=condition=Ready pod --timeout=3m`. On `ErrImageNeverPull`, which `docs/local-integration-tests.md` lists as common, it failed after 3 minutes. The new `run-suite` waits 2 minutes for the Job to exist and then leaves `helm test --timeout 15m` waiting, and the Job has `activeDeadlineSeconds: 900`. That fault now fails after about 15 minutes. The log poll swallows its errors, so the only output is the `logs -f` error and then helm's own timeout. No sentence of the change accepts this. Request: a run of that fault with its duration and output, and a bound on the whole wait at the old 3 minutes before the container starts.

**Pre-existing state.** All tests and runs start fresh. The documented remedy is `make e2e-down`, and it was not run on a cluster left by the previous harness (see Item 2). Request: one run on such a cluster. The harness values change nothing else about a re-run.

**Values users already pass.** `E2E_HELM_ARGS` now also reaches the test-stand install. Both charts read `TAG` and `IMAGE_PULL_POLICY` with the same meaning, so the documented example `--set IMAGE_PULL_POLICY=Never` is already in the values file and stays correct. I found no key that means something else in the new chart.

**Fixes a bug.** None. The "no responses indexed at -1" fix is covered above.

## Item 3a: level, placement, and the environment

- **No test of the Pod Security claims (substantive).** The security context, labels and `/tmp` volume are checked by `helm lint` only, and `test/scripts/test-chart-render.sh` has no case for `authz-test-stand`, although it does check the image repositories of the two other charts (line 439). Nothing runs the stand in a namespace that enforces `restricted`: no namespace label is set. My hand render gave:
  - `runAsNonRoot` and `seccompProfile: RuntimeDefault` on every Pod;
  - `drop: [ALL]` on every container;
  - `readOnlyRootFilesystem: false` only on Keycloak;
  - an emptyDir `tmp` on the Job;
  - selectors still `app: <name>`.

  Request: render assertions for those in `test-chart-render.sh`, or label the e2e namespaces `pod-security.kubernetes.io/enforce: restricted` and let `kind-e2e` fail on a violation. The negative control is a render of a part that must not be read-only (Keycloak).
- The new `pipstub` tests are in-process, in the existing file, and use its `resetState` fixture. No skip logic is needed.
- **Image users.** `runAsNonRoot: true` with no `runAsUser` needs a numeric `USER` in every image. The three repository Dockerfiles use `10001:10001`. Keycloak's image is not in this repository, and the numeric user is the upstream image's, unchecked here.

## Item 4: names by content, not by position

None. The test case names are descriptive, and no heading or comment refers to a place by ordinal.

## Item 5: the failure report

None. Each assertion prints its operands (`GET %s = %d %s, want %d %s` and the others), `t.Fatalf` reports the count, and the table cases have text names.

## Item 6: what the writer says it verified

None of the four commit messages states a red run on the base or a mutation result. They quote the `helm test` failure texts, but I could not reproduce those here.

## Item 7: siblings of the change

- **Stale count (substantive).** `README.md:59` still says "CI builds both via `.github/docker-dev-config.json`". The file now lists five images, and the next sentence says so. Request: "builds the images it lists".
- **Set member without a list entry (taste).** `test/k8s/README.md:66` lists the overridable variables (`KIND_CLUSTER`, `E2E_NAMESPACE`, …). It does not name `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`, but it does not claim to list them all.
- **Callers of the touched helpers.**
  - `callRecord` and `handlePIP`: one definition, and every reader is in the tests.
  - `.qubership/docker.cfg`: the other lists of images (`docker-dev-config.json`, `docker-release.yaml` comment, README) are updated. The tool guides under `.agents` and `.claude` are examples, not lists.
- **Texts that state the old behavior.** I searched for the deleted manifest names and found none left. The `/realms/` issuer paths in the e2e docs were updated. The two `8080/realms/` hits left are `svt` and render-test fixtures that do not use this Keycloak.

## Item 8: cases added at one site

None. Go is not parsed by the history script, so I counted per file: no member got three changes on this branch. `handlePIP` changed once, in `9d25da7`, and the Makefile `run-suite` once, in `5dcb6be`. The branch has too few changes to show the pattern.

## Index

| Finding | Label | File and line | Item |
|---|---|---|---|
| `-test.timeout 600s` fixed in the args, so raising `activeDeadlineSeconds` or the helm timeout has no effect; the comments omit it | Substantive | `Makefile:49-52`, `helm-templates/authz-test-stand/values.yaml:95` | 1, 3 |
| A suite Job that cannot start fails after about 15 minutes, where the old wait failed after 3 | Substantive | `Makefile:105-110` | 3 |
| Pod Security claims (security context, labels, `/tmp`) have no render test and nothing enforces `restricted` | Substantive | `test/scripts/test-chart-render.sh`, `helm-templates/authz-test-stand/templates/*.yaml` | 2, 3a |
| `/pip-stub/configure` accepting `*` and rules running before the default route are untested | Substantive | `test/integration/pipstub/main_test.go` | 2 |
| Keycloak `26.0` to `26.3.5` in the SVT compose file is claimed by no commit | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| Unconsumed tenant clients and scope users added to the parity realm, unclaimed | Substantive | `test/k8s/parity/idp-seed/parity-realm.json:199` | 2 |
| Unrun command forms: the transfer image install, the `--reuse-values` subset run, and the `make e2e-down` remedy on an old cluster | Substantive | `helm-templates/authz-test-stand/README.md:61-65`, `docs/local-integration-tests.md:135-140`, `test/k8s/README.md:47-49` | 2, 3 |
| `RequestURI` comment sentence needs two reads | Substantive | `test/integration/pipstub/main.go:73` | 1 |
| "as it did before the default route existed" narrates the change | Taste | `test/integration/pipstub/main.go:37` | 1 |
| `/tmp` `sizeLimit` expression has no comment | Taste | `helm-templates/authz-test-stand/templates/suite.yaml:68` | 1 |
| "CI builds both" is now five images | Substantive | `README.md:59` | 7 |
| New timeout variables missing from the override list | Taste | `test/k8s/README.md:66` | 7 |
| No red-run or mutation evidence stated in any commit | Substantive | commit messages | 6 |

I could not check these, and they bear on the findings above:
- No `make e2e` or `make parity` run was possible, so the log-streaming loop and the `helm test` exit-code path are read, not run.
- Whether `docker build --target chart-files` produces the files I copied by hand is unchecked, since it needs image pulls.
- The Helm 3.22.1 behaviour in `5dcb6be` is unverified.
