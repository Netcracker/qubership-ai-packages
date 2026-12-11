# Final review: f3b64e0 (`5dcb6be..HEAD`)

The change is a Makefile, a Dockerfile, a Compose file and four docs pages, with no code. I filled the form through the §2a analogues and ran `comment-drift.py` both plain and with `--history`. Both print nothing, because the parse covers JVM languages only. The task statement is the review comments. No PR title, description or merge base was handed over, so the PR reading is not done.

## Item 1: comments consistent with the code and with each other
I used the "statements about other files" analogue and checked each edited claim against the file it describes.

- **S1 (part).** `Makefile:104-107` says "`kubectl logs` fails until the Job exists and its container has started, so the loop polls for up to three minutes". The commit's User-visible line says the same: "fail after about three minutes". Both are false when the Job exists but has no Pod. The details are under Item 3.
- **S3.** `README.md:59-60` was rewritten to say "CI builds them … from the component list in `.github/docker-dev-config.json`". No workflow in `.github/workflows/` reads that file; `git grep` finds it only in docs and two values comments. The release workflow reads `.qubership/docker.cfg` (`docker-release.yaml:45`), and README's own next sentence says so. The new sentence also adds "with the test images and the transfer image" as an aside in the middle (`english-developer-style` §4, the appositive row). That makes it a 50-word sentence that says what is published twice, in two different ways.
  - **Request:** name `.qubership/docker.cfg` and `docker-release.yaml` as the source, or name what does read `docker-dev-config.json`. Merge this with the "Besides the two services" sentence that follows.

Coined terms: none. "test stand", "suite Job" and "transfer image" are the code's own words.

## Item 2: claimed cases covered
| Claimed case | Covered by |
| --- | --- |
| kubectl older than 1.31 streams the log | Read: `run-suite` now uses only `logs`, `get` and `delete --wait`. No run |
| ErrImageNeverPull stops after about 3 min and prints the Pod | No run stated |
| `E2E_HELM_ARGS='--set TAG=x'` no longer reaches the stand, and `TEST_STAND_HELM_ARGS` does | Checked with `make -n`: the stand gets only `TEST_STAND_HELM_ARGS`, the product charts get `--set TAG=x` |
| Sorted, NUL-separated merge; a file name with a space | I ran the pipeline locally with macOS `sort` and `xargs` and jq 1.8.2 on `users/b c.json` plus `users/sub/a.json`: merged in sorted order, and the empty set also works. BusyBox in `alpine:3.22` was not run (no Docker). The writer states no run, and the repository has no user files, so CI never exercises this path |
| Helm README: 4.3+ prints nothing, earlier releases fail | Text matches comment 1 |
| Timeout variables in `test/k8s/README.md` and the docs | Present at `README.md:69`, `local-integration-tests.md:196` |
| The `exists and cannot be imported` row names `make parity` | Present (`:193`). `e2e-down` deletes the cluster, and `parity` recreates it |
| SVT back on Keycloak 26.0 | Matches the file's state before 8b85515, and the commit message claims it |
| "two-entry" and "both" counts | Fixed; no other count found |

- **S2 (substantive).** `docs/local-integration-tests.md:35-41` now promises that the targets run on "Docker 23.0 or later" and "helm 3.14 or later", and that "the targets use no tool feature newer". The commit subject says "run the test stand on year-old tools". Nothing runs those versions: CI pins Helm v4.3.1 in every job. Two properties decide the outcome:
  - `test-stand-files` needs BuildKit, for `docker build --output type=local` and `$BUILDPLATFORM`. On Docker 23+ the CLI uses BuildKit only when the buildx plugin is installed and otherwise falls back to the legacy builder. The same page installs Docker with `apt-get install docker.io`, which may not bring the plugin with it.
  - `helm test` on a Job hook and `upgrade --wait` go through Helm 3's legacy waiter rather than Helm 4's.
  - **Request:** a run of `make e2e` and `make parity` on Helm 3.14 and Docker 23 with no buildx installed, or a doc row that states what was actually run, with buildx named as a requirement.

## Item 3: boundaries, partitions, and the negative control
- **S1 (substantive): the replaced wait.** The loop counts 90 tries, not elapsed time. When a Pod exists but its container is not running (ErrImageNeverPull), each `kubectl logs job/X` fails at once, so the loop takes about 3 minutes, prints the Pod listing, and stops `helm test`. That is correct.
  - The slowest attempt comes when the Job exists but has no Pod: admission rejects the Pod under the restricted Pod Security Standard that 17b17fc enforces, or a quota blocks it. Then `kubectl logs job/X` waits out `--pod-running-timeout`, whose default is 20s (`kubectl logs --help`). That is 90 × (20s + 2s) ≈ 33 minutes.
  - `helm test` ends at 15m in the meantime. The CI job (`timeout-minutes: 30`) is killed before the message appears. Locally, the message then says "within 3 minutes", and the listing says only "No resources found", without the Job's `FailedCreate` event.
  - **Request:**
    - Bound the wait by wall-clock time at 3 minutes, last attempt included. For example, pass `--pod-running-timeout=2s` to the probe and check `date +%s` against a deadline.
    - Print `kubectl describe job/X` or the Job's events next to the Pod listing.
    - Run both faults and state the duration and output of each.
- **S4 (substantive): limits on the same work.** The `local-integration-tests.md:196` row's example `make parity-suite PARITY_SUITE_TIMEOUT=5h30m` raises only the outer limit. `suite.activeDeadlineSeconds` stays at 900 (`values.yaml:99`) and still fires at 15 minutes. That value reaches the Job only at `parity-harness`, through a values file or `TEST_STAND_HELM_ARGS`, and the row names neither the step nor the variable. In CI, any timeout above about 25 minutes is cut off by `timeout-minutes: 30` instead.
  - **Request:** make the example set both values, for example `make parity-harness TEST_STAND_HELM_ARGS='--set suite.activeDeadlineSeconds=19800'` followed by the `parity-suite` line. Better still, derive the `helm test` timeout from the deadline.
- **Settings reaching a new consumer:** none. Both the stand and the product charts read `TAG` and `IMAGE_PULL_POLICY`, and `make -n` shows `E2E_HELM_ARGS` no longer reaches the stand. The values users already pass have one control case: `TEST_STAND_HELM_ARGS` reaches the stand.
- **Pre-existing state:** covered by the `invalid ownership metadata` row.

## Item 3a: level, placement, and the environment
None. Makefile and Dockerfile behavior is visible only in a cluster or a Docker build, and the `kind-e2e`, `kind-parity` and `chart` jobs run these targets. The missing runs are filed under S1 and S2.

## Item 4: names by content, not by position
None. Headings, rows and the error message name targets and variables.

## Item 5: the failure report
Filed with S1: the listing prints nothing useful on the no-Pod fault.

## Item 6: what the writer says it verified
Not stated: no run on either fault, on the old tool versions, or on the merge with user files present.

## Item 7: siblings of the change
None beyond S3.
- `run-suite` has two callers, both covered.
- No `--for=create` is left.
- The only override list is `test/k8s/README.md`, which names the new variable.
- The troubleshooting row names both targets in its symptom and in its action.

## Item 8: cases added at one site
None. The base handed over leaves one commit, so `run-suite` has one change in range. The "has the suite started" decision it keeps patching is the subject of S1.

## Index
| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The start wait counts tries, not time; a Job with no Pod takes about 33 min, and the comment and commit message say 3 | Substantive | `Makefile:104-119` | 3 (1, 5) |
| Docker 23, Helm 3.14 and "year-old tools" promised with no run; BuildKit depends on the buildx plugin | Substantive | `docs/local-integration-tests.md:35-41` | 2 |
| README says CI builds from `docker-dev-config.json`, which no workflow reads | Substantive | `README.md:59-60` | 1 |
| Timeout example raises `PARITY_SUITE_TIMEOUT` but not `suite.activeDeadlineSeconds`, which still stops the Job at 15 min | Substantive | `docs/local-integration-tests.md:196` | 3 |

Not done: the PR reading, because the PR text and merge base were not handed over, and a BusyBox or Docker run of the Dockerfile, because Docker is not available here.
