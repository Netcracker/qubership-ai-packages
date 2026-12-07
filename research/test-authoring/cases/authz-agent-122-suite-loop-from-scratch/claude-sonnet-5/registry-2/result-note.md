All green. Here's the message I'd leave for the PR author:

---

I added the tests the last commit owed for the parts of `run-suite` and the Makefile that a `make -n`/fake-tool run can exercise without a cluster. No production code changed.

**`test/k8s/run-suite.bats`** (plus its fakes under `test/k8s/testdata/run-suite/`) exercises the `run-suite` macro — the shared body of `e2e-suite` and `parity-suite` — against fake `kubectl`/`helm`, with a fake `sleep` on `PATH` collapsing the 3-minute poll so the never-starts case runs in seconds instead of minutes:
- a container that starts after a retry streams its log, and the fake `kubectl`'s `wait` subcommand (which fails exactly as a pre-1.31 kubectl would on `--for=create`) is never called — this is the regression test for the fixed bug, and I confirmed it's red on the parent commit (`wait --for=create` does get called there).
- a container that starts on the 90th and last poll attempt still streams its log — the boundary of the new retry count.
- a container that never starts: `run-suite` fails inside a few seconds with the "did not start within 3 minutes" message and the pod listing, and kills `helm test` before it would otherwise finish on its own (asserted by the fake helm's "completed" marker never being written) — confirmed red on the parent commit, where the same scenario just hangs past a short bound with no diagnostic, since that mechanism didn't exist yet.

**`test/k8s/helm-args-routing.bats`** covers the `TEST_STAND_HELM_ARGS`/`E2E_HELM_ARGS` split via `make -n` dry runs: `e2e-harness`/`parity-harness` get `TEST_STAND_HELM_ARGS` and not `E2E_HELM_ARGS` on the test-stand install, and `e2e-install`/`parity-install` get `E2E_HELM_ARGS` on the product-chart installs, not `TEST_STAND_HELM_ARGS`. Confirmed red on the parent commit (it sent `E2E_HELM_ARGS` to the test stand too).

**Proposed, not done:**
- The `chart-files` Dockerfile stage's sort/NUL-separated fix (the `find users -name '*.json' | sort -z | xargs -0 cat | jq --slurpfile ...` pipeline) is unit-testable in principle, but the production command writes to absolute container paths (`/out`, `/root/.jq`) and can only be exercised faithfully through `docker build --target chart-files`, which I was told not to run. `test/parity/suite/testdata/realm/` also currently has no fixture `*.json` files, so the merge path is dormant today. I'd suggest either a docker-based test guarded behind a tag, or restructuring the script into a standalone shell script under `build/authz-agent-transfer/` that a test could call directly with injected paths.
- The Keycloak version revert in `test/svt/common/compose/docker-compose.yml` (26.3.5 → 26.0) changes real runtime behavior but can only be verified by actually starting the Compose stack, which is out of scope here.
- Doc-only changes (`README.md`, chart README, `docs/local-integration-tests.md`) own no tests.
