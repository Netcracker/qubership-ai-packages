**Pull request note: tests for the suite-start wait, the 3-minute stop and `TEST_STAND_HELM_ARGS`**

I added `test/scripts/makefile-e2e.bats`, with 9 cases. Production code is untouched and nothing is committed. Run it with `bats test/scripts/makefile-e2e.bats`; it takes about 13 s.

**How it works**
- The first five cases run the real `make e2e-suite` and `make parity-suite`. `kubectl`, `helm` and `sleep` are fake scripts on PATH, so there is no cluster and the 3-minute poll costs no time.
- The fake `kubectl` behaves like one older than 1.31. It rejects `wait --for=create`, and `logs` fails until a set number of calls have failed.
- The fake `helm` runs until the log has been streamed, or until it is terminated, which it records.
- The last four cases use `make -n` and read the printed `helm upgrade` lines.

**Cases**
1. `e2e-suite` and `parity-suite` stream the suite log on a kubectl that rejects `wait --for=create`. `helm test` is waited for and exits.
2. A container that starts on the 90th and last poll is streamed and not stopped. This is the boundary just inside the limit.
3. A container that never starts makes both targets exit non-zero.
   - The output carries "The <job> container did not start within 3 minutes:" and the Pod listing.
   - `helm test` is terminated.
   - The polling pauses add up to 180 s.
   - Each target names its own Job.
4. `e2e-harness` and `parity-harness` pass `TEST_STAND_HELM_ARGS` to the test-stand install and not `E2E_HELM_ARGS`.
5. Two controls: `e2e-install` and `parity-install` still pass `E2E_HELM_ARGS` to the agent and policy-admin installs and not `TEST_STAND_HELM_ARGS`.

**Red run:** with the Makefile from `HEAD~1`, cases 1–7 fail. On the old Makefile the 3-minute report and the `TEST_STAND_HELM_ARGS` pass-through are missing, and `logs -f` runs before the container has started, so nothing is streamed. The two controls pass on both. I restored the Makefile afterwards; `git status` shows only the new file.

**Proposed, not done**
- **CI.** Nothing runs this file yet. It needs a step such as `bats test/scripts/makefile-e2e.bats` in `integration-tests.yaml`, and bats on the runner. I left the workflow alone.
- **Stack line.** The repository has no bats tests and no line naming a stack. If you agree, I'd add `Tests: bats for Makefile and shell, with fakes of kubectl and helm on PATH` to `AGENTS.md`. The harness facts I found: a failing `[ ]` prints no operands, so the file uses small `expect_*` helpers that print got and want; bats reports each `@test` by name.
- **Wait that can hang.** `kubectl logs` has no `--request-timeout`, so a hung API server could stall one poll past the 3 minutes. The old `wait` had `--timeout=2m`. I did not test this because a fake would have to hang; I'd add `--request-timeout` and a case for it.
- **Old-versus-new failure durations.** The commit message gives the old failure as 15 minutes on a container that never starts, against about 3 minutes now. I measured neither on a cluster, so that comparison is unverified.
- **Sorted, NUL-separated user merge in `build/authz-agent-transfer/Dockerfile`.** It is observable only by running the Docker stage. I would not copy the `RUN` line into a test. It needs an owed `docker build` run with two user files in unsorted order and one file name with a space. The `testdata/realm/` directory has no user files today, so I had nothing to feed it.
- **No tests, and why.** The Keycloak 26.0 revert in the SVT compose file is a configuration decision with no SVT run behind it, and the doc and README edits cannot change behavior.
