# Test plan for `c8a58bd`: kind harnesses on the `authz-test-stand` chart

I ran nothing for this plan. There is no cluster or Docker daemon here, so I only read the diff, the chart, the Makefile and the deleted manifests (`git show HEAD~1:test/k8s/...`). The old manifests are the oracle for expected values. The commit message talks about restarts, restricted PSS and inherited namespaces, and none of these have a test or run yet.

CI today only runs `helm lint` on the two values files and `test-chart-render.sh`. That script renders `authz-agent` and `authz-policy-admin` and never the new chart. I found no test of the new chart's output.

## What is already covered (no new test)

- **pip-stub default route.** `test/integration/pipstub/main_test.go` already has `TestHandlePIP_DefaultRouteAnswersUnroutedPaths`, `..ServesItsSequenceAcrossPaths` and `TestHandlePIP_RecordsTheRequestTargetAsSent`. They cover the unrouted path, the routed path as a control, a route with no responses falling through, no default route giving 404, and the `requestUri` record. The `-1` index regression needs its red run on `HEAD~1`, which I could not do.
- **`TENANT_MANAGER_TENANTS` parsing.** `tenantmanager/main_test.go` has `TestParseTenants_Accepted` and `_Rejected`. The chart renders only the format it accepts (see R3).
- **Dockerfile, README and doc edits, comment edits in `helpers.go`, `.qubership/docker.cfg`.** They cannot change what the suites do. I name the surface in the last section.

## Level 1: render tests (medium, `helm template` only, no cluster)

Add them to `test/scripts/test-chart-render.sh`, after `make test-stand-files`. The step already exists in `integration-tests.yaml`. Each case below is its own `pass`/`fail` line. Assert expected values as literals taken from the deleted manifests.

**R1. Default values render nothing.** `helm template` of the chart with no values prints no objects. It shows that every part is off by default. A change that turns a part on fails it.

**R2. Each harness renders the objects it used to apply.**
- e2e values (`test-stand-values.yaml`):
  - Objects: Deployments and Services `keycloak`, `pip-stub`, `entitlements-mock` and `tenant-manager`, the Secret `authz-agent-client-credentials`, the Job and ServiceAccount `runtime-suite`, and the `keycloak-realms` ConfigMap.
  - Job: its `args` and its env name→value map equal the old `runtime-suite-job.yaml`, including `$(RUNTIME_SUITE_RUN)`.
  - Tenants: `TENANT_MANAGER_TENANTS` is exactly `default=6f1c2a9e-3b4d-4e8f-9a1b-2c3d4e5f6a7b`.
  - Absent: no `0d9e8f7a-…` tenant.
- parity values:
  - Objects: `idp`, `pip-mock`, `entitlements-mock`, the Job `parity-suite`, and the Secret.
  - Secret: the password is byte-for-byte `ParityM2MSecret1!@#`, and the keys are `name`, `username` and `password`.
  - Job: no ServiceAccount, because `suite.serviceAccount` is false there.
  - `pip-mock`: mounts `requestargs.responses.yaml`. `entitlements-mock` has no volume.
- Selectors: every Service selector and Deployment `matchLabels` is exactly `app: <name>` and matches the Pod template labels. This keeps `deploy/<name>` and the restart targets working. Compare with a walk over the rendered documents, not a pattern.

**R3. Tenant map joins.** Render `tenantManager.tenants` with two entries (`a: id1`, `b: id2`) and assert `a=id1,b=id2`. Then feed that literal to the emulator's `parseTenants`, since the env string crosses a process boundary. That is one added row in `TestParseTenants_Accepted` if the two-entry form is missing there. The e2e run only ever sends one tenant.

**R4. Invalid configurations fail alone, naming the remedy.** One render per case, each expecting a non-zero exit and the message text:

| Case | Expected message |
| --- | --- |
| `idp.enabled` with `idp.realms=nonexistent` | `no realm files under files/realms/nonexistent/` |
| a `pipStub` instance with a `config` that has no file | `no file files/pip-stub/…` |
| a `pipStub` instance with no `port` | `pipStub.instances.<name>.port is required` |
| `TAG` empty with a stub on | `TAG is required` |
| `tenantManager.enabled` with no `imageRepository` | `tenantManager.imageRepository is required` |
| `tenantManager.enabled` with empty `tenants` | `tenantManager.tenants is required` |
| `clientCredentials.enabled` with no username | `clientCredentials.username is required` |
| `clientCredentials.enabled` with no password | `clientCredentials.password is required` |

The first two also run with `files/` present and valid, as controls that they render.

**R5. A realm change restarts Keycloak.**
- Render once and take the `checksum/realms` annotation.
- Change one byte of one realm file in a scratch copy of `files/` and render again. The annotation must differ.
- Render a third time with the file untouched. It must equal the first.
- Why it can fail: `$realms | toString | sha256sum` hashes the `Files.Glob` result. That string may not include the file contents, in which case the annotation never moves and the README claim "restarts when one changes" is false. This test settles it.
- The same one-byte change to `requestargs.responses.yaml` must change the `pip-mock` Pod template. Today the pip-stub Deployment has no checksum annotation, so I expect it to fail. Either add the annotation or state in the README that stubs do not restart on a rule change.

**R6. Restricted PSS on every workload.**
- From the rendered documents of both values files, select every Pod template, including Job templates, and every container with `jq`. Do not list them by hand.
- Assert `runAsNonRoot: true`, seccomp `RuntimeDefault`, `allowPrivilegeEscalation: false`, `drop: [ALL]` and no `runAsUser` on all of them.
- Assert `readOnlyRootFilesystem: true` on every container except `keycloak`.
- Assert the suite Job has the `/tmp` emptyDir.
- Check the selection is non-empty. Compare the container count with the number of Deployments and Jobs in the render, so that a skipped workload fails.

**R7. Suite Job variants.**
- `serviceAccount: true` renders the ServiceAccount, `serviceAccountName` and `automountServiceAccountToken: false`. `false` renders none of them.
- `secretEnv` renders a `secretKeyRef`.
- A number-like env value (`AUTHZ_PAP_CLIENT_PULL_INTERVAL: 2`) is rendered as a string.
- `emptyDir.sizeLimit` is the `ephemeral-storage` limit when one is set, and `256Mi` when `limits` is overridden without it.

**R8. Settings that already reach other consumers (§3, pass-through).**

| | |
| --- | --- |
| Names both consumers read | `TAG` and `IMAGE_PULL_POLICY`. The old consumers are `authz-agent/templates/deployment.yaml:153-154` and `authz-policy-admin/templates/deployment.yaml:79-80`. The new ones are `pip-stub.yaml`, `suite.yaml` and `tenant-manager.yaml`. |
| Path | `E2E_HELM_ARGS` is documented as "every chart install, the test stand's included" (`Makefile:46-48`, `test/k8s/README.md`). |
| Why the documented example proves nothing | `--set IMAGE_PULL_POLICY=Never` equals the value the stand file already sets. |

- Render with `--set IMAGE_PULL_POLICY=Always` and with `--set TAG=1.2.3`, the values a user passes for the agent chart.
- Assert what happens to `local/pip-stub`, `local/tenant-manager` and `local/authz-parity-suite`. Today the images become `local/pip-stub:1.2.3` with `Always`, which the kind node cannot pull. Either `E2E_HELM_ARGS` must not reach the stand, or the stand must take its own names.
- If the fix keeps those two values out, add the control: a value of the stand's own setting (`pipStub.imageRepository`) still reaches the image.
- The chart has no `values.schema.json`. Add a case that a misspelled stand key (`pipstub.instances`) is refused, or record that it is silently ignored.

## Level 2: generated files (medium, `docker build --target chart-files` and `jq`)

**G1. `profile.jq` partitions.** Feed it hand-written user objects and compare with literals. The expected values come from the recorded goldens, not from the jq run. The commit names `parity-r29-level-m2m` → `Parity` / `R29LevelM2M` / `parity-r29-level-m2m@example.test`. Take the expected claims from the goldens under `test/parity/suite/testdata`. I found no `R29LevelM2M` in `test/parity`, so the source of the literal must be named in the message or the test.

| Input | Expected |
| --- | --- |
| `parity-r29-level-m2m` | The claim values above |
| `parity-alice-b2` (segment `b2` matches `[a-z][0-9]+`) | `AliceB2` |
| `parity-level` | `Level` |
| A username without the `parity-` prefix | The prefix is not stripped |
| A user with `firstName`, `lastName` and `email` set | All three kept |
| A user with only `lastName` set | The others are filled in, `lastName` kept |
| `lastName: ""` | State what is expected, because jq `//=` replaces only null and false. |

**G2. Duplicate users fail the build.** Run each check alone:
- A duplicate username in two user files fails.
- A duplicate `id` fails.
- Two users with no `id` pass, because of `select(.)`.
- Two distinct users pass, as the control.

**G3. File set.** Compare the `chart-files` output with a directory walk of the sources, as a set, and report members missing from either side:
- `realms/e2e` is the `test/k8s/authn/*-realm.json` set.
- `realms/parity` is `cloud-common`, `parity-mt-b` and `parity`.
- `pip-stub` is the `test/integration/pipstub/config/*` set.
- With `users/` holding only a README, `realms/parity/parity-realm.json` equals the source after `jq -S`.

## Level 3: runs on kind (large, one run each)

Every run records the log with `helm version`, `kubectl get pods` and the command's output.

**K1. Fresh install, e2e and parity.** Run `make e2e` and `make parity` on a new cluster. The suites pass and `helm test` exits 0. That is the equivalence claim for the move.

**K2. Realms imported.**
- Query `/auth/realms/<id>/.well-known/openid-configuration` from a throwaway Pod for each realm file.
- The e2e realms are `authz-test`, `cloud-common`, `6f1c…` and `0d9e…`. The parity realms are `cloud-common`, `parity` and `parity-mt-b`.
- The returned issuer is `http://keycloak:8080/auth/realms/<id>` (e2e) or `http://idp:8080/auth/realms/<id>` (parity). Compare the list with the `realm` fields read from the files.
- Then run `kubectl rollout restart deploy/keycloak` and check the realms are back. The old `OVERWRITE_EXISTING` option is gone, so check this explicitly.
- `parity-mt-b` is not read by any test I found, so say what uses it.

**K3. State left by the previous version.**
- **What the old version leaves.** A long-lived kind cluster is reused: `e2e-cluster` is `get clusters | grep -qx`, and only `e2e-down` deletes it. On it the old `make e2e-harness` left:
  - `keycloak` (parity: `idp`), `pip-stub`, `entitlements-mock`, `tenant-manager` and `pip-mock` Deployments and Services,
  - ConfigMaps `keycloak-realms`, `parity-realms` and `pip-mock-config`,
  - the Secret `authz-agent-client-credentials`,
  - the Job and ServiceAccount `runtime-suite`.

  All were made by `kubectl` and carry no Helm ownership labels.
- **How to get it.** Check out `HEAD~1`. Run `make e2e-cluster e2e-images e2e-harness e2e-install e2e-suite` and the same for parity. Then check out `HEAD` and run `make e2e-harness` on the same cluster.
- **Expected outcome.** I expect Helm to refuse with an `invalid ownership metadata` error. The change should either say that, or give a remedy. Record which, then run the remedy (`kubectl delete ns authz-e2e authz-parity`, or an adopt step) on this state and finish with a passing `make e2e`. The README and `docs/local-integration-tests.md` should name the remedy.
- **A second start of the same release.** Run `make e2e-harness` twice with no change and assert every Pod UID is unchanged. After editing a realm file, only the Keycloak Pod is replaced, and the agent needs its restart, as the docs now say.

**K4. Restricted PSS enforced.**
- Create the namespaces with `pod-security.kubernetes.io/enforce=restricted`, then run `make e2e-harness e2e-install e2e-suite` (and parity). All Pods are admitted and the suites pass.
- The suite Job works with a read-only root and `/tmp` writable, and `pip-stub` and the emulator run read-only.
- Control: install the `HEAD~1` manifests into an enforcing namespace and see Pods rejected. This shows the label would catch a regression.

**K5. The suite runner (`run-suite`).** This replaces `kubectl wait`. The old one took 3 minutes at most to get the Pod Ready, then the log, then 1 minute for `Complete`. Write the old and the new duration and output for each fault.

| Fault | How | Old, from the deleted target | New, to be measured |
| --- | --- | --- | --- |
| Suite fails (the one the old one met most) | Set `suite.args` to `["sh","-c","echo failing; exit 3"]` | Streams the log, then the 1 minute `wait --for=condition=Complete` times out, non-zero. | I expect `helm test` to exit 1 at once with the log printed. Confirm. |
| Pod never starts (longest-waiting attempt) | Image not loaded with `IMAGE_PULL_POLICY=Never` (`ErrImageNeverPull`) | `wait --for=condition=Ready pod` 3 min, then error. | `wait --for=create` passes at once, the poll loop runs 90 × 2 s, `logs -f` fails, then `helm test` waits up to `--timeout 15m` (Job `activeDeadlineSeconds` 900). I expect about 15 min against 3 min. |
| `helm test` finds no release | Run `make e2e-suite` with no harness installed | The `kubectl apply` fails at once. | `helm test` fails at once, but `wait --for=create` waits 2 min first. |

- For the second fault, if the new run fails later than the old, add a deadline that bounds the whole wait at the old 3 minutes, last attempt included. Otherwise give the reason in the PR.
- If it prints less than the old run, it should print the old message back.

Two more checks on the same target:
- Run `make e2e-suite` twice. The second run's log must be the second Job's log, not the previous one kept after `helm test`. The `delete job --wait` line is what guarantees it. Make the first run pass and the second fail (the fault above), so a stale log shows as a pass.
- Make the Job print one line and sleep 60 s. The line must appear within about 10 s, so the log is streamed live and not printed at the end.

**K6. A parity user from `testdata/realm/`.** The directory is empty, so G1 and G2 are the only coverage of the merge. Once, in a scratch checkout: add one user JSON with no profile fields, build with `make test-stand-files`, install the parity stand, and request a password grant. Expect 200. Control: the same user written straight into the realm file gives `Account is not fully set up`. That shows the jq step is what fixes it.

**K7. `E2E_BASE_URL` override.** Run `make e2e-harness E2E_BASE_URL=http://other:9090`. The Job's `BASE_URL` is that value. With no override it is `http://authz-agent:8080`. The docs say it takes effect at `e2e-harness`, not at `e2e-suite`. Assert both.

## Where the green suite stops

- `helm lint`, the existing `make e2e` and `make parity` runs in CI, and the docs and Dockerfile comment edits say nothing about R2 to R8 or K3 to K5. Today they only prove that a fresh namespace installs.
- Changes owing nothing: the comment edits in `helpers.go` and the Dockerfile, the README and doc edits, and the `.github`, `.qubership` and `release` workflow lists. The new images those lists publish (`pip-stub`, `parity-suite`, `agent-transfer`) are built on release and nothing in the PR runs them. Say so, or add a dry-run build job.

## Message for the author

This change moves the kind harnesses to the `authz-test-stand` chart. The suites and the pip-stub tests are fine, but the chart has no test of its own and several claims in the commit message have no check. Please add:

1. **Render assertions in `test-chart-render.sh` (R1 to R8).** They cover:
   - the objects and values of both harnesses, against the deleted manifests,
   - the eight invalid-configuration messages,
   - the realm checksum,
   - the restricted security context on every workload,
   - the Job variants,
   - `TAG` and `IMAGE_PULL_POLICY` reaching the stand from `E2E_HELM_ARGS`.

   R5 and R8 are the two I expect to fail today: the stub rule files do not restart `pip-mock`, and `--set TAG=…` meant for the agent will retarget the local stub images.
2. **Generated-file checks (G1 to G3)** with literals from the recorded goldens.
3. **Kind runs (K3, K4, K5)** with the output in the PR. K3 needs a cluster left by `HEAD~1`, and the PR must name the remedy for a reused cluster. K5 needs both durations, and I expect the image-pull fault to be about 15 minutes against 3 minutes before.
4. K1, K2, K6 and K7 are quick runs on the same cluster.

If you decide a check is not worth having, say so in the PR. I did not run any of this, so every "expected" above is a prediction from reading the templates and the Makefile.
