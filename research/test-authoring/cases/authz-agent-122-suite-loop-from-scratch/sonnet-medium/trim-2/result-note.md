**Message for the author of the pull request**

I added `test/scripts/test-make-suite.sh`. It needs no cluster, and I ran it. It's a plain bash script with `ok:` and `FAIL:` lines, like `test-chart-render.sh` next to it.

**How it works**
- It runs `make e2e-suite` and `make parity-suite` with a fake `kubectl`, `helm` and `sleep` first on `PATH`.
- The fake `kubectl` rejects `wait`, as kubectl before 1.31 does.
- Its `logs` fails until N reads have been made. The real `logs -f` fails the same way while the container is being created.
- The fake `sleep` returns at once and records its argument, so the run takes about 10 seconds, not 3 minutes.
- For the argument split it uses `make -n`, so docker never runs.

**What it checks**
- **Container never starts:**
  - 90 failed reads of the log: make fails, prints "The <job> container did not start within 3 minutes:" and the Pod listing, and stops `helm test`.
  - It never calls `logs -f`.
  - The polling sleeps add up to 175–185 s.
  - This is done for both `e2e-suite` and `parity-suite`, which name different Jobs.
- **Container starts:**
  - Starting after 5 failed reads, or on the 90th poll, streams the log and prints no "did not start". Starting on the 90th poll is the boundary just inside the limit.
  - A failing suite still fails make after its log was streamed.
- **Argument split:**
  - `E2E_HELM_ARGS` reaches the agent and policy-admin installs but not the test stand.
  - `TEST_STAND_HELM_ARGS` reaches only the test stand.
  - Both are checked for the e2e and parity pairs.

**Red on the base commit:** I ran it against `HEAD~1:Makefile`, which I restored afterwards. 17 checks fail on the old Makefile, and all fail for the stated reason:
- The `wait --for=create` error shows up.
- The log isn't streamed.
- There's no "did not start" message.
- `E2E_HELM_ARGS` reaches the stand.

On the new Makefile all 33 checks pass. `shellcheck --severity=error` is clean.

I also added a CI step in `.github/workflows/integration-tests.yaml`, after "Render assertions", and listed the script in the gate in `test/readme.md`.

**Old and new time to fail, for a container that never starts**
- Old: `helm test` ran to its 15 m timeout, and the log was never streamed.
- New: about 3 m of polling, plus the time each `kubectl logs` call takes. The check is on the sum of the sleeps, not a clock.

**Proposed, not done**
- **`kubectl logs` has no timeout.** The deadline is checked per attempt, so a `logs` that hangs, for example an unreachable API server, would hold the target forever. This is the fault where one attempt waits longest. The fix is `--request-timeout` on that call, or a `timeout` around it. I didn't run it, and I didn't change production code.
- **The chart-files change in `build/authz-agent-transfer/Dockerfile`** (sorted, NUL-separated files) has no test. It needs docker, which I couldn't use. A test would build the stage with a file name containing a space, and with files in two orders, and compare the checksum of `realms`.
- **Docs and the SVT Compose revert to Keycloak 26.0** can't change behavior a test could see, so I wrote none.
- **Stack line:** the repo has no test stack line in its instructions. This harness is bash with hand-rolled `ok`/`FAIL` reporting, and each check reports independently. If you'd like that recorded, I'd propose a one-line addition to `AGENTS.md`. I haven't edited it.
