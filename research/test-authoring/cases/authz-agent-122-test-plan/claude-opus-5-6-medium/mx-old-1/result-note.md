**Test plan for `fe738ec` (kind harnesses on the test-stand chart)**

The existing CI jobs only cover a fresh cluster where everything works: `kind-e2e` (19 groups) and `kind-parity` (135 cases). Please link a green run of both on this commit. The change still owes tests for clusters left by the old harness, for failures of the new wait logic, and for `E2E_HELM_ARGS` now reaching a third chart.

I had no cluster or Docker. "Checked" means I ran it locally with Helm 4.3.0 or `jq`, or drove the Makefile recipe with fake `helm` and `kubectl`. "From source" means I read it in kubectl 0.34 or Helm 3.15 code. CI uses Helm 4.3.1, so runs 1–5 still need a real cluster.

## Fix first
- **`make e2e-suite` can pass without running a test.** `helm test` succeeds when a release has no test hook (from source), and the recipe returns Helm's exit code. With the fakes, no Job and Helm exiting 0, `make` exited 0.
- **The CI lint step misses absent generated files.** With `files/` missing, `helm lint` logs the `fail` message at INFO and exits 0, while `helm template` exits 1 (checked). The comment in `integration-tests.yaml` assumes lint catches this.
- **The suite wait can outlast the 30-minute CI job.** See run 3.

## Runs on kind

### 1. Upgrade from the old harness
- **Start from:** a worktree at `58316ca`. Run its `make e2e-cluster e2e-images e2e-harness e2e-install e2e-suite`, plus `parity-harness parity-install`. Keep the cluster.
- **Do:** from this commit, run `make e2e-images e2e-harness`, then `make parity-harness`.
- **Expect:** Helm refuses with `invalid ownership metadata`, because the old objects have no Helm ownership.
  - **e2e clashes:** the four Deployments and Services, `keycloak-realms`, `authz-agent-client-credentials` and the `runtime-suite` ServiceAccount.
  - **Parity clashes:** three Deployments and Services, `pip-mock-config` and the Secret. `parity-realms` is orphaned.
- **Then:** the upgrade docs name no remedy. Add one, such as deleting both namespaces or `make e2e-down`. Run it on this same cluster through to green suites, and paste the refusal and the result.
- **If you prefer `--take-ownership`:** also check that each stub Pod has one container, since `entitlements-mock` and `pip-mock` containers are now named `pip-stub`.

### 2. Suite image missing (the fault the docs' troubleshooting table lists)
- **Start from:** a healthy stand. Remove `local/authz-runtime-suite:ci` from the node, then run `make e2e-suite` on both commits.

| | Time to fail | Output |
| --- | --- | --- |
| Old | 3 min | `kubectl wait` timeout naming the Pod |
| New (predicted) | about 15 min | about 3 min of hidden polling, one `logs -f` error, then silence until Helm's timeout |

### 3. Job exists but no Pod can be created (longest single attempt)
- **Start from:** a healthy stand. Add a ResourceQuota with `pods: 0`, then run `make e2e-suite` on both commits.
- **Old:** `kubectl wait` fails at once with `no matching resources found`.
- **New:** each `kubectl logs` waits its default 20 s for a Pod (from source). That makes 90 × (20 + 2) s = 33 min, plus a final 20 s.

For runs 2 and 3, state both durations and outputs in the PR. Then put one deadline of about 3 min on the whole wait, including the last attempt. On expiry, stop `helm test`, print the Pod status and events, and exit non-zero. If you keep the longer wait, give the reason.

### 4. Harness and suite exit codes
- **Stub image missing:** remove `local/pip-stub:ci`, delete the stand's namespace, and run `make e2e-harness` on both commits. The old one failed after 2 min naming `pip-stub`; the new one has a single 10 min limit. Compare the time and whether the failing Deployment is named.
- **No test hook:** install with `E2E_HELM_ARGS='--set suite.enabled=false'`, then run `make e2e-suite`. It must exit non-zero and say no suite ran; today it should exit 0 after 2 min.
- **Failing test:** set `suite.env.BASE_URL` to a dead address. The log must stream and `make` must exit non-zero. The untouched stand is the passing counterpart.

### 5. Time limits
`-test.timeout` is 600 s, but `activeDeadlineSeconds` (900) equals `helm test --timeout 15m`. Helm's clock starts first, so it may hide the Job's `DeadlineExceeded`.
- **Defaults:** assert in the render script that the test timeout is below the Job deadline, and the Job deadline below Helm's. This fails today; raise Helm's timeout.
- **Job deadline past Helm's:** set `suite.activeDeadlineSeconds=60`, Helm's timeout to 30 s, and `suite.args` to a command that sleeps. Record which limit fires and what the user sees.

### 6. Restricted Pod Security
- **Start from:** a fresh namespace labelled `pod-security.kubernetes.io/enforce=restricted`. CI never sets this label.
- **Do:** first confirm that a plain Pod without a security context is refused. Then run the harness, install and suite targets for e2e and parity.
- **Shows:** every stand Pod is admitted and starts, including the suite Pod, which is created only by `helm test`.

If the agent charts are refused, report that separately.

### 7. Harness re-run
- **No change:** the Keycloak Pod UID stays the same.
- **One user added to `authz-test-realm.json`:** the Pod is replaced and that user gets a token. After the documented agent restart, the suite passes.

### 8. Transfer image
Build the final Dockerfile stage and follow the chart README from `docker cp` to `helm test`, using locally built images under one tag. This shows the charts and `files/` work without a checkout. No PR job builds this stage.

## Render tests
Add these to `test/scripts/test-chart-render.sh`; the `chart` job already generates the files first.

| Input | Assert |
| --- | --- |
| Each harness values file | Exact set of kinds and names; Job has the `test` hook; each `secretEnv`/Secret/ConfigMap reference resolves |
| Chart defaults | No objects (checked) |
| Copy of the chart without `files/`: Keycloak on; separately, a stub with `config` | `helm template` fails naming the missing path (Keycloak checked) |
| `TAG` empty | Fails with `TAG is required` (checked) |
| One byte changed in a realm file, against an unchanged copy | `checksum/realms` differs only for the changed file |
| `suite.env.BASE_URL=http://other:9999` | The Job carries it (checked) |

**`E2E_HELM_ARGS` now reaches the stand.** The shared keys are `TAG` and `IMAGE_PULL_POLICY`:
- **Agent:** `deployment.yaml:153-154`
- **Policy admin:** `deployment.yaml:79-80`
- **Stand:** `pip-stub.yaml:40-41`, `suite.yaml:40-41`, `tenant-manager.yaml:34-35`

Test these values:
- **`--set TAG=dev`**, meant for the two product images: the stand now asks for `local/pip-stub:dev`, `tenant-manager:dev` and `authz-runtime-suite:dev` with pull policy `Never` (checked). `make e2e-images` builds only `:ci`, so the harness will time out. Give the stand its own variable, then assert that `TAG=dev` leaves it on `ci` and that the new variable still changes it.
- **`--set IMAGE_PULL_POLICY=Never`**, the documented example: Keycloak must stay `IfNotPresent`.
- **`--timeout 5m`**: it comes after the harness's own `--timeout 10m`, so confirm which one wins.

## Generated realm files
No user files exist yet, so CI never exercises the merge. Run the `chart-files` stage on temporary copies of the context:

| User file | Expect |
| --- | --- |
| `parity-r29-level-m2m`, no profile | `Parity`, `R29LevelM2M`, `parity-r29-level-m2m@example.test` (`profile.jq` checked) |
| User with their own `firstName` | Kept (checked) |
| Username already in the parity realm | Build fails |
| Same `id` in two files, different usernames | Build fails |

Also compare the names in `files/realms/e2e` with the realm files in `test/k8s/authn`, listed separately. A file not named `*-realm.json` is silently skipped by the `COPY`.

## Small gaps
- **pip-stub:** the new tests write to `routes` directly. Add one test that registers `*` through `/pip-stub/configure`, and one where a matching rule beats the default route.
- **Load-test stack:** Keycloak moves from 26.0 to 26.3.5, and neither kind job covers it. Link one run of `svt-load-test.yaml`.

## No new test needed
- **Suite environment:** the rendered Jobs carry the same variables as the old manifests, 21 for runtime and 6 for parity (checked).
- **Manifest validity:** both renders pass strict `kubeconform` (checked).

**Before merge:** the three fixes, runs 1–6 and the render tests. Run 8 can wait until just before the first release that publishes the transfer image.
