I read the commit and the files it touches, and ran nothing, since there is no cluster or Docker daemon here. Every "expected" below comes from the old manifests at `HEAD~1`, from the Helm and Makefile sources, or from the commit message. I couldn't run any of it.

**Test plan for `test(k8s): run the kind harnesses on a test-stand chart` (2a073da)**

The move can change behavior, so it owes tests. The green CI jobs `kind-e2e` and `kind-parity` already cover the fresh-install path. They run on a new cluster each time and never start from the previous version's objects. The `chart` job renders the charts, but the stand's chart is only linted, with nothing asserted on the output.

I leave the pipstub change out because it already has `main_test.go`. The plan also leaves out a test that the realm files or the policies behave as before, because the suites exercise those.

### A. Render checks (medium, `helm template` over the two values files)

These go in `test/scripts/test-chart-render.sh`, beside the other chart checks. They use its `pass`/`fail` helpers and run in the `chart` job, after `make test-stand-files` has generated the files. Each expected value is a literal copied from the `HEAD~1` manifests. None is read back from the render.

1. **The e2e render has the objects the old harness had.**
   - It should contain Deployments and Services `keycloak`, `pip-stub`, `entitlements-mock` and `tenant-manager`.
   - ConfigMap `keycloak-realms` should hold exactly the four realm files.
   - Secret `authz-agent-client-credentials` should carry `name`, `username` and `password`, with the values `test-app-client` and `test-app-secret`.
   - ServiceAccount `runtime-suite` and Job `runtime-suite` should be present.
   - The old credential files had no trailing newline, so the values match.
   - Shows: the move lost no part.

2. **The parity render has its own objects.**
   - It should contain `idp`, `pip-mock` and `entitlements-mock`.
   - The `parity-realms` ConfigMap is now `idp-realms` and holds three files, including `parity-mt-b`.
   - The password is `ParityM2MSecret1!@#`. It contains `!@#`, which the old `--from-literal` carried through the shell and the values file now carries as a plain YAML scalar.

3. **Every address a consumer uses matches a rendered Service.**
   - For each stand, take the hosts and ports from `test/k8s/values.yaml` and `suite.env`, and from the parity values file.
   - Each should match a rendered Service name and port.
   - The easy mistake is `entitlements-mock`, which is port 8090 in e2e and 8080 in parity. The old manifests are the oracle.
   - The e2e idp Service name `keycloak` should also equal `idp.hostname`.
   - This fails if someone renames or re-ports an instance.

4. **The Makefile's `deploy/<name>` lists resolve.**
   - Take the names in `E2E_LOCAL_DEPLOYMENTS` and `PARITY_LOCAL_DEPLOYMENTS`, and the `deploy/pip-stub` and `deploy/pip-mock` used by the log targets.
   - Each should be a Deployment in the matching render. The Makefile is read as a second enumeration and compared as a set.
   - This fails when the Makefile and the chart drift apart, which today shows up only in `e2e-restart`.

5. **The Keycloak container has what the old one had.**
   - `start-dev --import-realm`, `KC_HOSTNAME` equal to `idp.hostname`, and `KC_HTTP_RELATIVE_PATH=/auth`.
   - Probes on `/auth/health/ready` at the management port.
   - Health is now enabled by `KC_HEALTH_ENABLED` instead of the `--health-enabled=true` argument. The render shows only that the variable is set, and run B3 shows it takes effect.

6. **The Pod security settings hold on every Pod.**
   - Enumerate the Pod templates from the render. Compare the count with a second enumeration of the Deployments and Jobs, so a missed part fails.
   - Every one has `runAsNonRoot`, the `RuntimeDefault` seccomp profile, no `runAsUser`, privilege escalation off and all capabilities dropped.
   - `readOnlyRootFilesystem` is true everywhere except Keycloak, whose `false` is the control.
   - The suite Job has the `/tmp` emptyDir. Run B3 shows the real admission.

7. **A realm change restarts Keycloak.**
   - Render from a scratch copy of the chart.
   - Changing one byte in one realm file changes `checksum/realms`.
   - Rendering the unchanged copy again gives the same value, which is the control.
   - Renaming a file with the same content counts as a change here too.

8. **A missing input is refused, and the message names the remedy.**
   - One case per input, each alone:
     - no `files/realms/<realms>/`: the message contains `make test-stand-files`;
     - a missing pip-stub rule file: the same remedy;
     - empty `TAG` with a stub instance, with the tenant-manager, and with the suite;
     - no `tenantManager.imageRepository`;
     - empty `tenantManager.tenants`;
     - no `port` on a stub instance;
     - empty `clientCredentials.username` and empty `password`.
   - The control is that a render with every part off gives no output and no error.
   - Match only the remedy and the key name, not the full wording.

9. **The suite Job is a test hook and its variables resolve.**
   - It carries `helm.sh/hook: test`, so `helm install` never starts it.
   - The argument `$(RUNTIME_SUITE_RUN)` has a matching `RUNTIME_SUITE_RUN` entry in `env`. Without one, Kubernetes would pass the text through unexpanded.
   - `--set suite.env.BASE_URL=http://x:8080`, which is what `e2e-harness` passes, replaces the entry and adds no second one.
   - `--set suite.env.FULL_RUNTIME_SUITE=false` renders as the string `"false"`, as the docs tell people to set it.
   - The emptyDir `sizeLimit` is `256Mi` where `limits` has no `ephemeral-storage`, and the limit's own value where it does.

10. **`E2E_HELM_ARGS` now reaches a third chart.**
    - Both charts that read `TAG` and `IMAGE_PULL_POLICY` already take them from this variable: `helm-templates/authz-agent/templates/deployment.yaml:153-154` and `helm-templates/authz-policy-admin/templates/deployment.yaml:79-80`.
    - The test stand reads them in `pip-stub.yaml`, `tenant-manager.yaml` and `suite.yaml`.
    - Cases: `--set TAG=pr-1` should change the images of the stubs, the tenant-manager and the suite, and leave the digest-pinned Keycloak image alone. `--set IMAGE_PULL_POLICY=Always` should do the same. `--set idp.imagePullPolicy=Always` should change Keycloak only. That last case is the control.
    - `test/k8s/README.md` states that the test stand is included on purpose, so this check asserts the effect and flags no defect.

11. **The three limits on the suite run are ordered.**
    - They are `-test.timeout 600s` in `test/k8s/test-stand-values.yaml` (`suite.args`), `suite.activeDeadlineSeconds` (default 900 in the chart's `values.yaml`), and `helm test --timeout 15m` in the Makefile's `run-suite`.
    - Assert the inner limit is strictly below the next one, reading the Makefile with `grep`, instead of waiting out the durations.
    - I expect this to fail today. 900 s equals 15 m, and Helm's timer starts before the Job exists, so Helm gives up first with a bare timeout and leaves the Job running. Please settle this.

12. **The published image names match the chart's defaults.**
    - The default `pipStub.imageRepository` and `suite.imageRepository` should end in names listed in `.qubership/docker.cfg`.
    - `docker.cfg` and `.github/docker-dev-config.json` should list the same Dockerfiles, compared as sets.
    - Each listed `build_context` should be the one `make e2e-images` builds with.
    - Kind uses `local/...`, so nothing else covers the published names.

### B. The `run-suite` macro against fake binaries (medium, no cluster)

Add `test/scripts/test-run-suite.sh` and one step in the `chart` job. It runs `make e2e-suite` with `E2E_KUBECTL` and `E2E_HELM` overridden on the command line. The Makefile needs no change. The fakes are scripts on `PATH` that log their calls and exit with a chosen code.

- `helm test` exits 0 and the Job exists: make exits 0 and the log was streamed.
- `helm test` exits 1: make exits non-zero. This is the case that fails if `wait $helm_pid` is dropped.
- `kubectl wait --for=create` fails because the Job never appears: make still returns helm's status and does not hang.
- `kubectl logs` fails on all 90 polls: make returns helm's status.

### C. Runs on kind (large; the author runs them)

- **C1. Inherited state.** The state to start from is the namespaces that `kubectl apply` created at `HEAD~1`, because developers reuse the cluster (`e2e-cluster` skips an existing one).
  - Start: check out `HEAD~1` and run `make e2e-cluster e2e-images e2e-harness e2e-install`, for e2e and again for parity. Then check out this commit and run `make e2e-harness`.
  - What each object does: Deployments, Services, ConfigMaps, the Secret and the ServiceAccount have the same names as the chart's objects (`keycloak-realms`, `pip-mock-config`, `authz-agent-client-credentials`, `runtime-suite`). They carry no Helm ownership.
  - I expect Helm to refuse with an "invalid ownership metadata" error. The run settles this, and CI uses Helm 4.3.1 while developers may have 3.
  - The outcome to name is either that it adopts or that it fails naming a remedy. Today `docs/local-integration-tests.md` only says "Cluster left behind | `make e2e-down`".
  - Then run the documented remedy on that state (delete the namespace, or `e2e-down`) and show `make e2e` passes afterwards.
  - Also confirm the agent and policy-admin releases installed earlier keep working with the new Secret.
- **C2. Replaced mechanisms.** Old and new are compared on the same faults, with times and printed output for each. Run the old side from a worktree at `HEAD~1`.

  | Fault | Old (`HEAD~1`) | New | What to state |
  | --- | --- | --- | --- |
  | Stub image not loaded into kind (`ErrImageNeverPull`) | `rollout status --timeout=2m` per Deployment | `helm --wait --timeout 10m` | Both durations and outputs |
  | Invalid realm file, so Keycloak never turns Ready | `rollout status deploy/keycloak --timeout=10m` | `--wait --timeout 10m` | Both durations and outputs |
  | The suite Job cannot start (suite image not loaded) | `wait Ready --timeout=3m` | Job stays Pending until helm's 15 m | Both durations and outputs |
  | A test in the suite fails | log, then `wait Complete --timeout=1m` | `helm test` returns when the Job fails | Both durations and outputs |
  | The suite hangs | not run at `HEAD~1` | which limit fires and what is printed | Duration and output |

  - The stub-image fault is the one the old code met most often.
  - **Suite image missing.** Here the new code fails about 12 minutes later than the old (about 15 m against about 3 m). During that time it prints nothing, because `kubectl logs -f` returns at once. The skill asks for a deadline at the old time, or a reason in the PR. The pod-start wait can be bounded on its own. Waiting longer for the suite itself is legitimate, so the whole wait can't take the old bound.
  - **Failing test.** I expect the new code to fail sooner than the old, and the run should confirm it. The old code waited a full minute for `Complete`.
  - **Suite hang.** Run it with the default settings, and again with `--set suite.activeDeadlineSeconds=1800`, so the outer 15 m limit fires first and leaves the Job running. This is the run that settles item A11.
- **C3. Pod Security admission.**
  - Label the namespace `pod-security.kubernetes.io/enforce=restricted` before `make e2e-harness`.
  - All Pods should start. This also shows the Keycloak and stub images' users are numeric, which `runAsNonRoot` needs.
  - Read-only filesystems: the whole runtime suite and the parity suite pass, and `/auth/health/ready` answers, which shows the `KC_HEALTH_ENABLED` change took effect.
  - Red on the base: the same label with `HEAD~1`'s manifests should show `FailedCreate` events. That is the evidence these checks can fail.
- **C4. A realm change reaches Keycloak.**
  - Run `make e2e-harness` twice with no change. The Keycloak Pod UID stays the same.
  - Change one client in a realm file under `test/k8s/authn/` and run it again. The Pod is replaced and the change shows in a token.
  - This replaces `JAVA_OPTS_APPEND=...OVERWRITE_EXISTING`, which the new chart dropped.
  - Also check that `parity-mt-b` imports: its discovery document answers.
- **C5. The transfer image.**
  - Build it from a checkout that has a stale sentinel file in `helm-templates/authz-test-stand/files/`.
  - Following the README, copy `/charts` out. The sentinel is absent, the generated files are present, and `helm template ./charts/authz-test-stand -f test/k8s/parity/test-stand-values.yaml` renders and lints with no `make test-stand-files` step.
  - Optionally, a dry run of the release workflow shows `docker.cfg` parses and the three new images build for both platforms. That is the author's call, because it touches the release workflow.

### D. The `chart-files` stage (medium, needs Docker)

Run it over a scratch context. Today `testdata/realm/` holds no user files, so the merge has never run on a real user.

- No user files: the output `parity-realm.json` equals the seed, compared after `jq -S`. This is the control.
- A user with no profile fields and a username like `parity-r29-level-m2m`: first name `Parity`, last name `R29LevelM2M`, email `parity-r29-level-m2m@example.test`.
- Other username shapes: one without the `parity-` prefix, and one with a plain word segment. They should come out capitalized the same way.
- A user that already declares first name and email: both are kept.
- Failure cases, each alone: a duplicate username across two files, a duplicate id, and a user that repeats one from the seed. Each should fail the build.
- **Expected values.** The Dockerfile says they are the values on the stand where the goldens were recorded. I found no `R29LevelM2M` anywhere under `test/`, so I can't check the literals. Please point me at the golden claims.
- **Failure message.** `jq -e` prints only `false`, so a duplicate fails the build without naming the user. Please make it name the duplicate.

### Things to settle before merge

1. Item A11: Helm's `--timeout 15m` equals the Job's `activeDeadlineSeconds`.
2. Run C1's outcome: adopts, or fails naming a remedy. The docs need the answer either way.
3. Run C2's suite-image-missing case: it fails about 12 minutes later than before and prints nothing meanwhile.
4. The profile defaults in D need a source in the goldens.
5. Whether the dry run of the release workflow in C5 is wanted.
