# Final review of `5dcb6be..HEAD` (f3b64e0): one commit answering the review round

I did not change any file or commit. The sources of claims are the six review comments (three inline, one general comment with six bullets), the commit message and its "User-visible" lines. The change has no tests. It touches a Makefile, a Dockerfile, a Compose file and docs, so I read each item through the §2a analogues. The skill-file part of §2a (added-instruction table) does not apply. I did not load the doc-comment or style skills: there are no doc comments, and I found no sentence that needs unpacking.

`comment-drift.py 5dcb6be HEAD` printed nothing. It parses no member in a Makefile, Dockerfile, Markdown file or YAML file. I read the Makefile comments by hand.

I ran these checks:
- **jq merge:** the new `find | sort -z | xargs -0 | jq --slurpfile` merge, against a temporary tree. It had a file name with a space, a nested directory and an empty `users/`.
- **`run-suite`:** the recipe through `make e2e-suite`, with stub `kubectl`, `helm` and `sleep`, for a container that never starts and for a `helm test` that exits at once.
- **Pass-through:** `make -n e2e-harness` and `make -n parity-harness` with `E2E_HELM_ARGS` and `TEST_STAND_HELM_ARGS` set.

## Item 1: comments consistent with the code and with each other

Analogue used: statements one changed file makes about another file or about a document.

- **Makefile comments.** The `run-suite` comment ("`kubectl logs` fails until the Job exists and its container has started … up to three minutes") matches the loop: 90 iterations of 2 s. The `E2E_HELM_ARGS` comment, the `TEST_STAND_HELM_ARGS` comment and the `E2E_SUITE_TIMEOUT` comment match the recipes. `make -n` shows the stand install gets `TEST_STAND_HELM_ARGS` and never `E2E_HELM_ARGS`, for both harnesses.
- **Docs and READMEs.**
  - `test/k8s/README.md` now lists both timeout variables and both args variables.
  - `docs/local-integration-tests.md` mentions the timeouts only in the troubleshooting row. That is acceptable.
  - The Helm README's "4.3 and later … earlier releases, Helm 3 included" matches review comment 1.
  - The troubleshooting row now names `make parity` beside `make e2e`, as review comment 3 asks.
- **Dockerfile comment.** The comment above the `RUN` block still says "The build fails if a user is declared twice". That still holds, because the two `jq -e` checks are unchanged.
- **Counts.** `README.md` no longer says "both". `docs-for-publication-task.md` no longer says "two-entry". I searched for other counts of images or components and found none left. `docker-dev-config.json` has five components, and the README sentence agrees with `.qubership/docker.cfg`.
- **Terms.** The change coins none. "Test stand", "suite Job" and "harness" all have base sources.

Finding 1 (substantive) concerns a false statement in the Makefile comment and the new message: they say the container did not start when `helm test` may have died. It is filed under item 3.

## Item 2: claimed cases covered

| Claim | Test or run that holds it |
| --- | --- |
| Loop on `kubectl logs job/<name>` replaces `kubectl wait --for=create`, so it works on a kubectl older than 1.31 | None in the repository. The stubs ran the loop, but no kubectl older than 1.31 was ever run. |
| A container that never starts fails in about 3 minutes with "The <job> container did not start within 3 minutes:" and the Pod listing | None in the repository. My stub run (`kubectl logs` always failing) printed the message and the Pod listing, then `helm test` was terminated and make exited with status 1. The 3 minutes themselves were not waited out (I stubbed `sleep`). |
| `TEST_STAND_HELM_ARGS` reaches only the stand; `E2E_HELM_ARGS` no longer does | `make -n` shows this for both harnesses. CI sets neither variable, so no CI job runs it. |
| `--set TAG=x` in `E2E_HELM_ARGS` no longer sends the stand to `local/pip-stub:x` | Same `make -n` evidence. No cluster run. |
| Merge order is stable and a file name with a space survives | My jq run: `users/b.json` came before `users/sub/a b.json`, both users were merged, and an empty directory gave the base realm unchanged. This was my local `jq`, not the 1.8.1 image, and not inside `docker build`. |
| SVT Compose is back on Keycloak 26.0 | The hunk restores the exact line that `8b85515` replaced, so no SVT run is owed. |
| Docker 23.0 or later and Helm 3.14 or later | None (see finding 2). |
| Helm 4.3 and later print nothing, earlier releases fail with `unable to get pod logs` | None. Comment 1 is the only source. |

Commands the change tells a reader to run:

| Command line | Promised outcome | Script or CI job that runs the same form |
| --- | --- | --- |
| `make e2e-down`, then `make e2e` or `make parity` | clears the leftover harness objects | `make e2e` and `make parity` run in CI, always on a fresh cluster. The upgrade path is `none`. |
| `make parity-suite PARITY_SUITE_TIMEOUT=5h30m` | waits 5h30m for the Job | `none` |
| `helm test authz-test-stand --timeout 15m` then `kubectl logs job/parity-suite` (Helm README) | prints the log | `none`. CI streams through the Makefile loop. |

Finding 2 (substantive): the version floors are unrun.
- Every claim above marked `none` is a claim about versions: Helm 3.14, Helm 4.0 to 4.2, Docker 23.0, kubectl older than 1.31. No sentence names a run on any of them.
- The commit title says "run the test stand on year-old tools", and the docs say "The targets use no tool feature newer than these versions". Neither says where 3.14 comes from. No Helm 3.14 feature is visible in the Makefile.
- The Helm README's `helm test --logs` explanation says Helm 3 fails with `unable to get pod logs`, but no recipe in the change runs `--logs`.
- Request: name the release or flag that sets each floor (Helm 3.14 especially), or run `make e2e` on the oldest tools listed. Otherwise rewrite the sentence as "tested with X".

Claims the other way: the SVT Compose hunk is claimed by the commit message. Every other hunk is claimed.

## Item 3: boundaries, partitions, negative control

- **Pre-existing state.** The change meets a cluster left by an older `make e2e`. The troubleshooting row covers it with `make e2e-down`, and the row now covers `make parity` too. No run starts from that state. The row's remedy is not new in this commit, and I list it as covered by the docs only.
- **Values users already pass.** `E2E_HELM_ARGS` used to reach the stand. The names the stand and the product charts both read are `TAG` and `IMAGE_PULL_POLICY` (stand `values.yaml:12-13`). The `make -n` runs show `--set TAG=x` no longer reaches the stand. The README's own example, `--set IMAGE_PULL_POLICY=Never`, now leaves the stand at `IfNotPresent`. With kind-loaded `:ci` images that behaves the same. No finding.
- **Replaced mechanism: `kubectl wait --for=create` and the 15-minute `helm test` wait, replaced by a bounded poll.**
  - Fault the old one met most often: a missed `kind load` (`ErrImageNeverPull`).
    - Old: the Job existed, so `wait` returned. `kubectl logs -f` failed. Then `wait $helm_pid` ran out `helm test --timeout 15m`, printing nothing. The general comment counts about 3 minutes for the old target, but the old code in the diff does not support that. It was at least that long.
    - New: 90 iterations of `logs` (fails at once) plus 2 s, so about 3 minutes. It prints the message and the Pod listing, kills `helm test` and exits 1. My stub run confirms the output and the exit.
  - Fault on which one attempt waits longest: `kubectl logs` and `kubectl get pods` carry no `--request-timeout`. If the API server accepts the connection and stalls, one attempt never returns, and the 3 minutes are a count of iterations, not a deadline.
  - Fault: `helm test` exits at once (release not installed, `Error: release: not found`).
    - Old: the 2-minute `kubectl wait` failed, the loop was skipped, `logs -f` failed, `wait $helm_pid` returned helm's error. About 2 minutes.
    - New: the loop does not look at `helm_pid`. It polls the full 3 minutes, then prints "The runtime-suite container did not start within 3 minutes:", `kill` reports `No such process`, and `wait` returns helm's status. My stub run reproduced this, with an instant helm failure. It is a later failure than the old target and a false message. Neither the commit message nor the comment accepts it.
  - Finding 1 (substantive), `Makefile:114-123`. Add a check that `helm_pid` is still alive in the loop (`kill -0 $$helm_pid` ends the poll and falls through to `wait $$helm_pid`), so a `helm test` that died reports helm's own error at once. Give the `kubectl` calls in the loop `--request-timeout` so one attempt cannot outlast the 3 minutes. Run it on both faults, with timings.
- **Limits on the same work.** `helm test --timeout` (15m default) against `suite.activeDeadlineSeconds: 900` (stand `values.yaml:99`): equal at the defaults. The `run-suite` comment says "no shorter than". This is the existing relation, and the change documents the variable beside the Job's value. The README says to raise them together, and the CI job has `timeout-minutes: 30`. Raising `E2E_SUITE_TIMEOUT` past 30 minutes is cut off by CI, but CI never sets it. No finding.
- **Partitions.** Both `e2e-suite` and `parity-suite` use the same macro. The negative control (a container that starts) is the existing CI run. `E2E_HELM_ARGS` reaching the product charts is shown by `make -n`. Hunks with boundaries (empty `users/`, a space in a name) were run, as above.
- **Bug-fix rule (`test-authoring` §4).** The jq ordering bug has a rule: the merged output depends only on the file contents, not on the filesystem order. The axes are file order, name with a space, and no files. I ran all three by hand. The repository has no test for them, and the Dockerfile stage does not run in `go test`. No test holds the rule. Request, as part of finding 2: a CI step or a structural test that builds `chart-files` and compares the user order against a sorted list, or record this as left untested. This is the same gap as item 6.

## Item 3a: level, placement, environment

None. The behavior lives in a Makefile and a Dockerfile stage, which the repository has no in-process test for. The CI jobs `make e2e-*` and `make parity-*` run the happy path only. The no-start path is not run in CI, so the new branch has no job that exercises it. Item 3's finding 1 covers it.

## Item 4: names by content, not by position

None. I checked the added headings and row texts for ordinals and "see below". "Three minutes" is a duration, not an ordinal.

## Item 5: the failure report

None. There are no assertions. The new failure output names the Job and lists the Pods, which is the operand. It is wrong on the dead-`helm` path (finding 1).

## Item 6: what the writer says it verified

Neither the commit message nor the review reply states a red run, or any run, for the changed Makefile loop, the jq merge, or the `TEST_STAND_HELM_ARGS` split. I did not run the suite, as the form says. The `make -n` and stub runs above are mine and not the writer's evidence.

## Item 7: siblings of the change

- **New variables.** `TEST_STAND_HELM_ARGS`, `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` against `E2E_HELM_ARGS` and `E2E_KUBECTL`. `git grep` finds the names only in `Makefile`, `test/k8s/README.md` and `docs/local-integration-tests.md`. Review comment 2 is satisfied. No CI file, help text or schema lists the old variables.
- **Set sizes.** I searched for the old counts, in digits and in words, in the README, `docs/` and `.github/`. The fixed sentences are the only two. The `.agents/skills/` and `.claude/skills/` hit ("two images") is a generic example, not this repository's set.
- **Symptom paths.** The row on `exists and cannot be imported` names `e2e-harness` and `parity-harness` and now sends to `make e2e` or `make parity`. Both targets covered. The `ErrImageNeverPull` row names only `make e2e-images` and not the new "did not start within 3 minutes" message (taste, finding 4). The `run-suite` macro serves both suites.
- **Helper call sites.** `run-suite` has two: `e2e-suite` and `parity-suite`. Both read.
- **Dockerfile.** The only `jq` merge of user files is the one changed.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The poll ignores `helm test` exiting early: the target waits the full 3 minutes and prints a false "container did not start" message. `kubectl` calls in the loop carry no request timeout. | Substantive | `Makefile:114-123` | 3 |
| Version floors (Docker 23.0, Helm 3.14, Helm 4.0 to 4.2, kubectl older than 1.31) and the file-order and space-in-name case have no run or test, and no sentence names the source of 3.14. | Substantive | `docs/local-integration-tests.md:35-41`, `build/authz-agent-transfer/Dockerfile:43-45` | 2, 3 |
| The new Helm README sentence is 152 characters, while the surrounding paragraph wraps at 120. | Taste | `helm-templates/authz-test-stand/README.md:62` | 1 |
| The `ErrImageNeverPull` troubleshooting row does not mention the new "did not start within 3 minutes" message a reader will see. | Taste | `docs/local-integration-tests.md:191` | 7 |

Not checked: I could not run `docker build`, the real `jq` 1.8.1 image, any Helm or kubectl version other than the local ones, or a cluster. The 3-minute wait itself was run with `sleep` stubbed.
