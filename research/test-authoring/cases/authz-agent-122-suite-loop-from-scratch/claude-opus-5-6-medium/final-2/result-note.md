I added `test/scripts/test-make-targets.sh`, which checks the suite and install targets without a cluster. All 10 checks pass on your commit, and all 10 fail with the parent commit's Makefile. They also exposed two defects in the new wait loop, which I left unfixed. No production code changed, and nothing is committed.

## Tests added
The script runs the real targets under `make` with fake `kubectl`, `docker` and `sleep`, plus a simulated `helm test`. Chart installs go through the real `helm template`. Time is simulated, so the whole run takes about 12 seconds.

| Check | Targets | Why |
| --- | --- | --- |
| The log is streamed when `kubectl` rejects `wait --for=create` | e2e, parity | The reported bug |
| A container that starts at 170 seconds is still waited for | e2e | Nothing is cut off early |
| A failed suite fails the target after its log | e2e | Helm's failure must reach `make` |
| A container that never starts fails the target within about three minutes, lists the Pod and stops `helm test` | e2e, parity | The new failure path |
| `E2E_HELM_ARGS` changes only product images, and `TEST_STAND_HELM_ARGS` only stand images | e2e, parity | Uses `TAG` and `IMAGE_PULL_POLICY`, the only two top-level keys the charts share |

I also broke the Makefile in eight ways, such as not stopping Helm or losing its exit status, and each one failed at least one check. The checks pass with `dash` as the recipe shell too.

The script runs as a new step in the CI `chart` job. I also listed it in `test/readme.md` and `docs/local-integration-tests.md`.

## Defects to fix in this PR
1. **An early `helm test` failure is reported late and misleadingly.** With a missing release, for example:
   - The old target failed after 2 minutes with Helm's own status. The new one takes 3 minutes, says the container did not start, and exits 1.
   - `E2E_SUITE_TIMEOUT` below 3 minutes should hit the same problem, though I didn't run that.
   - Adding this before `sleep 2` fixed it in a scratch copy, where it failed at once with Helm's status and all 10 checks passed:
     ```
     kill -0 $$helm_pid 2>/dev/null || { wait $$helm_pid; exit $$?; };
     ```
2. **"Within 3 minutes" is not a real limit.** The loop counts 90 attempts, not time. If each `kubectl logs` call takes 10 seconds, it waits 18 minutes. The old loop did this too, but the new message promises a time. I suggest a deadline on the whole wait plus `--request-timeout` on each call.

I left out tests for both because they would fail today; add them with the fixes.

## Not covered
- **Realm file merge:** I ran the new pipeline by hand, without Docker. It sorted the files, handled a name with a space and accepted an empty directory; the old one failed on the space. An automated test needs a `docker build` with sample user files, because the repository has none.
- **Keycloak 26.0 in the SVT stack:** this needs an SVT run, which I couldn't do here.
- **Real cluster behavior:** the fakes only imitate `kubectl` and `helm test`. CI's `make e2e-suite` and `make parity-suite` cover the success path. Run the `ErrImageNeverPull` case once on kind and put the time and output in the PR.
