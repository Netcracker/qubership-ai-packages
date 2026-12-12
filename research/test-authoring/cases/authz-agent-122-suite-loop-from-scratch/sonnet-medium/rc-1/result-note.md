**Message for the pull request author**

The commit changes behaviour and added no tests. I added `test/scripts/test-suite-targets.sh`, a bash test in the style of `test-chart-render.sh`. It runs the real `make e2e-suite` and `make parity-suite` against a fake `kubectl`, `helm` and `sleep` on `PATH`. The fake `kubectl` rejects `wait`, the way a kubectl older than 1.31 rejects `--for=create`. The fake `sleep` records its argument, so the three minutes are counted, not waited. No cluster is touched. The script runs in about 7 seconds, passes, and `shellcheck --severity=error` is clean.

**What the test covers**
- **Container never starts** (e2e-suite, and parity-suite once):
  - The target fails with the "The `<job>` container did not start within 3 minutes:" line.
  - It prints the Pod with `get pods -l job-name=<job> -o wide`, in the right namespace.
  - It reads the log 90 times and sleeps 180 seconds in total.
  - It stops `helm test`, and it never runs `logs -f`.
- **Job appears late on a kubectl that refuses `wait`** (log readable on the 4th attempt): the log is followed and printed, the loop stops at attempt 4, and no start failure is printed. This is the old bug. parity-suite has the same case.
- **Suite fails after starting** (`helm test` exits 1): the log is still streamed and make fails.
- **Which install arguments reach which chart**, read from `make -n`:
  - `e2e-harness` and `parity-harness` pass `TEST_STAND_HELM_ARGS` to the stand and never pass `--set TAG=…` from `E2E_HELM_ARGS`.
  - `e2e-install` and `parity-install` still pass `E2E_HELM_ARGS` to the agent chart and never pass the stand's arguments.
  - I used `--set TAG=…` and `--set IMAGE_PULL_POLICY=…` because the stand reads both for its own images.

**Evidence the tests can fail:** I ran the script against the Makefile from `HEAD~1`. 14 checks fail there, each on the symptom it names:
- `e2e-suite` passes when the container never starts, where it should fail.
- There is no start-failure message and no Pod listing.
- `helm test` is not stopped.
- The old loop is skipped, so the log is never read.
- `E2E_HELM_ARGS` reaches the stand.

**Not done, proposed:**
1. **Wire the script in.** `test/scripts/test-chart-render.sh` is listed in `test/readme.md` and the README, but I did not add this one. Nothing runs it in CI, so someone has to add it to the minimum CI gate and to `docs/local-integration-tests.md`, section 7.
2. **Production fault: a hanging `kubectl logs`.**
   - Each attempt runs `kubectl logs` with no request timeout, so one unreachable API server blocks the loop for good.
   - The old loop had the same gap, so this is not a regression. But the "about three minutes" in your commit message only holds when each attempt returns at once. The real bound is 90 × (attempt + 2 s).
   - I wrote no test for it because it can only pass with a production change, such as `--request-timeout=10s` on the probe or a deadline around the whole loop.
3. **Old and new durations for the never-starts fault.** The old target waited out helm's 15-minute timeout (`E2E_SUITE_TIMEOUT`) and printed helm's own timeout error. The new one stops after 180 s of sleeps and prints the Pod. That is faster, so no deadline is owed. I did not run the old mechanism on this fault, only read its code.
4. **The chart-files stage in `build/authz-agent-transfer/Dockerfile`** (sorted, NUL-separated user files) has no test.
   - It needs two checks: the merged realm is the same whichever order `find` prints the files, and a file name with a space survives.
   - I could not do this without Docker, and a copy of the pipeline would test the copy.
   - The honest options are a test that extracts that `RUN` line from the Dockerfile and runs it with `jq` on a fixture tree, or a CI step that builds the `chart-files` target twice.
5. **SVT Compose Keycloak revert to 26.0:** I added no test. It is a version pin, and a test would restate the constant.
6. **Stack line for `AGENTS.md`:** I propose none. Shell tests here are plain bash scripts that print `ok:` and `FAIL:` lines and exit non-zero, and `test-chart-render.sh` already shows that convention.

I changed no production code and did not commit.
