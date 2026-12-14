I added one test script and wired it into CI. Nothing is committed and the production code is unchanged. On this change all 37 checks pass. On the commit before, 15 of them fail, each on the symptom the change fixes.

Here is the message I'd leave for the PR author:

---

**Tests added**

`test/scripts/test-k8s-targets.sh` is a new script in the style of `test-chart-render.sh`: it reports every failed check by name, then a summary. It runs the real Makefile targets with fake `kubectl`, `helm` and `sleep` first on PATH, so no cluster is needed and the 3-minute wait takes no real time. The fake `kubectl` rejects `wait --for=create` the way kubectl before 1.31 does. I added a step for it to the `chart` job in `integration-tests.yaml`.

- **`e2e-suite`, waiting for the container to start:**
  - The log is readable at the 1st read, at the 6th, and at the 90th (the last one, about 3 minutes in). In each case the target streams the log and exits 0.
  - The log is never readable: the target fails, prints `The runtime-suite container did not start within 3 minutes:` and the Pod listing, and stops `helm test`. It reads the log exactly 90 times, sleeps 180 s in total, and never runs `logs -f`.
  - The suite itself fails: the target exits non-zero after streaming the log.
  - `helm test` fails before the Job runs: the target exits non-zero and shows helm's error.
- **`parity-suite`:** the same macro with the `parity-suite` Job. If the Job appears late, its log is followed; if it never starts, the message and the Pod listing name it.
- **`E2E_HELM_ARGS` and `TEST_STAND_HELM_ARGS`:** for both e2e and parity, one run sets `TAG` differently in each variable. The test stand gets only `TEST_STAND_HELM_ARGS`, and `authz-agent` and `authz-policy-admin` get only `E2E_HELM_ARGS`. The stand reads `TAG` and `IMAGE_PULL_POLICY` in `templates/suite.yaml:40-41`, `pip-stub.yaml:40-41` and `tenant-manager.yaml:34-35`.

**Red on the base commit:** I ran the same script against the previous commit's tree. These checks fail there:
- the log is not streamed when the Job appears after the first read (the old kubectl case);
- the "did not start" message and Pod listing are missing, `helm test` is not stopped, and the 90 reads never happen;
- the test stand receives `--set TAG=from-e2e-args`.

These pass on both commits, as they should: "log readable at once", "suite fails", "helm fails early", and the agent and policy-admin installs.

**How the old and new waits fail** (old timings read from the old recipe; new ones from the runs, with sleep faked):

| Fault | Old | New |
| --- | --- | --- |
| Container never starts (`ErrImageNeverPull`), the common one | About 15 min (`E2E_SUITE_TIMEOUT`), ending with helm's `Error: timed out waiting for the condition`. On kubectl before 1.31 it also printed `unrecognized condition` and the log was never streamed. | About 3 min: 90 reads plus 180 s of sleep. Prints the message and the Pod listing, then exits 1. |
| Job exists but has no Pod (admission rejects it, or a quota) | About 33 min, the same loop plus 20 s for `logs -f` | 90 × (20 s + 2 s) = **1,980 s, about 33 min** in the simulated run, then a message that says "within 3 minutes" |

The second row comes from kubectl itself: `kubectl logs job/<name>` waits up to `--pod-running-timeout`, 20 s by default, for a Pod to appear (`k8s.io/kubectl@v0.35.0` `pkg/cmd/logs/logs.go:117` and `pkg/polymorphichelpers/helpers.go:61-75`). The new wait is no slower than the old one on that fault, but the "about three minutes" in the commit message and in the error message do not hold there. On that fault, `helm test` has already timed out at 15 minutes when the kill runs.

**Proposed, not done:**
1. Bound the whole wait at 3 minutes. Add `--pod-running-timeout=2s` (or similar) to the polling `kubectl logs`, and leave the loop when helm has exited (`kill -0 $$helm_pid || break`). Today a `helm test` that fails at once, for example on a missing release, still makes the target poll for 3 minutes before reporting "did not start". With that fix in, add a "Job without a Pod" case to the script; the fake only needs to count 20 s per failed read.
2. No `kubectl` call in the recipe has a `--request-timeout`, so an API server that stops answering holds a read forever. The old recipe had the same problem.
3. The `chart-files` Dockerfile stage (sorted, NUL-separated user files) has no test here, because checking it needs `docker build`. `test/parity/suite/testdata/realm/` currently holds no JSON files, so CI's `make test-stand-files` exercises only the empty-input path. Worth adding to the `chart` job after that step: build twice with two user files, one with a space in its name, and check that the users come out in path order with the same `checksum/realms`.
4. The Keycloak 26.0 Compose revert and the doc changes owe no test here; the SVT run is the evidence for the revert.

I ran the script on macOS with GNU make 3.81. The CI step on Ubuntu (dash, make 4) has not been run yet.

---

Files:
- `test/scripts/test-k8s-targets.sh` (new)
- `.github/workflows/integration-tests.yaml` (new step, plus the header comment updated to mention it)
