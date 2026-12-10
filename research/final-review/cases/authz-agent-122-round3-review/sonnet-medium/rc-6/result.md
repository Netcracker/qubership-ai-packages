# Final review of `5dcb6be..HEAD` (commit `f3b64e0`)

Skills loaded from the given copies: `final-review`, with `english-developer-style` and `test-authoring` for citations. I did not change any file.

- **Task statement:** the three inline comments and the general comment. The commit message supplies further claims.
- **Drift script:** the call (`comment-drift.py 5dcb6be HEAD`) printed no members. The change touches a Makefile, a Dockerfile, YAML and Markdown, which the script does not parse.
- **Item analogues:** I used the §2a analogues for the docs and config parts. The Makefile and the Dockerfile are configuration, so items 1 and 3 apply as written.
- **Tests:** the change adds none.
- **Evidence I produced:**
  - I ran `make e2e-suite` with a fake `kubectl` whose `logs` always fails and a fake `helm` that sleeps. The target printed "The runtime-suite container did not start within 3 minutes:" and the Pod line. It killed helm and failed after 183 s, which is the claimed behavior.
  - I ran the new merge pipeline on sample files. These included `a b.json` and `b.json`, which sorted in path order. The space in the name survived. The output was deterministic.

## Item 1: comments consistent with the code and with each other

**Finding A (substantive):** the doc and comment claims at `docs/local-integration-tests.md:35,38,41-42` are not true as written.
- The prerequisites say "Docker 23.0 or later", "helm 3.14 or later; Helm 4 works too", and "The targets use no tool feature newer than these versions; kubectl and kind may be any version".
- Nothing in the repository sets or runs these floors. CI runs Helm v4.3.1 (`integration-tests.yaml`) and the current runner's Docker and kubectl. I have Helm 4.3.0 and kubectl 1.33 locally.
- Neither the commit message nor the docs say where 3.14 or 23.0 come from.
- Request: name the feature that sets each floor, or state the versions that were run. The commit title says "year-old tools". The claim stays unsupported until Helm 3.14 and a kubectl below 1.31 are run.

**Finding B (taste):** `Makefile:104-107` says a container "that has not started by then, for example on ErrImageNeverPull, will not". That holds for `ErrImageNeverPull`. It does not hold for a slow pull or a slow schedule.
- With a registry image and `--set IMAGE_PULL_POLICY=IfNotPresent` passed through `TEST_STAND_HELM_ARGS`, a pull that takes longer than 3 minutes now fails the target. The old target streamed nothing but passed.
- The 3 minutes is fixed and has no variable. I prefer "has not started by then is treated as stuck".
- Not a request.

**Narration:** the new comments contain no `now`, `no longer` or `used to`. The README and Makefile comments describe the current state.

**Terms:** the change coins none. `test stand`, `suite Job`, `checksum/realms` and `E2E_*` all exist at the base.

**Parse-twice sentences:** none.

**Doc-comment checklist:** there are no doc comments in the change. `docs/local-integration-tests.md:196` is accurate against `activeDeadlineSeconds: 900` in the chart's `values.yaml:99`.

## Item 2: claimed cases covered

| Claim | Covering run or test | Result |
| --- | --- | --- |
| Comment 1: Helm 4.3 and later print nothing, earlier fail | README text. CI pins v4.3.1, which matches the claim | Holds. The README text is consistent. |
| Comment 2: `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` listed in `test/k8s/README.md:69` and docs `:196` | Files | Holds |
| Comment 3: the row covers `make parity`, and the action reads "rerun `make e2e` or `make parity`" (`docs:193`) | Docs | Holds |
| kubectl below 1.31: the loop now works without `--for=create` | `make -n e2e-suite` shows the loop. I ran it with a fake kubectl that rejects `wait`. No real run on kubectl below 1.31 | Partly. See the listing below. |
| A Pod that never starts fails in about 3 minutes with the quoted text | My fake-binary run: 183 s, text exact, Pod line printed, helm killed | Holds. No repository test or CI job covers it. |
| `E2E_HELM_ARGS` no longer reaches the stand, which takes `TEST_STAND_HELM_ARGS` | `make -n e2e-harness parity-harness` shows `$(TEST_STAND_HELM_ARGS)` | Holds. No test. |
| Dockerfile: files sorted and NUL-separated | My sample run, not a Docker build | Partly. See Finding C. |
| SVT Keycloak back on 26.0 | One-line diff. No SVT run | Claimed in the message. See Finding D. |

**Commands the change tells someone to run, with the runner of the same form:**
- `make e2e-suite` and `make parity-suite` map to the CI jobs `kind-e2e` and `kind-parity`, which run the same Makefile targets.
- `make parity-suite PARITY_SUITE_TIMEOUT=5h30m` has no runner.
- `make e2e-down` followed by `make e2e` or `make parity` has no runner. It is the remedy, run from the state an older `make e2e` or `make parity` left. It is not run from that state anywhere.
- `docker build --output` (Docker 23.0) and `helm test` (Helm 3.14) each have only the CI form on one version, as in Finding A.

**Finding C (substantive):** the Dockerfile change is claimed, and it makes two claims that nothing here checks. `build/authz-agent-transfer/Dockerfile:43-45` runs `sort -z`, `xargs -0 -r` and `jq --slurpfile ... /dev/stdin` inside `alpine:3.22` (busybox).
- My sample ran with the host's tools, not busybox. I could not run `docker build` here.
- Nothing asserts the order of the merged users or the file-name-with-space case. `test/scripts/test-chart-render.sh` and `checksum/realms` do not cover the order.
- The pipeline has no `pipefail`. If `cat` fails mid-stream, `jq` still emits a realm with fewer users and exits 0. The uniqueness checks that follow (`jq -e ...unique`) cannot see missing users. Before, `$(find ...)` had the same weakness, so this is not a regression.
- Request: one `docker build --target chart-files` run on the new Dockerfile, and a check that `checksum/realms` is the same across two builds. A check that a file name with a space contributes its users would also do.

**Finding D (substantive):** `test/svt/common/compose/docker-compose.yml:3` goes from `26.3.5@sha256:...` to the unpinned `26.0`.
- The message claims the revert, but the revert drops the digest pin that `26.3.5` had.
- `26.0` was unpinned before `8b85515`, and `b7064c7` introduced it. If the repository pins images by digest, this is a regression of that policy.
- No SVT run is cited for `26.0`, though the bump claim says there was none for `26.3.5`.
- Request: restore a digest pin for `26.0`, or state that the stack was never pinned.

**Hunks beyond the claimed change, read the other way:**
- `README.md:59-61` and `.github/docs-for-publication-task.md:77` carry the general comment's claim.
- The README sentence says CI "publishes the two services", although `docker-dev-config.json` lists five components. This is taste: the next sentences say the release publishes the other three. Not a request.
- No unclaimed behavior hunk remains.

## Item 3: boundaries, partitions, and the negative control

**Pre-existing state:**
- The `exists and cannot be imported` row (`docs:193`) is covered for both targets. It names the remedy for the state an older run left. No run starts from that state.
- The Dockerfile change meets no leftover state (a `files/` directory is removed first).

**Values users already pass:** `E2E_HELM_ARGS` now reaches only the agent and `authz-policy-admin` charts.
- The test stand reads `TAG` and `IMAGE_PULL_POLICY`, so the split is correct.
- `TAG: ci` is also set in the product values files at `test/k8s/values.yaml:9` and `policy-admin-values.yaml:6`. The stand's own values files carry `TAG: ci` and `IMAGE_PULL_POLICY: Never`.
- A user who passed stand settings through `E2E_HELM_ARGS` silently loses them. That is the intended change, and the commit message states it under "User-visible".

**Replaced mechanism (`run-suite`):**

| Fault | Old | New |
| --- | --- | --- |
| Pod never starts (`ErrImageNeverPull`) | `wait --for=create` succeeds on kubectl 1.31 or later. The loop polls 3 minutes. `kubectl logs -f` fails. `wait $helm_pid` waits out the 15 minutes. | Fails after about 3 minutes (183 s measured). It prints the text and the Pod. |
| kubectl below 1.31 | `--for=create` rejected, `&&` skips the loop, no stream, result still correct | The loop runs. The log streams. |
| Slow but valid start (over 3 minutes) | Passed, with no stream | Fails (Finding B) |

- The worst case for one attempt is a `kubectl logs` that does not return when the API server stalls. It has no timeout, so the loop can run past 3 minutes (90 sleeps of 2 s plus the calls). The text says "within 3 minutes". Taste.
- The new mechanism fails sooner and prints more. This is not a finding.

**Limits on the same work:**

| Limit | Where set |
| --- | --- |
| `helm test --timeout` | `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`, default 15m (`Makefile:54-55`) |
| `suite.activeDeadlineSeconds` | 900 s (`helm-templates/authz-test-stand/values.yaml:99`), not overridden in the `test/k8s` values files |
| CI job | `timeout-minutes: 30` for `kind-e2e` (`:120`) and `kind-parity` (`:168`) |
| Start wait | 3 minutes, fixed in the target |

- The two suite limits are consistent at the defaults. The docs and README say to raise both together.
- Raising the variables makes the CI job's 30 minutes fire first. The example `PARITY_SUITE_TIMEOUT=5h30m` is a local one, but the docs row does not say so.
- That is not a finding for this change, because the example is for a local run.
- `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are no longer wrapped by `timeout-minutes` unless set; this is unchanged.

**Bug fixed (the old run-suite and the realm merge):**
- The rule the realm merge broke is a build output that is a function of its inputs. The axes are file order, file names with spaces, and an empty `users` directory.
- Nothing tests any axis (Finding C). `-r` and `--slurpfile` handle the empty case. I did not run it.
- The `run-suite` rule is that a suite that never starts fails fast with a message. Its axes are the container never starting, kubectl lacking `--for=create`, and a slow start.
- My run covered the first. No test covers the other two.

## Item 3a: level, placement, and the environment

- The behaviors are Makefile shell logic and a Dockerfile stage. They need a cluster or a Docker build and are not observable in one process. No in-process test is owed.
- Finding E (substantive): CI runs `make e2e-suite` only on the success path. No job reaches the new failure branch. A test of the branch needs a fake `kubectl` and `helm` as I used, which is cheap to add. Request: a script under `test/scripts/` that puts fakes on `PATH` and asserts the exit code and the first line. It would take 3 minutes unless the loop count is a variable. A `RUN_SUITE_START_TRIES` variable would make it testable, and would also answer Finding B. Without it, the request is a recorded run.
- Skips and the CI matrix are not touched.

## Item 4: names by content, not by position

none. I checked the new comments and docs rows. They name `E2E_SUITE_TIMEOUT`, `ErrImageNeverPull` and `e2e-down`, not positions.

## Item 5: the failure report

none. There are no assertions in the change. The failure message names the Job and prints the Pod listing.

## Item 6: what the writer says it verified

The change states no red run, no mutation verdict and no run of any claim: no Docker build, no Helm 3.14 run, no SVT run, no cluster run. I have said so rather than supplied it. My fake-binary run supports only the 3-minute claim.

## Item 7: siblings of the change

- **Helper `run-suite`:** two callers, `e2e-suite` and `parity-suite`. Both pass the same arguments, so the fix applies to both. `docs:196` names both targets.
- **New member `TEST_STAND_HELM_ARGS`:** I searched for `E2E_HELM_ARGS`. The files that name it are `Makefile` and `test/k8s/README.md`. CI never passes it. Both list the new variable.
- **New timeouts:** `docs/local-integration-tests.md` names them only in the troubleshooting row, not in a table of overrides. That doc has no such table.
- **Set size:** I searched `README.md` and `.github/docs-for-publication-task.md` for "both", "two" and "two-entry". `README.md:59` and `docs-for-publication-task.md:77` are fixed. No sentence still counts two components.
- **Remedy rows:** the `exists and cannot be imported` row now names `make e2e` and `make parity`.
  - Its symptom names `make e2e-harness` and `make parity-harness`, and its action names a step for each. Holds.
  - The row for `ErrImageNeverPull` (`docs:190`) does not mention the new message. Taste.
- **Twin paths:** `e2e-restart` and `parity-restart`, and `e2e-logs` and `parity-logs`, are untouched. The transfer image's `find users` sibling (`git grep 'find users\|$(find'`) is the only one.
- **Version claims:** `test/scripts/test-chart-render.sh:208` mentions Helm 3 and Helm 4 wording. The README fix for Helm 4.3 is consistent with the pinned v4.3.1.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A: version floors (Docker 23.0, Helm 3.14, any kubectl) are named with no source or run | Substantive | `docs/local-integration-tests.md:35,38,41` | 1, 2 |
| B: "will not start" is stated as fact. A slow start now fails after a fixed 3 minutes | Taste | `Makefile:104-107` | 1, 3 |
| C: the Dockerfile merge is unrun on busybox, with no test of order or spaces | Substantive | `build/authz-agent-transfer/Dockerfile:43-45` | 2, 3 |
| D: Keycloak revert drops the digest pin, with no SVT run | Substantive | `test/svt/common/compose/docker-compose.yml:3` | 2 |
| E: the new failure branch has no test or CI run. A tries variable would help | Substantive | `Makefile:116-121` | 3a |

All three inline comments and the six points of the general comment are addressed in the diff, apart from A, C, D and E, which are the gaps above.

Checks I could not do: no `docker build` of the Dockerfile on `alpine:3.22` (no Docker run here), no cluster run, no Helm 3.14 or kubectl below 1.31 to try.
