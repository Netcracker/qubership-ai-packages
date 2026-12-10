# Final review of `58316ca..HEAD`

**Method and limits.**
- **Task statement:** none was handed over. The claimed cases come from the four commit messages (`8b85515`, `9d25da7`, `17b17fc`, `5dcb6be`), the doc comments of the Go tests, and the READMEs the change edits. Item 2 answers from those sources alone.
- **Skills loaded:** `final-review`, `english-developer-style` and `test-authoring`, from the given directory. I read `test-authoring` only through line 539 of 987, which ends inside §7. I did not read the rest. `godoc-authoring` is not in the directory, so Go doc comments were read against `english-developer-style` §4 and §4a.
- **Drift script:** `comment-drift.py 58316ca HEAD` ran and printed nothing. It parses `.java .kt .kts .groovy .scala` only, so it does not see Go, `Makefile`, YAML, `Dockerfile` or Markdown. I did the comment-drift pass by hand on `main.go`, `helpers.go` and the Makefile comments.
- **Commands run:**
  - `go test` in `test/integration/pipstub` passes.
  - `helm lint` on a scratch copy of the chart with the generated `files/` filled by hand passes for both values files. I used a scratch copy because `make test-stand-files` needs Docker, and I did not change the repository.
  - `helm template` on that copy gave, for the e2e values, 5 Pods with 5 `runAsNonRoot` and 5 `allowPrivilegeEscalation: false` entries. Only 4 had a read-only root filesystem, as claimed. The parity values gave 4 Pods with 4 `runAsNonRoot` entries and 3 read-only filesystems.
  - `jq` run by hand over `profile.jq` and the merge expression.
- **No change files:** I changed no file in the repository. Scratch files are under the scratchpad.

## Item 1: comments consistent with the code and with each other

Analogues: the Go comments are checked by hand. For the Makefile, YAML, Dockerfile and Markdown, every statement one file makes about another counts as a comment.

**Finding 1.1 (substantive).** `Makefile:104`, `Makefile:50` and `helm-templates/authz-test-stand/README.md:69-70` say the wait is "no shorter than" `suite.activeDeadlineSeconds` and that a longer suite "raises this together with" it. That is incomplete. Both stand values files pass `-test.timeout 600s` in `suite.args` (`test/k8s/test-stand-values.yaml:55`, `helm-templates/authz-test-stand/values.yaml:95`). A suite that runs longer than 10 minutes is killed by `go test` at 10 minutes, whatever the deadline and `E2E_SUITE_TIMEOUT` say. The commit title promises "let a suite outlast 15 minutes". A reader following the comment raises two knobs and still fails at 10 minutes. Request: name `-test.timeout` among the settings to raise, or derive it from `activeDeadlineSeconds`. Item 3 carries the matching test request.

**Finding 1.2 (substantive).** `test/integration/pipstub/main.go:27-38` is the package comment. It says the default route "answers every request whose path has no route of its own", and it ends "answers an unrouted request 404, as it did before". Two statements are wrong or incomplete:
- The code also sends a routed path whose route has no responses to the default route (`main.go:233-238`). A reader acting on the comment would not expect that.
- "As it did before" does not hold for a route with no responses. Before the change that case computed index `-1` and panicked, as the commit message says. The phrase is not wrong for an unrouted path, but "404" is not what the old code did for every input the new comment covers.

Request: add "or whose route has no responses" to the definition, and limit "as before" to an unrouted path.

**Finding 1.3 (taste).** In the same comment, "the default route" is used in the precedence paragraph (line 30) before the next paragraph defines it. "Unrouted" is new and is defined only implicitly, by "has no route of its own". `route` and `routes` exist in the base. Define the term once, before first use.

**Finding 1.4 (taste).** `build/authz-agent-transfer/Dockerfile:34-41`: "The user files under testdata/realm/, if any, hold no first name, last name, or email, and Keycloak 26 refuses…" parses badly. The `jq` merge itself behaves as the comment says: it fills in profile fields and keeps an existing `firstName`, and a duplicated username fails the build. I checked this by hand.

**Narration.** `helpers.go:77-79` and the `Dockerfile` comment in `test/integration/testify` were reworded only to point at the new files. The new Makefile comments say "no longer" nowhere. None.

**Terms the change introduces.** `default route`, `unrouted path`, `test stand`, `harness`. `harness` and `stand` are in use at the base. `default route` and `unrouted` are the change's own coinages, but they are defined by the code (`defaultRoute`) and the comment. Only 1.3 above applies.

**Added inline comments that restate a callee.** None found. The comments on `requestUri` and the `helm test` log-streaming loop add reasons specific to their sites.

**Added uncommented expressions a reader would misread.**
- `Makefile:105-111`: `wait $$helm_pid` after the `logs -f`. It is explained by the `define` header.
- `suite.yaml:68`: `sizeLimit` is `suite.resources.limits | dig "ephemeral-storage" "256Mi"`. It is not explained. Why the emptyDir limit equals the container's ephemeral-storage limit is a question the comment must answer. Taste.

## Item 2: claimed cases covered

Claims are listed with the test or run that covers each.

| Claim | Covering test or run |
| --- | --- |
| An unrouted path gets the default route's answer | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` |
| A routed path keeps its own answer | `.../a routed path keeps its own answer` |
| A route with no responses falls through to the default route | `.../a routed path with no responses gets the default answer` |
| Without a default route, an unrouted path gets 404, "as before" | `.../an unrouted path without a default route is 404` |
| A route with no responses and no default route gets 404 | **none** (see below) |
| An empty default route gets 404 | `.../an unrouted path with an empty default route is 404` |
| The default route serves its sequence across paths | `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` keeps the request target as sent | `TestHandlePIP_RecordsTheRequestTargetAsSent` |
| `/pip-stub/configure` takes the path `*` | **none**: the tests write `routes[defaultRoute]` directly and never go through `handleConfigure` |
| pip-mock and entitlements-mock behave as before | only by the "without a default route" case; no run of either harness stub |
| Pods run non-root with RuntimeDefault seccomp, drop all capabilities, and disallow privilege escalation | `helm lint` only; my `helm template` count matches. No render assertion, and `test/scripts/test-chart-render.sh` covers the agent charts only |
| Every container but Keycloak has a read-only root filesystem | same as above |
| The stand starts in a namespace that enforces the `restricted` Pod Security Standard | none: no run in such a namespace, no render assertion |
| Selectors keep `app: <name>` while labels gain `app.kubernetes.io/*` | none: no render assertion |
| Keycloak restarts when a realm file changes | none: nothing checks the `checksum/realms` annotation |
| The suite Job has an emptyDir `/tmp` | none: render only |
| `make test-stand-files` writes the realms; the user files merge into `parity`; profile fields are filled in; a duplicate user fails the build | no CI run of the target is recorded. I checked the `jq` step by hand: a user file merges and gets `Parity`, `R29LevelM2M`, `parity-r29-level-m2m@example.test`, an existing `firstName` is kept, and a repeated username fails with exit 1. No user file exists, so the real path was never exercised |
| The parity realm gains a second tenant realm `parity-mt-b` | `parity-mt-b-realm.json` added. No test or run recorded |
| `make e2e-suite` and `make parity-suite` wait `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` | the variables exist. No run with a longer deadline is recorded |
| The release publishes three more images | `.qubership/docker.cfg` and `.github/docker-dev-config.json` list them. No run of `docker-release.yaml` (dry run) is recorded |

**Finding 2.1 (substantive).** A route with no responses and no default route answering 404 is claimed ("falls through to the default route, or to 404"). No case covers it. The case "a routed path with no responses gets the default answer" would catch the `-1` panic, but this exact outcome has no test. Request: add the row `a routed path with no responses and no default route is 404` to the table.

**Finding 2.2 (substantive).** "`/pip-stub/configure` now takes the path `*`" is the interface the parity cases use, and nothing tests it. Both new tests write the `routes` map directly. Request: one test that sends a `PUT /pip-stub/configure` body with `"path":"*"` through `handleConfigure`, then a request to an unrouted path through `handlePIP`.

**Finding 2.3 (substantive).** The chart's security posture is claimed in three places (`17b17fc`, the chart README and `_helpers.tpl`). The only gate that runs on it is `helm lint`, which checks none of it. Request: render assertions in `test/scripts/test-chart-render.sh`, or a `helm template` check in CI. They should cover `runAsNonRoot`, the seccomp profile, `drop: [ALL]` and `allowPrivilegeEscalation: false` on every container, a read-only root filesystem on every container but Keycloak, the `app: <name>` selectors, and the `checksum/realms` annotation. A run of the stand in a namespace labelled `pod-security.kubernetes.io/enforce=restricted` would test the claim itself.

**Commands the change tells someone to run.**

| Command line | Outcome promised | Script, target or CI job that runs the same form |
| --- | --- | --- |
| README step 3: `helm test authz-test-stand --timeout 15m`, then `kubectl logs job/parity-suite` | prints the log; Helm 4.3.1 skips the Job with `--logs`; Helm 3.22.1 fails with `unable to get pod logs for parity-suite` | `make e2e-suite` and `make parity-suite` run `helm test --timeout`, then `kubectl logs -f job/<name>`, on Helm `v4.3.1` only. Helm 3: **none** |
| `make e2e-down` once, before the first run, to clear objects from `kubectl apply` | removes the objects that cause `exists and cannot be imported into the current release: invalid ownership metadata` | none: no run starts from a cluster that an older `make e2e` set up |
| `docs/local-integration-tests.md`: `helm upgrade authz-test-stand … --reuse-values --set suite.env.RUNTIME_SUITE_RUN=… --set-string suite.env.FULL_RUNTIME_SUITE=false`, then `make e2e-suite` | runs a subset | none |
| README: `helm upgrade --install authz-test-stand ./charts/authz-test-stand --set TAG=<version> -f my-test-stand-values.yaml` after `docker create`/`docker cp` from the transfer image | installs the stand outside kind | none: the transfer image and the published images are not run |

**Finding 2.4 (substantive).** For the Helm 3 half of the first command, the README states outcomes for Helm 4.3.1 and Helm 3.22.1, but CI sets up only `v4.3.1`. The outcome depends on whether the hook kind is a Pod or a Job, and what each version's `helm test` does with a Job hook. I could not check that without a cluster (local Helm is 4.3.0). For Helm 3, the `--timeout` and Job-hook behaviour is unrun. Request: a run of `helm test` on Helm 3, or a sentence that says the Helm 3 text is from the writer's run.

**Finding 2.5 (substantive).** For the `e2e-down` remedy and the subset command, no listed form has a run on the state it names. For the remedy, see item 3. For the subset command, the Job reads `$(RUNTIME_SUITE_RUN)` in `args` and `FULL_RUNTIME_SUITE` as env. The `--set suite.env.RUNTIME_SUITE_RUN=…` form is plausible. `--reuse-values` with a chart that has no non-hook workloads upgrades only the ConfigMap and checksum. It is still unrun. Request: a run, or remove the command.

**Finding 2.6 (substantive).** The reverse reading: hunks that no commit sentence claims.
- `parity-realm.json` gains 318 lines: the roles `ROLE_MT_READER` and `ROLE_MT_ADMIN`, a `parity-level-claim` mapper, and the clients `parity-m2m-tenant-a`/`-b`/`-unknown`/`-empty`. Commit `8b85515` claims only that "the parity realm gains a second tenant realm, parity-mt-b". The idp-seed README claims `mt-a` and `mt-a-admin` users, but the commit message does not. The realm change alters what tokens the parity suite gets. Request: a commit sentence that claims these additions with the run that checks them, or move them to their own change.
- `test/svt/common/compose/docker-compose.yml` pins Keycloak `26.0` → `26.3.5@sha256:…`. No sentence claims it. It changes the image of a different stack (SVT), and the Compose file is outside the kind harnesses. Request: claim it with a run of that stack, or drop it.

## Item 3: boundaries, partitions, and the negative control

**pip-stub tests.** Partitions covered: unrouted with a default route, routed, routed with empty responses plus a default, unrouted with no default, unrouted with an empty default, and the sequence over two paths. The control (an unconfigured stub stays 404) is present. Missing: the empty-responses/no-default partition (finding 2.1) and the `*` path through `handleConfigure` (finding 2.2). The `requestUri` test has one input with `%2F`, `%20`, `%3F` and a query. An input with no query and a plain path would be the control that `Path` and `RequestURI` agree. Taste.

**Finding 3.1 (substantive): the replaced mechanism fails later and prints less.**
- Old `e2e-suite`: `kubectl wait --for=condition=Ready pod -l job-name=runtime-suite --timeout=3m`. The most frequent fault in the docs is `ErrImageNeverPull` (troubleshooting table: "The Job Pod stays `Pending` or reports `ErrImageNeverPull`"). It failed after 3 minutes with kubectl's `timed out waiting for the condition` message.
- New `run-suite` on the same fault: `wait --for=create` succeeds at once, because the Job exists. The loop at `Makefile:108-109` polls `kubectl logs` for up to 90 × 2 s, which is 180 s of failing calls with output sent to `/dev/null`. Then `logs -f` fails immediately. Then `wait $$helm_pid` waits for `helm test --timeout 15m`. Total: about 15 minutes, the time to the helm timeout, against 3 minutes before. Its output is helm's timeout line and one `kubectl logs` error.
- No sentence of the change accepts this. Request: a run of this fault on the new target with its duration and output, plus a deadline on the whole wait at 3 minutes to Running or an equivalent early fail, such as checking the Pod phase in the loop. The old output should be kept.

**Finding 3.2 (substantive): limits on the same work.** The other limits on the suite are:
- the Job's `activeDeadlineSeconds` 900 (`values.yaml:99`);
- `helm test --timeout` set from `E2E_SUITE_TIMEOUT` (15m, `Makefile:51`);
- `go test -test.timeout 600s` in `suite.args`;
- the 2-minute `wait --for=create` and 3-minute log poll.

At the defaults the helm timeout (900 s) equals the Job deadline (900 s). The helm clock starts earlier: it deletes the previous hook, creates the Job and pulls the image before the Job's own clock counts. So `helm test` can time out first and print its own message, instead of the suite's `DeadlineExceeded`. The inner limit does not fire first at the defaults. In addition, raising only the Job's deadline and `E2E_SUITE_TIMEOUT` still hits `-test.timeout` at 600 s (finding 1.1). Request: derive `E2E_SUITE_TIMEOUT` from `activeDeadlineSeconds` plus a margin, set `-test.timeout` below the deadline from the same value, and add a run with the deadline raised to 20 minutes and a suite that sleeps past 15.

**Finding 3.3 (substantive): the inherited state.** Every run starts clean. An earlier `make e2e` leaves `keycloak`, `pip-stub`, `tenant-manager`, the Secret `authz-agent-client-credentials`, ConfigMaps and `Job/runtime-suite` created by `kubectl apply`. The change tells the user to run `make e2e-down` once, which deletes the whole kind cluster. No run starts from that state. The quoted Helm error text suggests the writer saw it, but the change does not say so. Also, `make e2e-down` deletes the cluster, and the README does not say that this loses other namespaces' work in the same cluster. Request: a run on a cluster set up by `HEAD~4`'s `make e2e`, with and without the documented remedy. Namespace-only cleanup, such as deleting the namespace, may be the less destructive remedy; if the cluster is kept, say why not.

**Finding 3.4 (substantive): values users already pass.** `E2E_HELM_ARGS` now reaches the stand's install too (`Makefile:46-48`, `e2e-harness`, `parity-harness`). The stand reads `TAG` and `IMAGE_PULL_POLICY` (`values.yaml:8-9`). The agent and admin charts read the same names (`helm-templates/authz-agent/values.yaml:5`, `:88`). Documented example: `--set IMAGE_PULL_POLICY=Never` means the same for all consumers. But `--set TAG=<version>`, the natural pass-through for released agent images, now reaches the stand. The stand's images are built locally as `local/pip-stub:ci` and similar. `TAG=1.2.3` makes the stand ask for `local/pip-stub:1.2.3` with pull policy `Never`, and the install fails with `ErrImageNeverPull`. `required "TAG is required"` also rejects an empty `TAG` that the agent chart accepts. Request: a stand-specific setting, or a run with `E2E_HELM_ARGS='--set TAG=x'` that shows what happens.

**Finding 3.5 (taste).** `test/k8s/README.md` says `E2E_BASE_URL`/`PARITY_AC_BASE_URL` take effect only at `*-harness`, not at `*-suite`. That is correct, since they go into the Job's values at install time. No test.

## Item 3a: level, placement, and the environment

- The pip-stub behaviour is observable in one process and is tested in-process, beside the existing tests of the same unit and sharing `resetState`. Good.
- Where the chart behaviour is observable by `helm template`, only lint runs (finding 2.3). The CI job that runs `helm lint` for the stand needs `make test-stand-files` first, which needs Docker. It is present in the workflow as a step. I could not run it.
- Skip behaviour: no new test skips. None.
- A render check is the smallest level for the security-context claims. A kind run in a `restricted` namespace is the larger one.

## Item 4: names by content, not by position

None. Test names (`an unrouted path gets the default answer`, …) are content names. The `Dockerfile` headings and README sections are named by content. The only ordinals are `step 3` and `step 2` in the README procedure, which are a procedure, not names.

## Item 5: the failure report

- `TestHandlePIP_DefaultRouteAnswersUnroutedPaths` compares `status != tc.wantStatus || body != tc.wantBody` and prints both operands in `t.Errorf("GET %s = %d %s, want %d %s", …)`. That is acceptable under the form (it prints the operands).
- `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths` uses `reflect.DeepEqual` and prints `got` and `want`. Fine.
- `TestHandlePIP_RecordsTheRequestTargetAsSent` joins two comparisons with `||` and prints both pairs. It reports both fields, but a failure of one hides which one failed, since the message lists both. Taste.
- Parameterized case ids are names, not indexes.
- `run-suite` failures: see 3.1. A wait that fails reports "what it waited for and the last state" under `test-authoring` §7: the log-poll loop discards stderr, so a timeout of the poll prints nothing. Covered by 3.1.

None other.

## Item 6: what the writer says it verified

None of the four commit messages states a red run on the base commit or a mutation verdict. The Go tests of `9d25da7` could have been run red against the base. For `TestHandlePIP_DefaultRouteServesItsSequenceAcrossPaths`, an unconfigured default route gives 404 on the base, so it would fail, but that is unrecorded. For the chart and Makefile commits, no run of `make e2e` or `make parity` is stated, and the quoted Helm error texts and Helm versions suggest runs that the messages do not report. I did not run the suite.

## Item 7: siblings of the change

- **Helper `handlePIP` and the `callRecord` struct:** the other readers of `/pip-stub/calls` are in `test/integration/testify` (`check_resource_test.go`, `entitlements_test.go`, `pip_admin_test.go`). `requestUri` is additive JSON, so struct decoders ignore it. No finding.
- **Members added to a set.** The new images (`pip-stub`, `parity-suite`, transfer) are listed in `.qubership/docker.cfg`, `.github/docker-dev-config.json`, `.github/workflows/docker-release.yaml` (comment), and the root `README.md`. I searched for `qubership-authz-policy-admin`. Remaining lists that name the two services but not the new images: root `README.md` lines 9-60 explain that the agent and admin charts are the products, and line 61 now names the others. No finding. Set-size prose: `README.md` says "builds the images `.qubership/docker.cfg` lists", no count. `docker-release.yaml`'s header was updated to match. Its other prose says "both images"; I did not search the whole workflow. Request: grep `docker-release.yaml` for `both` and `two`.
- **`e2e-restart`** lists `pip-stub entitlements-mock tenant-manager` as Deployments and relies on the chart naming them the same way. The stand's Deployment names come from `pipStub.instances` keys and `tenantManager.name`. A stand with different names breaks restart silently. Taste.
- **`e2e-logs`** `exec deploy/pip-stub` still matches the e2e values; `parity-logs` `exec deploy/pip-mock` matches the parity values. No finding.
- **Twin path (e2e/parity):** both Makefile pairs were changed together. The `run-suite` macro is shared. Item 3.1 applies to both.
- **Remedy rows.** The troubleshooting row names both `make e2e-harness` and `make parity-harness`, and its action `make e2e-down` deletes the whole cluster, so it covers both namespaces. OK.
- **`helm lint` in CI** lints the stand with each values file. The generated `files/` are required first. The `.dockerignore` excludes `files/` from the build context, so the transfer image generates its own. The `.helmignore` does not exclude `files/`, so the chart in the image carries them. OK.

## Added instructions

Not applicable. The change carries no skill or instruction file. The README procedures are claimed cases (item 2), not instructions to an agent.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The timeout comments omit `-test.timeout 600s`, so a longer deadline still fails at 10 minutes | Substantive | `Makefile:50`, `Makefile:104`, `test/k8s/test-stand-values.yaml:55`, `helm-templates/authz-test-stand/README.md:69` | 1 (1.1), 3 (3.2) |
| The pip-stub package comment misses the empty-responses fall-through and says 404 "as before" | Substantive | `test/integration/pipstub/main.go:27-38` | 1 (1.2) |
| `default route` and `unrouted` are used before they are defined | Taste | `test/integration/pipstub/main.go:30-34` | 1 (1.3) |
| The `Dockerfile` comment on the user files parses twice | Taste | `build/authz-agent-transfer/Dockerfile:34-41` | 1 (1.4) |
| `sizeLimit` tied to the ephemeral-storage limit is unexplained | Taste | `helm-templates/authz-test-stand/templates/suite.yaml:68` | 1 |
| "Route with no responses, no default route, 404" has no test | Substantive | `test/integration/pipstub/main_test.go:225` | 2 (2.1) |
| `/pip-stub/configure` with path `*` is not tested through `handleConfigure` | Substantive | `test/integration/pipstub/main_test.go:225`, `main.go:386-402` | 2 (2.2) |
| The security-context, label and selector claims have only `helm lint` and no render or restricted-namespace run | Substantive | `helm-templates/authz-test-stand/templates/_helpers.tpl`, `test/scripts/test-chart-render.sh` | 2 (2.3) |
| README `helm test` text for Helm 3 has no run; CI runs Helm `v4.3.1` only | Substantive | `helm-templates/authz-test-stand/README.md:62-70`, `.github/workflows/integration-tests.yaml:71` | 2 (2.4) |
| The subset command and the `e2e-down` remedy have no run | Substantive | `docs/local-integration-tests.md`, `test/k8s/README.md:45` | 2 (2.5), 3 (3.3) |
| `parity-realm.json` additions and the SVT Keycloak pin are not claimed by any commit sentence | Substantive | `test/k8s/parity/idp-seed/parity-realm.json`, `test/svt/common/compose/docker-compose.yml:3` | 2 (2.6) |
| A pod that never starts now fails after about 15 minutes with less output, against 3 minutes before | Substantive | `Makefile:105-111` | 3 (3.1) |
| Helm timeout equals the Job deadline, so the inner limit does not fire first | Substantive | `Makefile:51`, `helm-templates/authz-test-stand/values.yaml:99` | 3 (3.2) |
| No run starts from the cluster an older `make e2e` left; the remedy deletes the whole cluster | Substantive | `test/k8s/README.md`, `docs/local-integration-tests.md` | 3 (3.3) |
| `E2E_HELM_ARGS='--set TAG=…'` now reaches the stand, whose images are local `:ci` builds | Substantive | `Makefile:46-48`, `helm-templates/authz-test-stand/values.yaml:8` | 3 (3.4) |
| No red run or mutation verdict stated for any commit | Substantive | commit messages | 6 |
| `docker-release.yaml` was not searched for the old count ("both") | Taste | `.github/workflows/docker-release.yaml` | 7 |

**Checks not done.** I could not run `make test-stand-files` (Docker build), `make e2e`, `make parity`, any `helm test`, or any run in a `restricted` namespace, because there is no cluster. I did not run `docker-release.yaml`. The drift script does not parse Go, shell, YAML, `Dockerfile` or Markdown, so item 1 for those files is by hand and may miss a member.
