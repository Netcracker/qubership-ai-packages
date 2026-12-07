All green. Here's the message for the PR author:

**Tests added:** `test/k8s/run-suite.bats`, with fake `kubectl`/`helm`/`sleep` fixtures under `test/k8s/testdata/run-suite/` so the suite needs no cluster, Docker, or real kubectl/helm.

- *`e2e-suite` streams the suite log on a kubectl that rejects `wait --for=create`* — reproduces the exact bug: a fake kubectl whose `wait` subcommand fails (pre-1.31 kubectl) must still see its suite log streamed. Red on the parent commit (log never appears, though `make` still exits 0); green now, and also asserts `kubectl wait` is never invoked anymore.
- *`e2e-suite` stops helm test when the suite container never starts, rather than waiting out its timeout* — simulates `ErrImageNeverPull` (kubectl logs never succeeds) with a fake helm that would run for 60s unless killed. Red on the parent commit (waits the full 60s, exits 0, helm "completes"); green now (fails fast, prints the pod listing, and the helm process is killed before it can complete).
- *`parity-suite` polls and streams the parity-suite Job's own log* — a light check that the shared `run-suite` macro is wired correctly for the second call site (job name `parity-suite`, not `runtime-suite`).
- *`e2e-harness`/`parity-harness` install the test stand with `TEST_STAND_HELM_ARGS`, not `E2E_HELM_ARGS`* (via `make -n`) — red on the parent commit, which still threaded `E2E_HELM_ARGS` into the test-stand install.
- *`e2e-install`/`parity-install` still install with `E2E_HELM_ARGS`* — the control for the above: proves the split didn't also cut the product charts off from their own argument, on both commits.

I verified all five against `HEAD~1`'s Makefile to confirm they're red there and green on `HEAD`.

**Not covered, proposed but not done:**
- The `chart-files` Docker stage's fix (sorted, NUL-separated file list; quoting the filename-with-space bug) isn't tested — it runs inside `docker build`, which I was told not to invoke. It's a real bug fix (determinism + a quoting bug) and would be worth a small test that runs the equivalent `find ... -print0 | sort -z | xargs -0 ... | jq` pipeline directly against a fixture directory with a space in a filename, if someone wants to add it outside this environment's constraints.
- The Keycloak 26.0 downgrade in `test/svt/common/compose/docker-compose.yml` is a config-only revert with no behavior to unit-test; I left it untouched.
- I did not add a wall-clock assertion for the "3 minutes" bound itself — the loop's `sleep` is stubbed out for speed, so the test checks the mechanism (gives up, kills helm, reports) rather than the literal duration.
