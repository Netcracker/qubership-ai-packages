Your plan is below, and nothing in the repository was changed. Without Docker or kind I ran only the `helm` and `jq` parts, on a copy of the chart in the scratchpad. Its realm and stub files I assembled by hand with `cp`, not through the Dockerfile stage. For the stack line, I'd propose one sentence for `AGENTS.md`: "Chart and build checks are bash scripts under `test/scripts/`, where `fail` counts and continues and names each check in its message". I'm not editing `AGENTS.md` until you agree.

---

**Pull request message: tests owed by "run the kind harnesses on a test-stand chart"**

The change can alter behavior. It replaces how every kind run is deployed, adds a build stage, and adds release components. The only test that touches it is the kind CI job (`integration-tests.yaml:142-151` and `:188-197`). That job starts on a fresh cluster in a namespace that does not enforce Pod Security. It does not exercise the other seven items below, so the plan covers those.

**Already seen, from this review**
- `helm lint` passes for both values files.
- I rendered the chart under both values files and compared each Deployment and Job with the manifests at `HEAD^`. They match except for these differences:
  - **Container name:** every stub container is named `pip-stub`. It was the instance name (`pip-mock`, `entitlements-mock`).
  - **Keycloak flags:** `--health-enabled` became `KC_HEALTH_ENABLED`, `JAVA_OPTS_APPEND=OVERWRITE_EXISTING` is gone, and the image is pinned by digest.
  - **Unchanged parts:** Services, ports, probes, resources, and the Job's env and args are identical. That includes `$(RUNTIME_SUITE_RUN)` in the args.
- The realm checksum annotation changes when a realm file's content changes and stays the same across renders of unchanged files.
- `helm package` includes `files/`.
- I could not check the transfer image. `--set TAG=x --set IMAGE_PULL_POLICY=Always` reaches the stand's suite, pip-stub, and tenant-manager images, including `local/pip-stub:x`. Keycloak keeps `IfNotPresent`.
- With `--set idp.name=foo`, `KC_HOSTNAME` still renders `http://keycloak:8080/auth`.

## A. Render checks (small, no cluster)

These go in `test/scripts/test-chart-render.sh`, beside the existing chart checks and on its `pass`/`fail` helpers. CI already runs `make test-stand-files` before that step. `fail` counts and continues, and each message names its check, so the checks share one script. Expected values are literals.

1. **Service addresses.**
   - **Run:** render both values files.
   - **Asserts:** the set of (Service, port) pairs equals `keycloak:8080, pip-stub:8090, entitlements-mock:8090, tenant-manager:8080` for e2e. For parity it equals `idp:8080, pip-mock:8090, entitlements-mock:8080`.
   - **Also asserts:** every `http://host:port` in `suite.env`, and in `AUTHZ_TENANT_MANAGER_URL` and the identity-provider URL of `test/k8s/values.yaml` and `test/k8s/parity/values.yaml`, names one of those Services or a Service of the agent or policy-admin charts.
   - **Shows:** a typo or a renamed instance fails here. It would otherwise fail as a 10-minute suite timeout.
   - **Fails when:** an instance is renamed, or a port is changed in one file only.

2. **Security contexts.**
   - **Run:** render both values files and enumerate every Pod template and container from the render. First assert the selection is not empty.
   - **Asserts:** every Pod has `runAsNonRoot: true`, `seccompProfile: RuntimeDefault`, and no `runAsUser`. Every container has `allowPrivilegeEscalation: false` and `drop: [ALL]`. `readOnlyRootFilesystem` is `true` everywhere except the container `keycloak`, which is `false`. Only the suite Job mounts `/tmp`.
   - **Fails when:** one template drops its `include` of the security-context helper.
   - **Limit:** the real admission check is C2.

3. **Labels and selectors.**
   - **Asserts:** every object carries `app` and the four `app.kubernetes.io/*` labels plus `helm.sh/chart`. Each Deployment selector is a subset of its Pod template labels. Each Service selector matches exactly one Deployment's Pod template.
   - **Fails when:** a Service with no endpoints is rendered. It would otherwise show up only as a startup timeout.

4. **Keycloak restart on a changed realm file.**
   - **Run:** render a scratch copy of the chart, edit one realm file's content, and render again.
   - **Asserts:** `checksum/realms` differs after a content edit and after adding a file, and is identical on a re-render. A file under `files/realms/parity/` does not move the checksum of an `e2e` render.

5. **Refusals.**
   - **Run:** one render per missing input, each with a single input missing.
   - **Inputs:**
     - `idp.enabled` with no `files/realms/<realms>/`.
     - A pip-stub `config` whose file is missing.
     - `tenantManager.enabled` with empty `tenants`.
     - `tenantManager` with an empty `imageRepository`.
     - A `clientCredentials` entry with an empty `username`, and another with an empty `password`.
     - An empty `TAG` with a stub enabled.
   - **Asserts:** a non-zero exit, and a message that names the key. The `files/` message also names `make test-stand-files`. The assertions match the key name, not the whole sentence.
   - **Control:** the same input with the field set renders. A default render with nothing enabled produces no objects.

6. **Settings from `E2E_HELM_ARGS` reaching the stand.** The names the stand now shares with the agent and policy-admin charts are `TAG` and `IMAGE_PULL_POLICY`.
   - **Agent chart:** `values.yaml:5` and `:88`, read at `templates/deployment.yaml:153-154`.
   - **Policy-admin chart:** `values.yaml:5` and `:50`.
   - **Stand:** the same two names in `suite.yaml`, `pip-stub.yaml`, and `tenant-manager.yaml`.
   - **Cases:**
     - `--set IMAGE_PULL_POLICY=Never` (documented): the stand's four local-image containers get `Never`.
     - `--set TAG=dev` (a value users pass for the agent): the three local images get `:dev`.
   - **Control:** `--set idp.imagePullPolicy=Always` reaches Keycloak, while `IMAGE_PULL_POLICY=Never` does not.
   - **Open question:** should `TAG` reach the stand? `e2e-images` builds everything as `:ci`, so I read it as intended. If a user can pass `TAG` for a released agent image, the stand's `local/*:<tag>` images won't exist in kind. Please state the intent and I'll assert it.

7. **The suite's address override.**
   - **Run:** render with `--set suite.env.BASE_URL=http://other:9`.
   - **Asserts:** `BASE_URL` appears once with that value. Without the flag it stays `http://authz-agent:8080`. The same pair for `PARITY_AC_BASE_URL`.

## B. Generated files (small, jq only)

The user-file merge in the `chart-files` stage has never run, because `test/parity/suite/testdata/realm/` is empty. These checks are the only thing that executes it.

8. **`profile.jq`.** One `jq` call per row, literal inputs and outputs, each row named:

   | Input | Expected |
   | --- | --- |
   | `parity-r29-level-m2m` with no profile fields | `Parity` / `R29LevelM2M` / `parity-r29-level-m2m@example.test` |
   | a user that declares `firstName` | declared `firstName` kept, the other fields filled |
   | a declared `email` | kept |
   | a username without the `parity-` prefix, such as `mt-a` | `MtA` |
   | a one-letter segment | upper-cased |

9. **Merge and uniqueness.** This is a medium run in Docker, on a temporary copy of the repo context with fixture user files in `testdata/realm/`.
   - **Empty directory (today's state):** the generated `parity-realm.json` is JSON-equal to the source file.
   - **Two fixture files:** both users appear, with profile fields.
   - **Same username as in the source realm:** the build fails.
   - **Duplicate `id`:** the build fails.
   - **Suggestion:** move the jq step to a script that the Dockerfile and this test both call. That avoids a Docker build per row.

10. **Realm users can log in.** Over the source realm files, no user other than `service-account-*` lacks `firstName`, `lastName`, or `email`. It holds today and fails when someone adds a bare user.

11. **Nothing is left out of the generated set.**
    - **Parity realms:** the Dockerfile lists three, and the directory listing of `idp-seed/*.json` must equal the generated `files/realms/parity/`.
    - **Pip-stub files:** the set of pip-stub rule files must equal `files/pip-stub/`.
    - **Why:** a fourth realm file added to `idp-seed/` would otherwise be silently missing from the stand.

12. **Release components agree.**
    - `.qubership/docker.cfg` and `.github/docker-dev-config.json` list the same components.
    - Every Dockerfile path they name exists.
    - The default `pipStub.imageRepository` and `suite.imageRepository` equal `ghcr.io/netcracker/<name>` for the published names.

## C. Runs on kind and Docker (not possible in this session)

13. **C1. Fresh install.** `make e2e` and `make parity` on a new cluster, which is what CI already does. It shows the stand reaches Ready and both suites pass.

14. **C2. Restricted namespace.**
    - **Setup:** pre-create `authz-e2e` and `authz-parity` with `pod-security.kubernetes.io/enforce=restricted`, then run the harness targets.
    - **Expected:** no admission warnings, all Pods Ready, and both suites pass.
    - **Shows:** the real admission result for the claim in the third commit. It also shows whether the suite images work with a read-only root filesystem. The images use numeric USERs, so `runAsNonRoot` is verifiable.

15. **C3. State the old harness left behind.** This is the main gap.
    - **Setup:** on a kind cluster, check out `HEAD^` in a worktree and run `make e2e-harness e2e-install` and `make parity-harness`. Then run the new targets from `HEAD`. A faithful copy is the old version installed first.
    - **What the old version leaves:**
      - Deployments `keycloak`, `pip-stub`, `entitlements-mock`, `tenant-manager`, `idp`, `pip-mock`.
      - ConfigMap `keycloak-realms`, Secret `authz-agent-client-credentials`, ServiceAccount `runtime-suite`.
    - **Expected failure:** Helm fails on the first existing object, with "exists and cannot be imported into the current release". That message does not name a remedy.
    - **Decision needed:** migrate (adopt the objects) or fail with a documented remedy, such as deleting the two namespaces. If you keep the failure, run the remedy on this state, show the second `make e2e-harness` succeeds, and document it in `test/k8s/README.md`. CI never meets this state, but a developer with a long-lived kind cluster does.

16. **C4. Realm change.**
    - **Run:** change one realm value on an installed stand and run `make e2e-harness`.
    - **Expected:** the Keycloak Pod is replaced and serves the new value.
    - **Control:** a second run with no change keeps the same Pod name.

17. **C5. Realms and issuers.**
    - **Run:** for each realm `name` in the generated files, fetch `/auth/realms/<name>/.well-known/openid-configuration` from inside the cluster with `kubectl exec deploy/pip-stub -- wget -qO-` (the parity stand uses `deploy/pip-mock`). `e2e-logs` already does this.
    - **Expected:** HTTP 200 and `issuer = <idp.hostname>/realms/<name>`. That includes the new `parity-mt-b`.
    - **Token request:** a `client_credentials` request for `parity-m2m-tenant-b` returns a token whose `tenant-id` is `parity-mt-b`.

18. **C6. The new suite runner**, which replaces a waiting mechanism. Report both durations and both outputs, old and new.
    - **Pod never starts** (skip `e2e-images`, or recreate the cluster).
      - **Old:** `kubectl wait --for=condition=Ready pod` with a 3-minute timeout, so the target fails after 3 minutes with "timed out waiting for the condition".
      - **New:** `helm test --timeout 15m` is the wait, so I expect about 15 minutes.
      - **Fix:** give the whole wait a deadline of 3 minutes to start, or give a reason.
    - **API server unreachable** (`docker pause` the kind control-plane after the Job starts). This is the longest single attempt. `kubectl logs` and `logs -f` have no request timeout, so `make e2e-suite` can hang until the CI job's 30-minute limit. Add `--request-timeout` to the polling calls and bound the follower.
    - **Failing suite:** run with `E2E_BASE_URL=http://nowhere:1` (a documented override). The target exits non-zero, the log shows `--- FAIL`, and it exits right after the Job fails. The old target waited another minute on `condition=Complete`.
    - **Passing suite:** exits 0.
    - **kubectl version:** the loop uses `kubectl wait --for=create`. Run it on the oldest kubectl the docs allow. If it rejects the flag, the log streaming silently disappears.

19. **C7. Transfer image.**
    - **Build:** `docker build -f build/authz-agent-transfer/Dockerfile .`, then list the image with `docker create` and `docker export | tar t`. It should contain the three charts, with `files/realms/e2e` (4 files), `files/realms/parity` (3 files), and `files/pip-stub/`.
    - **Chart renders without a checkout:** extract `/charts/authz-test-stand`, render it with `--set TAG=<x>` and `idp.enabled`, and confirm it succeeds.
    - **Stale files do not leak:** leave a stray file in a checkout's `helm-templates/authz-test-stand/files/`, and confirm `.dockerignore` keeps it out of the image.

**Not tested, with reasons**
- **Keycloak flags:** the dropped `OVERWRITE_EXISTING` and the `KC_HEALTH_ENABLED` move are covered by C1, since a failure shows as a Keycloak start failure.
- **Per-stub container name:** the rename to `pip-stub` breaks only a `-c <instance>` call. Nothing in `Makefile` or CI uses one.
- **Pip-stub default route:** covered by the `main_test.go` that the second commit added.
