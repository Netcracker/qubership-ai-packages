I added 13 checks for this change in `test/scripts/test-k8s-targets.sh`. All 13 pass on your commit; 11 fail on its parent, each showing the old problem. While writing them I found that **the three-minute limit doesn't hold when the Job never gets a Pod** (first item under "Not done").

No production code changed and nothing is committed. The script needs no cluster or Docker: it runs the real `make` targets with stand-ins for `kubectl`, `docker`, `sleep` and `helm test`, plus the real `helm template`. It takes about 30 s, longer on a busy machine.

## Tests added

| What is checked | Why |
| --- | --- |
| `e2e-suite` and `parity-suite` stream the log when `kubectl` rejects `--for=create` and the container starts after 170 s | The reported bug, just inside the limit |
| Both targets fail at 180 s, print the Pod and stop `helm test` when the container never starts | The new failure path; the parent waited 900 s and printed no Pod |
| With `E2E_SUITE_TIMEOUT=2m`, Helm times out first and the Pod is still printed | The other limit on the same wait |
| `e2e-suite` fails when the suite it streamed fails | Passes on the parent too; fails if the final `wait` is lost |
| `e2e-harness` and `parity-harness` ignore `TAG` and `IMAGE_PULL_POLICY` from `E2E_HELM_ARGS`, but take them from `TEST_STAND_HELM_ARGS` | Both charts read these two keys |
| The parity realm lists users in path order, accepts a file name with a space, and works with no user files | Runs the Dockerfile's own `RUN` step; the no-files case passes on the parent too |

I also added the script to the `chart` CI job and to section 7 of `docs/local-integration-tests.md`.

## Not done: please decide
1. **A Job that never gets a Pod takes about 33 minutes to fail, not 3.** This happens if a quota or Pod Security admission rejects the Pod.
   - **Cause:** each `kubectl logs job/…` call waits up to 20 s for a Pod, and the loop makes 90 calls. In simulation it took 1980 s, and the parent about 2000 s, so this isn't new. It does contradict the new message and docs, and exceeds the CI job's 30 minutes.
   - **Suggested fix (untested):** pass a short `--pod-running-timeout` and put a real deadline on the whole loop. I left the test out because it would fail today.
   - **Also useful:** the Pod listing is empty here, so print `kubectl describe job` too.
2. **If `helm test` exits at once, for example because the release is missing, the target now takes 3 minutes to fail instead of 2.** It then blames the container. Ending the loop once Helm has exited would fix both.

## Not covered
- **Real tools:** no real cluster, `kubectl` or `docker build` was involved. I based the stand-in's `kubectl` failures on its source. The existing `kind-e2e` and `kind-parity` jobs cover only a normal start.
- **Keycloak 26.0 in the SVT stack:** only the manually started `svt-load-test.yaml` workflow exercises it. Run it once before merging. The image also lost its digest pin.
