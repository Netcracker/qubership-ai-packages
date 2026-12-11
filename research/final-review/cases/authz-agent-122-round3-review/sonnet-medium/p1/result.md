# Final review: `5dcb6be..HEAD` (f3b64e0)

**Inputs.** I read the diff, the commit message and the task statement (the three inline comments and the general comment). No previous report exists, and no pull request title or description was handed over. I did not run `comment-drift.py` for item 1 because the change has no source members, only a Makefile, a Dockerfile, docs and a compose file. `--history` printed nothing for the base `5dcb6be~6`; I read the `define run-suite` history with `git log -L` instead. I loaded `english-developer-style` and read `test-authoring`'s role as the final-review skill describes it. Cluster-dependent checks could not be run. The `run-suite` recipe was run with stub `kubectl`, `helm` and `sleep` in the scratchpad.

Under §2a this is a change with no code: the Makefile, Dockerfile and docs are checked through the analogues the skill names.

## Item 1: Comments consistent with the code and with each other

The statements one file makes about another all hold. I checked the following:
- The `E2E_HELM_ARGS` comment in the Makefile matches the install lines: only `e2e-install` and `parity-install` use it, and the two harness targets use `TEST_STAND_HELM_ARGS`.
- The Makefile comment above `run-suite` matches the new loop.
- `test/k8s/README.md` lists both new timeout variables and `TEST_STAND_HELM_ARGS`, with the same default as the Makefile (15m).
- `docs/local-integration-tests.md:193` now names both harness targets and both fixes, and agrees with `test/k8s/README.md:47-49`.
- The Helm 4.3 sentence matches comment 1. I could not verify the 4.3.0 boundary offline, so it rests on the reviewer's statement.
- The count in `docs-for-publication-task.md` is gone. In `README.md`, "CI builds them" now matches the five components in `docker-dev-config.json`, and the later "the two services" and "Besides the two services" are still true.

One sentence in the new comment above `run-suite` is taste, not substantive:
- **Taste:** `Makefile:104`, "A container that has not started by then, for example on ErrImageNeverPull, will not:". It drops the verb after `will not` (the gapped-verb tell in `english-developer-style` §5), and a reader parses it twice. I would write "A container that has not started by then will never start, for example on ErrImageNeverPull: the target prints …". Expect this to be declined without discussion.

Terms: the change coins none. `harness`, `suite`, `test stand` and `chart-files` all have sources in the base.

## Item 2: Claimed cases covered

| Claim | Check |
| --- | --- |
| Comment 1: Helm 4.3+ prints nothing, earlier releases fail | The text is in the README. I could not verify the version boundary offline. |
| Comment 2: the timeout variables are listed in `test/k8s/README.md` and `docs/local-integration-tests.md` | Both mention them, the page in a troubleshooting row (`:196`). |
| Comment 3: the row covers `parity-harness`, and the fix names `make parity` | `docs/local-integration-tests.md:193` does. |
| General, kubectl 1.31: `--for=create` is gone | `Makefile:112-120` has no `kubectl wait`. I ran the new recipe with stubs. |
| General, a suite that never starts is stopped after about three minutes | I ran the recipe with stubs, with `sleep` stubbed out. It prints `The runtime-suite container did not start within 3 minutes:`, the Pod listing, kills helm and exits 1. No run on a cluster with `ErrImageNeverPull`, so the real duration is not shown. |
| General, `E2E_HELM_ARGS` no longer reaches the stand | `Makefile:93,164` use `TEST_STAND_HELM_ARGS`. |
| General, the realm merge is sorted and NUL-separated | I ran the pipeline: a file named `z b.json` and `a.json` merge as a, z. An empty `users/` gives the base realm unchanged. A malformed file fails jq with rc=2. |
| General, the SVT stack is back on Keycloak 26.0 | The value matches the pre-8b85515 line. The commit message claims the revert. |
| Docs: Docker 23.0 or later, Helm 3.14 or later | See finding 2. |

Commands the change tells someone to run:

| Command | Script or CI job that runs it | Verdict |
| --- | --- | --- |
| `make e2e-down`, then `make e2e` or `make parity` | CI `kind-e2e` and `kind-parity` run the targets one by one, not after `e2e-down` | `none`: see item 3, old state |
| `make parity-suite PARITY_SUITE_TIMEOUT=5h30m` | none | `none`. The outcome depends on `suite.activeDeadlineSeconds` and on the 30-minute CI limit, but a local run has no CI limit. Fine as documented. |
| `docker build --target chart-files --output …` on Docker 23.0 | CI runs it on a current runner only | `none`: finding 2 |

Claims read the other way: the SVT compose hunk has a sentence in the commit message. The `TEST_STAND_HELM_ARGS` variable, the Dockerfile merge and the `README.md` and `.github/docs-for-publication-task.md` wording are all claimed.

**Finding 2 (substantive, item 2).** `docs/local-integration-tests.md:35,38` and the commit title promise "year-old tools": Docker 23.0, Helm 3.14, and kubectl "any version". Nothing in the commit shows a run at those versions. The Docker and Helm pins are the oldest versions the docs claim, yet CI uses current ones. The claim "The targets use no tool feature newer than these versions" is the writer's reading, not a test. The request is one run of `make e2e-harness` and `make parity-harness`, or `helm lint` and `helm template` on the test-stand chart, at Helm 3.14 and at Docker 23.0, or the claim reworded to "tested with …". The Helm 4.0 to 4.2 releases fail `helm test --logs`, which the Makefile does not use, so the Helm 4 wording is not affected.

## Item 3: Boundaries, partitions, and the negative control

**Replaced mechanism: `run-suite` wait.**
- **Fault the old mechanism met most often: the suite container never starts.** The old target (`5dcb6be`) ran `kubectl wait --for=create` for 2m, then a 3-minute loop, then `logs -f` failed and `wait $helm_pid` waited out the 15-minute `helm test` timeout, so it failed after 15 minutes. The new one stops at about 3 minutes and prints the Pod. Better, and claimed.
- **Fault where one attempt waits longest.** The loop calls `kubectl logs` with no `--request-timeout`. Each attempt is bounded only by kubectl's own default, so with an unreachable API server the 3 minutes is not a bound. This is the same as before, so I do not file it.
- **The loop's other fault: `helm test` itself fails at once** (release not found, wrong context). I ran this with a stub helm that exits 1 immediately (`HELM_MODE=die`). The output was `Error: release: not found`, then `The runtime-suite container did not start within 3 minutes:`, then `No resources found`, then `kill: (…) - No such process`, exit 1. The loop still polls for the full 90 attempts (about 3 minutes in a real run) and then prints a message that does not describe the fault. The old target on this fault: 2 minutes in `kubectl wait`, then `logs -f` failed at once, and `wait $helm_pid` returned helm's own status. The new one is a minute slower, hides helm's exit status and says the container did not start. **Finding 1 (substantive).** The request is to stop the loop as soon as helm has exited (`kill -0 $helm_pid`) and to `wait` for its status and exit with it. The same change keeps the 3-minute bound for the never-starting case. A run of both faults on the new recipe, with durations, is the evidence to attach.

**Limits on the same work.** `helm test --timeout` is 15m by default, set in `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT`. The CI job's `timeout-minutes: 30` bounds the whole job. `suite.activeDeadlineSeconds` is in the values, and the README tells the reader to raise it together with the variable. The 3-minute start bound is fixed in the recipe and is below all of them, so it fires first. A `PARITY_SUITE_TIMEOUT` above the job's 30 minutes is the user's choice, and the docs example is local. None.

**Pre-existing state.** The `exists and cannot be imported` row (comment 3) is covered in the docs. The drift between old and new state is not tested by any CI job, since CI starts fresh, but the documented remedy is the one the comment asks for, so I do not file it.

**Existing setting reaching a new consumer.** The reverse case applies here. `E2E_HELM_ARGS` no longer reaches the stand. Users who passed `--set keycloak.image=…` through it for the stand now get no effect and no error. The commit message lists the change under "User-visible", so it is accepted. The stand's own `TAG` and `IMAGE_PULL_POLICY` are set in `test/k8s/test-stand-values.yaml` and `test/k8s/parity/test-stand-values.yaml` (`ci`, `Never`), so the default install is unaffected. None.

**Dockerfile partitions.** Covered above: sorted order, a name with a space, no user files, a malformed file. `set -o pipefail` is not on, so a failure of `find`, `sort` or `xargs` upstream of jq would not fail the `RUN`. In practice a truncated input shows up as malformed JSON, or as a smaller `users` array that the two uniqueness checks cannot catch. No finding, because the earlier code had the same property.

## Item 3a: Level, placement, and the environment

The Makefile recipe has no unit test. The stub run above is the smallest level available offline. It is not in the repository, so the 3-minute path is exercised only by a real stalled Pod. CI never produces one, so the new branch of `run-suite` has no job that runs it. This is part of finding 1's request: add the faulted run, or name it as untested in the commit.

## Item 4: Names by content, not by position

None. Headings and table rows name their content (`The Job Pod stays Pending …`, `make e2e-suite or make parity-suite fails after 15 minutes …`).

## Item 5: The failure report

The new failure prints the job name, the Pod listing and the 3-minute bound, which are the operands a reader needs. The message is misleading in the helm-died case (finding 1). Otherwise none.

## Item 6: What the writer says it verified

The commit message states no run: no red run of the old recipe, no run of the new one, no run on older tools. I did not run the real suite.

## Item 7: Siblings of the change

- **New members of a set.** The set is `{E2E_HELM_ARGS, TEST_STAND_HELM_ARGS, E2E_SUITE_TIMEOUT, PARITY_SUITE_TIMEOUT}`. `git grep` for `E2E_HELM_ARGS` finds only the Makefile and `test/k8s/README.md`. No CI workflow, `docs/local-integration-tests.md` or chart README lists the overrides, so no list is missing a member. The page has no override list to extend.
- **Old size.** "CI builds both" and "the two-entry array" are gone. `README.md:67` says "Besides the two services", which is true.
- **The `exists and cannot be imported` symptom.** The symptom names two targets, `make e2e-harness` and `make parity-harness`. The action now names both `make e2e` and `make parity`. `test/k8s/README.md:47-49` already says "an older `make e2e` or `make parity`". No sibling is left.
- **Behavior change of `run-suite`.** The text that states the old behavior is the troubleshooting row at `docs/local-integration-tests.md:191`, "The Job Pod stays `Pending` or reports `ErrImageNeverPull`". It is a symptom row, still true, and it does not say how long the target waits. None. A one-line mention of the new 3-minute stop in that row would help the reader, but I do not file it.
- **Callers of `run-suite`.** Two call sites, `e2e-suite` and `parity-suite`, and both get the same new behavior.

## Item 8: Cases added at one site

The member is the `run-suite` recipe. Three commits changed it: `8b85515`, `5dcb6be` and `f3b64e0`. Each added handling for one more fault in the wait for the suite log: the first wait, the 15-minute timeout, and now the never-starting container. The property is "the target tells the log is readable, or says why it is not, within bounded time". Two inputs the list does not name:
- **Input one, `helm test` fails before creating the Job.** The new loop gets the wrong answer: 3 minutes, then the "did not start" message (finding 1).
- **Input two, a Job Pod that starts and is deleted or evicted before `logs -f` begins.** `logs` succeeds in the loop, then `logs -f` fails, and `wait $helm_pid` gives helm's own status. The answer is right.

So this is a finding for the first input, filed as finding 1. The request is the same: compute "helm exited" in the same loop rather than one more case. That also folds in the earlier commits' cases.

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| When `helm test` dies at once, the loop still polls about 3 minutes, then prints "container did not start" and hides helm's status; the old target failed in about 2 minutes with helm's own status. The request is `kill -0 $helm_pid` in the loop, then `wait` and exit with its status, plus a run of both faults. | Substantive | `Makefile:113-120` | 3, 8 |
| "Docker 23.0 or later" and "Helm 3.14 or later" have no run at those versions; the commit title promises it. | Substantive | `docs/local-integration-tests.md:35,38` | 2 |
| "will not:" drops its verb. | Taste | `Makefile:104` | 1 |

I did not check three things: the Helm 4.3.0 boundary (no network, and it rests on the review comment), the 3-minute stop on a real stalled Pod (no cluster), and the stand chart on Helm 3.14 and Docker 23.0 (I did not install those versions).
