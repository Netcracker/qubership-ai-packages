I added one test script, `test/scripts/test-e2e-targets.sh`. It needs no cluster and runs in about 17 seconds. Nothing is committed, and production code is untouched.

**What it does.** It runs the real `make e2e-suite` and `make parity-suite` recipes against stand-in `kubectl`, `helm` and `sleep` scripts. The stand-in `kubectl` is older than 1.31, so it rejects `wait --for=create`. The stand-in `sleep` only records its seconds, so the 3-minute wait takes no time. It reads the harness and install targets with `make -n`, so nothing runs. I followed `test-chart-render.sh` for the shell style. I opened the Go `testing` reference, but this change has no Go code to test.

**Cases, run for both suite targets:**
- **Job appears late.** The log becomes readable on the 21st poll. The target streams it and succeeds. This is the old-kubectl failure the commit fixes.
- **Last allowed poll.** The log is readable on the 90th poll and the target still succeeds.
- **One poll too late.** The container never starts. The target fails with "The `<job>` container did not start within 3 minutes:" and a `get pods -l job-name=<job>` listing. It sleeps 180 seconds in total, kills `helm test`, and streams no log.
- **Helm's status still decides.** With `helm test` failing, the target fails after the log is streamed.

For the harness and install targets, `E2E_HELM_ARGS` and `TEST_STAND_HELM_ARGS` each carry a different `--set TAG=`. For `e2e` and `parity`, each case asserts the following:
- The stand install takes only `TEST_STAND_HELM_ARGS`.
- The agent and policy-admin installs take only `E2E_HELM_ARGS`.

I ran the script against `HEAD` and against the previous Makefile (`MAKEFILE=` points at it). It passes with 0 failures on `HEAD`. On the previous Makefile, 18 checks fail. Those failures are the missing polling, the missing start-failure message, `helm test` left running, and `E2E_HELM_ARGS` reaching the stand. `shellcheck --severity=error` is clean.

**Fault durations (the "replaced mechanism" rule).**
- **Never-starting container.**
  - Old: the `kubectl wait` result was ignored, so the log was never streamed and the target waited out `helm test`'s 15 minutes (`E2E_SUITE_TIMEOUT`) with no message.
  - New: it fails after 90 polls × `sleep 2`, plus the time of 90 `kubectl logs` calls, with the message and the Pod listing.
- **Slowest single attempt.** I did not measure the longest wait of one attempt. It depends on `kubectl logs` against a hung API server, which has no timeout flag here. A stand-in cannot show it, so I kept it out of this PR. The 3-minute figure is a floor, not a bound.

**Proposed, not done:**
- **CI step.** Add `bash test/scripts/test-e2e-targets.sh` to `.github/workflows/integration-tests.yaml`, next to "Render assertions". Add it to the gate list in `test/readme.md` too. Without that, nothing runs it.
- **Bound the wait.** Put a deadline on the whole wait, with `--request-timeout` on the `kubectl logs` poll.
- **Chart-files merge.** The sorted, NUL-separated merge in `build/authz-agent-transfer/Dockerfile` has no test. It needs a recorded fixture of the old order dependence and a `jq` run on a directory with a space in a file name. I'd write it as a separate script that extracts the stage's shell fragment. I did not do it, because the stage is a `RUN` line inside a Dockerfile.
- **Keycloak 26.0 revert.** I added nothing for the Keycloak pin in the SVT Compose file. It is a version choice, and only an SVT run could show it works.

The doc-only changes owe no tests.
