# Final review of `5dcb6be..f3b64e0`

**Inputs**
- I read the diff, the task statement and the commit message. No pull request title, description or merge base was handed over, and no previous report exists.
- The change is a Makefile, a Dockerfile, a Compose file and docs pages, so items use the §2a analogues.
- The drift script and its `--history` mode ran and listed nothing, because these files have no members for it to parse.
- There is no cluster, so I ran the real `run-suite` recipe against stub `kubectl` and `helm`. I also ran the real `kubectl` 1.33.9 against a local fake API server.

## Item 1: comments consistent with the code and with each other

**1a. Substantive: the three-minute limit is not three minutes.**
- **Where:**
  - `Makefile:104-107`: "the loop polls for up to three minutes. A container that has not started by then … will not"
  - `Makefile:115`: "did not start within 3 minutes"
  - Commit message: "fail after about three minutes … when the suite container does not start"
- **Why it is false:** The loop counts 90 attempts, not time. The cost of an attempt depends on the fault, as item 3a-1 (*Finding 3a*) below measures. "Will not" is also too strong: a Pod that is `Pending` for CPU, or still pulling an image, can start later.
- **If declined:** a reader trusts a limit that can run to about 33 minutes.
- **Request:** after fixing finding 3a, state the real deadline, and say that the target gives up rather than that the container will never start.

**1b. Substantive: "the test images" is too broad.**
- **Where:** `README.md:59`: "CI builds them, with the test images and the transfer image, from the component list".
- **Why it is false:** The list holds `pip-stub` and `parity-suite` only. The runtime-suite and tenant-manager images are not in it, and the chart README says the tenant-manager image is not published.
- **If declined:** a reader looks for published images that do not exist.
- **Request:** name `qubership-authz-pip-stub` and `qubership-authz-parity-suite`.

No comment narrates the change, and I found no coined term.

## Item 2: claimed cases covered

| Claimed case | Handled at | Result |
| --- | --- | --- |
| Helm version in the `helm test --logs` explanation | chart `README.md:61-62` | Covered as the comment asked. The 3.15.2 source confirms the Helm 3 error. |
| Suite timeouts in the override list and local guide | `test/k8s/README.md:69`, `docs/local-integration-tests.md:196` | Listed, but the remedy is incomplete (finding 3b) |
| Ownership row covers parity | `docs/local-integration-tests.md:193` | Covered |
| `kubectl wait --for=create` needs 1.31 | `Makefile:113` | Covered, condition removed |
| Suite that never starts | `Makefile:113-118` | Covered for a Pod in `ErrImageNeverPull`, not for a Job with no Pod (finding 3a) |
| File order and names with spaces | `build/authz-agent-transfer/Dockerfile:43-45` | Covered. BusyBox plus `jq` gave sorted output, kept a name with a space, and accepted an empty directory. |
| `E2E_HELM_ARGS` reaching the stand | `Makefile:93`, `:164` | Covered. `make -n` shows only `TEST_STAND_HELM_ARGS` there. |
| SVT Keycloak version | `docker-compose.yml:3` | Covered. The file equals its version at `b7064c7`. |
| "CI builds both", "two-entry array" | `README.md:59`, `docs-for-publication-task.md:77` | Second covered, first replaced by finding 1b |

**Commands the change documents**

| Command | What runs the same form | Result |
| --- | --- | --- |
| `make e2e-down`, then `make e2e` or `make parity` | none for `e2e-down`; CI runs the steps of the other two | Deleting the cluster removes the old objects, so the outcome holds |
| `make parity-suite PARITY_SUITE_TIMEOUT=5h30m` | none | Does not deliver a longer run (finding 3b) |
| `docker build --output` on Docker 23.0 or later | CI, on the runner's Docker | Fails without buildx (finding 2a) |

**2a. Substantive: Docker 23.0 is not a sufficient prerequisite.**
- **Where:** `docs/local-integration-tests.md:35`: "23.0 or later, where BuildKit is the default builder".
- **What happens:** BuildKit is the default only where the buildx plugin is installed. I ran a 29.8.1 client without the plugin. It fell back to the legacy builder and failed with `unknown flag: --output`.
- **Why it matters here:** The page's own install step at line 52 is `apt-get install -y docker.io`. As far as I know, Debian and Ubuntu package buildx separately; I did not check that on a host.
- **If declined:** a reader who follows the page can fail at `make test-stand-files`.
- **Request:** name buildx as a prerequisite, add its package to the install command, and use `docker buildx version` as the check.

Read the other way, every hunk that changes behavior or a version is claimed by the commit message.

## Item 3: boundaries, partitions, and the negative control

**3a. Substantive: a Job with no Pod, or a `helm test` that fails at once, is reported late or wrongly** (`Makefile:113-118`).

| Fault | Target before the chart (`58316ca`) | Parent commit | This change |
| --- | --- | --- | --- |
| Pod in `ErrImageNeverPull` | 3 min | `helm test` timeout, 15 min | About 3 min, prints the Pod |
| Job exists, no Pod (quota, Pod Security, missing ServiceAccount) | At most its 3-minute wait | About 33 min | About 33 min, prints `No resources found` |
| `helm test` exits at once | Not applicable | About 2 min | About 3 min, blames the container |

- **No Pod:** `kubectl logs job/<name>` waits for a Pod for its default `--pod-running-timeout` of 20 s. One attempt measured 20.16 s, so 90 attempts with 2-second sleeps take about 33 minutes. That is computed, not run in full. It outlasts both the 15-minute `helm test` timeout and CI's `timeout-minutes: 30`, so CI would cancel the job before the message prints.
- **Early `helm` failure:** with a stub that printed `release: not found`, the recipe still made all 90 attempts. It then printed "container did not start" and `kill: No such process`.
- **If declined:** the half-hour hang that the review comment objected to remains for this fault.
- **Request:**
  - Bound the whole wait by wall-clock time at three minutes, last attempt included, with a short `--pod-running-timeout`.
  - Leave the loop when `helm` has exited, and return its status.
  - Print the Job's events as well, because the Pod list is empty in this case.
  - Run both faults and record the duration and output.

**3b. Substantive: raising the two documented limits does not lengthen the suite.**
- **Where:** `docs/local-integration-tests.md:196`, `test/k8s/README.md:69-70`.
- **What happens:** Both suites pass `-test.timeout 600s` in `suite.args` (`helm-templates/authz-test-stand/values.yaml:95-96`, `test/k8s/test-stand-values.yaml:55-56`). With the deadline and `PARITY_SUITE_TIMEOUT` both raised to 5h30m, the test binary still stops itself after 10 minutes.
- **Missing step:** the deadline is a chart value, so it takes effect only after `make e2e-harness` or `make parity-harness`. Neither page says so.
- **If declined:** the documented remedy fails at 10 minutes.
- **Request:** name `-test.timeout` as the third limit and add the harness step, or derive the test timeout from `suite.activeDeadlineSeconds` in the chart.

The controls I ran behave: a suite that starts streams its log and exits 0, and an empty users directory leaves the realm unchanged.

## Item 3a: level, placement, and the environment

None. The analogue is file placement and the repository's gates: each text sits beside its siblings, and CI runs the edited harness and suite targets. The missing fault runs are filed under findings 3a and 6a.

## Item 4: names by content, not by position

None. I checked the added comments, table rows and messages; targets, variables and files are referred to by name.

## Item 5: the failure report

None beyond finding 3a. The change adds no assertions. The analogue is the recipe's failure message, which names the Job and lists its Pod when one exists.

## Item 6: what the writer says it verified

**6a. Substantive: no run is stated.**
- **Where:** commit `f3b64e0`. The message describes the new failure output but gives no run of it, no build with a reordered or spaced file name, and no run on the minimum versions it documents.
- **If declined:** the 3-minute claim stays unchecked, and it is false for one fault.
- **Request:** state the `ErrImageNeverPull` run with its duration and output, and the Helm 3.14 and Docker 23.0 runs, or say these were not run.

## Item 7: siblings of the change

None beyond the findings above.
- **`run-suite`:** it has two callers, `e2e-suite` and `parity-suite`, and both get the fix and its remaining defect.
- **`TEST_STAND_HELM_ARGS`:** `test/k8s/README.md` is the only page that lists the override variables, and it includes the new one.
- **Old texts:** I found no remaining "two-entry" or `--for=create`, and no text that still says `E2E_HELM_ARGS` reaches the stand.

## Item 8: cases added at one site

None. A docs page or a configuration has no members, and without a merge base the range is this single commit.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| 3a. A Job with no Pod holds the target about 33 min, and an early `helm` failure is misreported | Substantive | `Makefile:113-118` | 3 |
| 3b. The timeout remedy omits `-test.timeout 600s` and the harness step | Substantive | `docs/local-integration-tests.md:196`, `test/k8s/README.md:69-70` | 3 |
| 2a. Docker 23.0 without buildx cannot run `docker build --output` | Substantive | `docs/local-integration-tests.md:35`, `:52` | 2 |
| 1a. The three-minute claim is false for some faults | Substantive | `Makefile:104-107`, `:115`, commit message | 1 |
| 1b. "The test images" includes two images CI does not build from that list | Substantive | `README.md:59` | 1 |
| 6a. No run of the new failure path or the minimum versions is stated | Substantive | commit `f3b64e0` | 6 |

**Not checked:** the pull request's title and description (not handed over), Helm 4.0 to 4.2 and Helm 3.14 behavior, and anything that needs a real cluster.
