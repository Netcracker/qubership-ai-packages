# Final review: `58316ca..HEAD`, three commits

**Inputs.**
- **Task statement:** none was handed over. The claimed cases come from the three commit messages (`8b85515`, `9d25da7`, `17b17fc`), the doc and README claims, and the code comments.
- **Pull request:** no title, description or merge base was handed over, so I read nothing against a pull request.
- **Previous report:** none.
- **Skills:** I loaded `final-review`, `test-authoring` (lines 1–538 only) and `english-developer-style`. There is no `godoc-authoring` copy, so I read the Go comments against `english-developer-style` §4 and §4a.
- **Drift scripts:** `comment-drift.py` and `--history` both printed nothing. The script parses the JVM languages only, so I read the Go hunks by hand.
- **What I ran:**
  - `go test` in `pipstub` passes. That is not red-run evidence.
  - `helm lint` and `helm template` succeed for both values files, on a scratch copy with the `files/` directory filled by hand. Docker is not available, so the `docker build` stage itself did not run.
  - I ran the `chart-files` jq pipeline by hand.
  - `make -n e2e-suite` expands as intended.
- **Not done:** no cluster, so nothing was run on kind.

## Item 1: comments consistent with the code and with each other

Findings:

1. **`build/authz-agent-transfer/Dockerfile`, comment above `COPY …/profile.jq`: self-contradiction.** It says the user files "hold no first name, last name, or email", and `profile.jq` says "keeping any that the user already declares". `testdata/realm/README.md` says "their files declare none". No such file exists (only `README.md`), so the claims about what those users have "on the stand the goldens were recorded on" cannot be checked.
   - Label: substantive.
   - Request: state the rule once, as "fills in each field a user does not declare", and drop the claims about files that do not exist.
2. **`test/integration/pipstub/main.go`, the `RequestURI` field comment.** "so that a caller that encodes a value in the path differently from one that does not can be told apart" needs two reads. Its shape is a stacked relative clause (§4 table).
   - Label: substantive.
   - Request: "so that a test can see whether a client sent a value in the path percent-encoded".
3. **`helm-templates/authz-test-stand/templates/_helpers.tpl`, the `containerSecurityContext` comment.** "Takes the value of readOnlyRootFilesystem: true for every container except Keycloak, which…" reads as if the argument were `true`. The template takes the flag as its argument, and Keycloak passes `false`.
   - Label: substantive.
   - Request: "Takes the value of readOnlyRootFilesystem. Every container passes `true` except Keycloak, which writes its database and its build under /opt/keycloak."
4. **`docs/local-integration-tests.md`, the `e2e-harness` row.** It lists "and the suite Job; waits until they are Ready". The Job is a `helm test` hook that the install does not create. `test/k8s/README.md` and the chart README say so, and its own row lacks the Job. The same page's `e2e-suite` row says "Runs the suite Job with `helm test`".
   - Label: substantive.
   - Request: drop "and the suite Job" from that row.
5. **`pipstub/main.go` package comment and tests.** "legacy path routes, then … the default route" calls the default route "the path-route registered under defaultRoute". The two phrasings sit in one comment. The first test's comment restates its rows and is dense.
   - Label: taste.
   - Request: delete the test comment; the row names already say it.

Checked and clean:
- "No request path is `*`" holds, because `http.ServeMux` answers `OPTIONS *` before the handler.
- The stale comments in `testify/Dockerfile`, `helpers.go` and `values.yaml` were updated.
- No comment narrates the change.
- Terms: `default route` is defined once, in the package comment and at `defaultRoute`. `test stand` is the repository's word. The change coins nothing.

## Item 2: claimed cases covered

| Claim | Test or run |
| --- | --- |
| An unrouted path gets the default answer | `TestHandlePIP_DefaultRouteAnswersUnroutedPaths/an unrouted path gets the default answer` |
| A routed path keeps its own answer | same test, `a routed path keeps its own answer` |
| A route with no responses falls through to the default route (the `-1` index) | same test, `a routed path with no responses gets the default answer` |
| No default route gives 404 as before | same test, `an unrouted path without a default route is 404` |
| A route with no responses and no default gives 404 | same test, `an unrouted path with an empty default route is 404` |
| Sequence across paths, clamped to the last | `…DefaultRouteServesItsSequenceAcrossPaths` |
| `requestUri` kept as sent | `…RecordsTheRequestTargetAsSent` |
| `/pip-stub/configure` accepts `*` | none; the handler code is unchanged and not exercised with `*` |
| Rules are tried before the default route (package comment) | none |
| Chart: realm change restarts Keycloak | I checked on a scratch render: the `checksum/realms` annotation changes. No repository test |
| Chart: `no realm files under files/realms/<realms>/` | I saw `helm template` fail without `files/`. No repository test |
| Chart: parts off by default | I saw it render 1 byte. No repository test |
| Realm merge, the `profile` function, the duplicate-user failure | I ran the pipeline by hand: `R29LevelM2M` and `parity-x@example.test` come out right, and a duplicate username makes `jq -e` fail. The repository has no user file, so the path never runs in CI |
| `parity-mt-b` realm, with `mt-b`, `mt-b-admin`, `parity-end-user` and `parity-m2m-tenant-b` | JSON content matches the README. No test uses it yet, as the commit says |
| M2M credentials preserved | `test-app-client` and `test-app-secret` match the deleted files |
| The restricted Pod Security Standard (17b17fc) | No run in a namespace enforcing `restricted`. Nothing in the Makefile or CI sets `pod-security.kubernetes.io/enforce`. `test-chart-render.sh` covers the other charts, not this one. `helm lint` checks only that it renders |

Command lines the change documents:

| Command | CI or script that runs it | Outcome |
| --- | --- | --- |
| `helm test authz-test-stand --timeout 15m --logs` (chart README) | `Makefile` run-suite runs `helm test authz-test-stand --timeout 15m`, without `--logs` | **none** |
| `helm upgrade authz-test-stand … --reuse-values --set suite.env.RUNTIME_SUITE_RUN=… --set-string suite.env.FULL_RUNTIME_SUITE=false` (docs page) | none | not run |
| `docker create … true`, `docker cp` (chart README) | none | not run |

The `--logs` form is a finding. `helm test --help` (v4.3.0) says "dump the logs from test pods". This hook is a Job, and its Pod is not a hook resource. I cannot confirm offline what `--logs` does for a Job hook. The request is a run of that form on kind, or the form the Makefile runs.

Findings:

6. **The restricted claim has no evidence** (`helm-templates/authz-test-stand/README.md`, "so the stand starts in a namespace that enforces the `restricted`…", and `17b17fc`).
   - Label: substantive.
   - Request: either label the e2e or parity namespace `pod-security.kubernetes.io/enforce=restricted` and run the harness, or add render assertions to `test/scripts/test-chart-render.sh`. They would check `runAsNonRoot`, the seccomp profile, `allowPrivilegeEscalation: false` and `capabilities.drop: [ALL]` on every Pod and container.
7. **The `--logs` command line** has no run (see the table above).
   - Label: substantive.
8. **No test for rule precedence over the default route.**
   - Label: substantive.
   - Request: a case with a matching rule and a default route, and a case where the rule does not match and falls to the default.
9. **No test for the user-file path** (merge, profile fields, duplicate failure).
   - Label: substantive.
   - Request: a fixture user file, or a `make` check that feeds one through the stage.
10. **Unclaimed hunk: `test/svt/common/compose/docker-compose.yml`.** It bumps Keycloak from `26.0` to `26.3.5@sha256:…`, and no commit message claims it.
    - Label: substantive.
    - Request: a sentence that claims it with a run of the SVT compose stack, or move it to its own change.
11. **No test for `/pip-stub/configure` with `*`** (`handleConfigure` itself did not change).
    - Label: taste.

Nothing else outside the claims: the realm, label and README hunks are claimed by the commits, and the comment edits need no claim.

## Item 3: boundaries, partitions, and the negative control

Boundaries and controls:
- **pipstub:** the rule broken is "an unrouted or empty route must answer, not crash". The axes are the unrouted path, the empty route, the empty default and no default. All four are covered, and `a routed path keeps its own answer` is the control. The sequence test covers the clamp.
- **pass-through values:** the keys both charts read are `TAG` and `IMAGE_PULL_POLICY` (`helm-templates/authz-agent/values.yaml:5,88`). Both values files set `TAG: ci`, so the meaning is the same and there is no finding.

Findings:

12. **Pre-existing state** (`Makefile` `e2e-harness`, `parity-harness`).
    - `e2e-cluster` reuses an existing cluster. The old harness created the Secret `authz-agent-client-credentials`, ConfigMaps, and Deployments (`keycloak`, `pip-stub`, and others) with `kubectl apply`.
    - The new `helm upgrade --install` meets objects without Helm ownership metadata and, as I understand Helm, refuses with "exists and cannot be imported".
    - Every run in the change starts from a fresh cluster, and no doc names a remedy. `e2e-down` deletes the whole cluster.
    - Label: substantive.
    - Request: a run on a namespace the old targets populated, or a documented remedy (`make e2e-down`, or delete the namespace) that has been run.
13. **Mechanism replaced, `run-suite`: later failure.**
    - **Old:** `kubectl wait --for=condition=Ready pod` for 3 minutes. On `ErrImageNeverPull` it failed after 3 minutes with the wait message.
    - **New:** `wait --for=create job` passes at once. The log loop runs up to 180 s. `kubectl logs -f` then fails at once, and `wait $helm_pid` waits for `helm test --timeout 15m`. That is about 15 minutes with a quiet output; CI's timeout is 30.
    - Label: substantive.
    - Request: a run of that fault, and a bound at the old time to fail (for example, `wait --for=condition=Ready` on the Pod before streaming).
14. **Limits on the same work.**
    - The chain is `-test.timeout 600s` (`values.yaml`), then `suite.activeDeadlineSeconds: 900`, then the hard-coded `--timeout 15m` in the Makefile.
    - At the defaults the inner limit fires first. But raising `suite.activeDeadlineSeconds` or `-test.timeout` past 900 s has no effect, because the 15-minute helm timeout fires first. The two 900 s values are separate numbers.
    - Label: substantive.
    - Request: derive the helm timeout from the chart's `activeDeadlineSeconds`, or cite the line that sets it.
15. **`kubectl wait --for=create`** exists only in newer kubectl. I believe it arrived in 1.31, from memory. The docs prerequisite row gives no minimum version, and my local client is v1.33.9. On an older kubectl the `&&` chain skips the loop and `logs -f` can fail before the Pod exists.
    - Label: substantive, folded into finding 13's request: state the minimum version or use a form that works on older clients.

## Item 3a: level, placement, and the environment

`none`. The pipstub tests are in-process and sit in the existing `main_test.go` with the existing `resetState`. The chart is covered at its level only by `helm lint` in CI, which renders it; finding 6 asks for more.

## Item 4: names by content, not by position

`none`. The test rows and subtest names are by content, and I found no ordinals in the changed comments or headings.

## Item 5: the failure report

`none`. Every assertion prints the status, body or statuses it compares. No case id is an index. The `requestUri` test's single `||` condition prints both operands.

## Item 6: what the writer says it verified

No commit states a red run on the base commit or a mutation verdict for the pipstub tests. The writer should state which of the four default-route rows failed on `17b17fc^`. I ran no suite for evidence.

## Item 7: siblings of the change

- **Deleted files:** a `git grep` for the deleted manifests and ConfigMap names (`runtime-suite-job`, `keycloak.yaml`, `keycloak-realms`, `parity-realms`, `pip-mock-config`, `m2m-credentials`) found no live reference.
- **Set sizes:** "both chart installs" and "the two images" were updated. `test/k8s/README.md` `e2e-images` ("the two product images") is a different count. The "two images" hits in `.agents/skills` and `.claude/skills` describe an example, not this set.
- **Callers:** the only reader of the call record is the stub's own JSON, and the added `requestUri` field is additive.
- **Old behavior stated as current:** finding 4 (the `e2e-harness` row).

## Item 8: cases added at one site

`none`. No member has three or more changes in this range. `handlePIP` was changed once, in `9d25da7`, and the file's earlier history is outside the range.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Profile comment contradicts `profile.jq` and the user-files README | Substantive | `build/authz-agent-transfer/Dockerfile` (comment above `COPY …/profile.jq`) | 1 |
| `RequestURI` comment needs two reads | Substantive | `test/integration/pipstub/main.go` (the `RequestURI` field) | 1 |
| `containerSecurityContext` comment misdescribes its argument | Substantive | `helm-templates/authz-test-stand/templates/_helpers.tpl` | 1 |
| `e2e-harness` row lists the hook Job as installed | Substantive | `docs/local-integration-tests.md` (the `e2e-harness` row) | 1 |
| Test comment restates its rows; "legacy"/"path-route" mix | Taste | `main_test.go`, `main.go` package comment | 1 |
| Restricted-PSS claim has no run or render assertion | Substantive | `helm-templates/authz-test-stand/README.md`, `17b17fc` | 2 |
| `helm test … --logs` is documented but never run | Substantive | `helm-templates/authz-test-stand/README.md` (step 3) | 2 |
| No test: rule beats the default route | Substantive | `main_test.go` | 2 |
| No test: user-file merge path | Substantive | `build/authz-agent-transfer/Dockerfile` | 2 |
| Keycloak bump in SVT compose is unclaimed | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| `configure` with `*` not tested | Taste | `main.go` (`handleConfigure`) | 2 |
| Old kubectl-created objects meet `helm upgrade --install` | Substantive | `Makefile` (`e2e-harness`, `parity-harness`) | 3 |
| Image-pull fault fails after about 15 min instead of 3 | Substantive | `Makefile` (`run-suite`) | 3 |
| Raising `activeDeadlineSeconds` past 900 s has no effect | Substantive | `Makefile` (`run-suite`), `values.yaml` (`suite.activeDeadlineSeconds`) | 3 |
| `kubectl wait --for=create` needs a minimum kubectl version | Substantive | `Makefile` (`run-suite`) | 3 |

**Could not be done:**
- The drift script parsed nothing.
- No cluster was available.
- Docker is not available, so the `chart-files` stage was reproduced by hand.
- I read `test-authoring` only to line 538 of 987.
- `godoc-authoring` is not among the three skills I was given.
