I added two test scripts for this change. All 19 checks pass on your commit, and 12 of them fail on the commit before it. Testing also turned up three problems in the new wait loop, which I did not fix. Nothing is committed, and the Makefile and Dockerfile are unchanged.

## Message for the author

### Tests added

**`test/scripts/test-make-targets.sh`** (15 checks) runs the real Makefile with stand-ins for `kubectl`, `docker` and `sleep`. Each install is rendered by the real `helm template`, and no cluster is needed.
- **Slow start:** on a `kubectl` without `wait --for=create`, `e2e-suite` and `parity-suite` stream the log of a container that starts after 170 s.
- **Never starts:** both targets print the notice and the Pod, stop `helm test` and fail. `e2e-suite` is also checked to give up after about three minutes.
- **Other outcomes:** a failing suite still fails the target. With `E2E_SUITE_TIMEOUT=2m`, shorter than the three minutes, the Pod is still printed.
- **Helm arguments:** `E2E_HELM_ARGS='--set TAG=…'` no longer reaches the test stand, and `TEST_STAND_HELM_ARGS` does. The product charts behave the other way round.

**`test/scripts/test-chart-files.sh`** (4 checks) runs the Dockerfile's own merge command. It covers the order of the user files, a file name with a space, and no user files at all. It uses the host's tools, not the image's busybox ones.

I put both scripts in the `chart` CI job and in `docs/local-integration-tests.md`. Removing the `kill`, the final `wait`, the sort or the NUL separation, or passing `E2E_HELM_ARGS` to the stand again, each makes a check fail.

### Problems in the new wait loop
The times below come from simulated runs on a virtual clock.

| Failure | Before | Now |
| --- | --- | --- |
| The Job exists but has no Pod (quota or admission refusal) | about 33 min, no Pod listing | about 33 min, then "did not start within 3 minutes" |
| `helm test` fails at once (no release) | 2 min, with kubectl 1.31 or later | 3 min, plus a misleading "did not start" notice |
| An API request hangs | not bounded | not bounded (from kubectl's defaults, not run) |

- **Cause:** the loop counts 90 attempts, not time. Without a Pod, `kubectl logs` waits 20 s per attempt by default. The CI job stops at 30 minutes, so the notice would never appear there.
- **Proposed fix:** use a 180 s deadline, add `--pod-running-timeout=1s --request-timeout=10s` to the polling call, and leave the loop once helm has exited. In a scratch copy this gave 181 s for the first case and an immediate exit for the second, and all 15 checks passed.
- **If you take it:** the test needs a stand-in `date` that reads its clock file, plus a check for each of the first two cases. I left those checks out because the no-Pod one would fail today.

### Not covered
- **Never-starting container on a real cluster:** `kind-e2e` and `kind-parity` only cover a suite that starts.
- **Keycloak 26.0 in the SVT stack:** no pull request check runs it, so dispatch the SVT load test once. The new tag also has no digest, unlike the one it replaced.
- **Version claims in the docs:** I did not check the Docker 23.0, Helm 3.14 and Helm 4.3 statements.
