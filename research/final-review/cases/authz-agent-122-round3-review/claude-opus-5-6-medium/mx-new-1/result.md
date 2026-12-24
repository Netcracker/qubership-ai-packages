# Final review of `5dcb6be..f3b64e0`

There are 9 substantive findings and 2 taste findings. The main two are that the new three-minute limit doesn't hold when the Job has no Pod, and that the documented way to run a longer suite still stops at 10 minutes.

The change has Makefile, Dockerfile, YAML and Markdown only, so the docs and configuration analogues of §2a apply throughout. I ran the drift script in both modes; it printed nothing because it parses none of these languages. No earlier report and no pull request title or description were handed over.

**How I tested `run-suite`:** I ran the real `make e2e-suite` recipe with real `kubectl` 1.33.9 against a local fake API server. `helm` was a stub, `kubectl delete` did nothing, and `seq` was cut to 3 iterations. Full-length times below are calculated from those runs.

## Item 1: comments consistent with the code and with each other

**1a. Substantive: `Makefile:104-108`, "A container that has not started by then, for example on ErrImageNeverPull, will not".**
- This is false for a slow start, such as an image still being pulled or a Pod waiting for a node. `TEST_STAND_HELM_ARGS` can now switch the stand to pulled images.
- At the base commit such a suite had until the `helm test` timeout. Now it is killed at the three-minute limit.
- If declined, a reader takes a slow pull for a permanent failure.
- Request: say that the target gives up on a container that has not started by then, whatever the reason.

**1b. Substantive: `build/authz-agent-transfer/Dockerfile:43`, `find … -print0 | sort -z | xargs -0 -r cat` has no comment.**
- The reason (stable `checksum/realms`, file names with spaces) is only in the commit message.
- If declined, someone can simplify the pipeline and bring back the needless Keycloak restart.
- Request: a comment answering why the files are sorted and NUL-separated.

No coined terms, no comment that narrates the change, and no sentence that has to be read twice.

## Item 2: claimed cases covered

| Claimed case | Covered by |
| --- | --- |
| Helm 4.3 boundary for `--logs` | Chart README line 62. Not run here; the boundary comes from the review comment |
| Suite timeout variables documented | `test/k8s/README.md`, `docs/local-integration-tests.md:196`; see 3b |
| Import error, parity path | `docs/local-integration-tests.md:193` now names both `make e2e` and `make parity` |
| `kubectl` older than 1.31 | `--for=create` is gone and no other use remains; no run on an old `kubectl` |
| Suite that never starts | Works for `ErrImageNeverPull`: Pod listed, helm stopped, exit 1. Fails for a Job with no Pod; see 3a |
| Sorted, NUL-separated user files | No test; see 3d |
| `E2E_HELM_ARGS` kept from the stand | `make -n parity-harness` passes only `TEST_STAND_HELM_ARGS` |
| SVT back on Keycloak 26.0 | `test/svt` is identical to `b7064c7` |
| "CI builds both", "two-entry array" | Both replaced; see 7a |

**Commands the change documents**

| Command | Same form run by |
| --- | --- |
| `make e2e-down`, then `make e2e` or `make parity` | none as a sequence. CI runs the individual targets on a new cluster. `e2e-down` deletes the whole cluster, which removes the old objects for both suites |
| `make parity-suite PARITY_SUITE_TIMEOUT=5h30m` | none; it does not give the promised outcome, see 3b |
| `docker build --output` on Docker 23.0 or later | CI, on the runner's Docker only; see 2a and 2b |

**2a. Substantive: `docs/local-integration-tests.md:35-42`, the minimum versions have no run behind them.**
- The page claims Docker 23.0, Helm 3.14, and any `kubectl` that supports the cluster. CI pins Helm v4.3.1, and neither the commit nor the repository records a run on the older tools.
- I found no flag in the targets that these versions lack, but that does not establish the outcome.
- If declined, the first user on Helm 3.14 is the test.
- Request: record one `make e2e` run on Helm 3.14, Docker 23.0 and a `kubectl` older than 1.31, or state the versions that were actually run.

**2b. Substantive: `docs/local-integration-tests.md:35`, the new Docker requirement conflicts with the install command below it.**
- The page still says `sudo apt-get install -y docker.io` for Debian and Ubuntu.
- From memory, not checked offline: Debian 12 ships Docker 20.10 under that name, and Debian and Ubuntu package buildx separately as `docker-buildx`. Without buildx, Docker 23 and later falls back to the legacy builder.
- Checked locally: with BuildKit off, `docker build --output` prints its usage text instead of building. `make test-stand-files` depends on that option.
- If declined, a reader who follows the page on a clean machine can fail at `make e2e-harness`.
- Request: give an install command that provides Docker 23.0 or later with buildx, and a check such as `docker buildx version`.

Every hunk that changes behavior or a version is claimed by the commit message.

## Item 3: boundaries, partitions, and the negative control

**3a. Substantive: `Makefile:111-121`, the three-minute limit does not hold when the Job has no Pod.**

This happens when a quota or an admission policy refuses the Pod. `kubectl logs job/…` then waits 20 seconds per attempt, its default `--pod-running-timeout`.

| Fault | One attempt | Measured, 3 iterations | Full 90 iterations |
| --- | --- | --- | --- |
| `ErrImageNeverPull` | 0.05 s | 8.5 s | about 3 min |
| Job exists, no Pod | 20 s | 68 s | about 33 min |
| `helm test` fails at once | 0.05 s | 8.5 s | about 3 min |

- 33 minutes is longer than the `helm test` timeout (15 minutes) and the CI job limit (30 minutes). The target before the test-stand chart failed after 3 minutes.
- An attempt that hangs on the API server has no timeout at all.
- The output is also misleading. With no Pod it says "did not start within 3 minutes" and "No resources found", and never shows the Job events that hold the reason.
- When `helm test` has already failed, the loop keeps polling and then blames the container.
- If declined, CI can still lose the whole job. The comment at `Makefile:105`, the message, and the commit's "about three minutes" are false for this fault.
- Request:
  - bound the whole wait by elapsed time, with a short `--pod-running-timeout` and a `--request-timeout` on each attempt;
  - leave the loop when `helm_pid` has exited;
  - print the Job's events as well (`kubectl describe job`);
  - record a run of the no-Pod fault with its duration and output.

**3b. Substantive: `docs/local-integration-tests.md:196`, `test/k8s/README.md:69-70`, the documented remedy has no effect past 10 minutes.**
- Both pages say to raise the timeout variable together with `suite.activeDeadlineSeconds`. The suite also runs with `-test.timeout 600s`, set in `suite.args` (`helm-templates/authz-test-stand/values.yaml:95-96`, `test/k8s/test-stand-values.yaml:55-56`).
- I rendered the chart with `activeDeadlineSeconds=19800`, and the Job still carried `600s`. The documented 5h30m run would end at 10 minutes.
- The deadline is a chart value, so it only takes effect after `make e2e-harness` or `make parity-harness` is rerun. Neither page says so.
- If declined, someone who follows the row gets a Go test timeout and no explanation.
- Request: derive `-test.timeout` from `suite.activeDeadlineSeconds`, or name all three settings. Either way, say that the harness target must be rerun. The comment at `Makefile:52-53` needs the same correction.

**3c. Substantive: `test/k8s/README.md:69`, the new start limit is missing from the timeout description.**
- The page says `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` set how long the targets wait for the suite Job. The fixed start limit in `run-suite` fires first for a suite that is slow to start, whatever the variable says.
- If declined, raising the variable does nothing for a slow image pull.
- Request: document the start limit beside the two variables, or make it a variable too.

**3d. Substantive: `build/authz-agent-transfer/Dockerfile:43-45`, the merge fix is not exercised by any build.**
- `test/parity/suite/testdata/realm/` holds only a README in this tree, so every build tests the empty case alone.
- The rule is that the merged realm depends on the files' content, not on listing order or file names. Untested inputs: several files created out of order, and a name with a space.
- I ran the pipeline on `c.json`, `a b.json` and `b.json`: users came out in sorted order, the spaced name survived, and invalid JSON failed the merge. The `sort -z` and `xargs -0 -r` steps also work on Alpine 3.25; the image pins 3.22.
- If declined, a regression in the merge goes unnoticed until real user files exist.
- Request: a check in the CI `chart` job with two such files, or this run recorded in the commit message.

**Values users already pass:** `TAG` and `IMAGE_PULL_POLICY` are the shared names, and the stand now has its own variable, so `--set TAG=x` no longer reaches it.

## Item 3a: level, placement, and the environment

None beyond 3a and 3d. The recipe and the merge stay in the files that already held them, and both are testable without a cluster.

## Item 4: names by content, not by position

None. I checked the added comments, table rows and messages; `$(1)` to `$(4)` are Make's own parameter names.

## Item 5: the failure report

None beyond 3a. For `ErrImageNeverPull` the message names the Job and prints the Pod listing. The change adds no assertions.

## Item 6: what the writer says it verified

**6a. Substantive: commit `f3b64e0` states no run.**
- It reports no failing run before the change and no passing run after it, for the never-starting suite, the old tools or the file merge.
- If declined, a reviewer cannot tell which fixes were seen to work.
- Request: add the runs to the commit message, with duration and output for the never-starting suite.

## Item 7: siblings of the change

- **`run-suite`:** two callers, `e2e-suite` and `parity-suite`. Both get the fix, and both have the defect in 3a.
- **`E2E_HELM_ARGS`:** six chart installs. The two test-stand installs moved to the new variable; the four product installs keep the old one.
- **Override lists:** `test/k8s/README.md` is the only list of the variables, and it has the new ones.
- **`--for=create` and unquoted `find`:** no other use in active files.

**7a. Taste: `README.md:59`, "with the test images".** The component list has pip-stub and the parity suite, but not the runtime suite or the tenant-manager emulator. Naming the two would keep a reader from looking for the others in the registry.

**7b. Taste: `README.md:81-83,121` and `test/parity/README.md:24`.** These prerequisite lists name the same tools without versions. A link to the versioned table would help parity users, who may never open the other page.

## Item 8: cases added at one site

None. The range is one commit, so no member reaches the three-change screen.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Three-minute limit becomes about 33 minutes when the Job has no Pod | Substantive | `Makefile:111-121` | 3 |
| Documented longer run still stops at `-test.timeout 600s` | Substantive | `docs/local-integration-tests.md:196`, `test/k8s/README.md:69-70` | 3 |
| Docker 23.0 requirement conflicts with the `docker.io` install command | Substantive | `docs/local-integration-tests.md:35` | 2 |
| Minimum tool versions have no run behind them | Substantive | `docs/local-integration-tests.md:35-42` | 2 |
| Comment says a container that is slow to start never will | Substantive | `Makefile:104-108` | 1 |
| Fixed start limit missing from the timeout description | Substantive | `test/k8s/README.md:69` | 3 |
| Merge fix tested only with no user files | Substantive | `build/authz-agent-transfer/Dockerfile:43-45` | 3 |
| Sorted, NUL-separated pipeline has no stated reason | Substantive | `build/authz-agent-transfer/Dockerfile:43` | 1 |
| Commit states no run | Substantive | commit `f3b64e0` | 6 |
| "The test images" covers only two of four | Taste | `README.md:59` | 7 |
| Other prerequisite lists carry no versions | Taste | `README.md:81-83,121`, `test/parity/README.md:24` | 7 |

Not checked: the drift script cannot parse these file types, `docs-page-authoring` is not among the supplied skills, and there was no cluster, older Helm, Docker or `kubectl`, or network access to confirm the version and Debian package claims.
