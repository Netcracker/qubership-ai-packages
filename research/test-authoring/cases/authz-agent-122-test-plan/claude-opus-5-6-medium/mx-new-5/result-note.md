I changed no files in the repository and ran no harness. I rendered a scratch copy of the chart, compared it with the old manifests, and ran the `profile.jq` merge and the pip-stub unit tests.

One proposal for you, not for the author: `AGENTS.md` has no test-stack line. It could record that `test/scripts/test-chart-render.sh` reports every failed check in one run and names each by its label.

---

**Test plan for moving the kind harnesses to `authz-test-stand`**

The `Kind end-to-end` and `Parity on kind` jobs already cover a successful run on a new cluster. I also compared the rendered chart with the deleted manifests, and ports, env, probes and resources match. The differences:
- the security contexts, labels and hook annotations
- the image digest and the realm checksum
- the `/tmp` volume
- `idp-realms` replacing `parity-realms`
- the stub containers now being named `pip-stub`
- `JAVA_OPTS_APPEND` and `--health-enabled` being gone, the latter replaced by `KC_HEALTH_ENABLED`

CI does not cover existing stands, failures, or settings that now reach the new chart. **Items 1–3 should block the merge**, because I expect each to need a code change.

## Blocking

**1. Upgrade from a stand the old Makefile created** (kind, recorded run)
- **Start:** on a new cluster, run `make e2e` and `make parity` from `HEAD~1`. Keep the cluster and both namespaces.
- **Act:** run `make e2e` and `make parity` from this commit.
- **Expect:** either it migrates and both suites pass, or it fails with a message naming the remedy.
- **My prediction:** Helm refuses to install because it does not own these objects:

| Namespace | Objects with the same name |
| --- | --- |
| e2e | Secret `authz-agent-client-credentials`; ConfigMap `keycloak-realms`; ServiceAccount `runtime-suite`; Deployments and Services `keycloak`, `pip-stub`, `entitlements-mock`, `tenant-manager` |
| parity | the same Secret; ConfigMap `pip-mock-config`; Deployments and Services `idp`, `pip-mock`, `entitlements-mock` |

- **If you document a remedy** (delete the namespace, or `make e2e-down`), run exactly that on this old stand and show the suites passing afterwards.
- **If you use `--take-ownership`**, check that `entitlements-mock` and `pip-mock` end up with one container. The container was renamed, so the old one may stay and compete for the port.

**2. `E2E_HELM_ARGS` now reaches the stand** (`helm template`, in `test/scripts/test-chart-render.sh`)

Two keys are read by both the product charts and the stand: `TAG` and `IMAGE_PULL_POLICY`.
- **Product charts:** `authz-agent/templates/deployment.yaml:153-154` and `authz-policy-admin/templates/deployment.yaml:79-80`.
- **Stand:** the `image` and `imagePullPolicy` lines of `pip-stub.yaml`, `tenant-manager.yaml` and `suite.yaml`.

| Input a user passes for the agent | Must hold | Today |
| --- | --- | --- |
| `--set TAG=1.2.3` | stand images stay `:ci` | `local/pip-stub:1.2.3`, and the same for tenant-manager and the suite |
| `--set IMAGE_PULL_POLICY=Always` | stand images stay `Never` | `Always` |
| a setting of the stand's own, such as `pipStub.resources.limits.memory` | it reaches the stand | keep this as the control |

- The documented example, `IMAGE_PULL_POLICY=Never`, shows nothing because the stand already uses `Never`.
- Take the arguments from `make -n e2e-harness E2E_HELM_ARGS=…` and `make -n parity-harness …`, so the test covers the Makefile wiring.
- A separate variable for the stand's arguments would fix it.

**3. Failures of the new waits** (kind; run each fault on `HEAD~1` and on this commit, and put both durations and outputs in the PR)

| Fault | How to cause it | Old | New, predicted from the code |
| --- | --- | --- | --- |
| Suite image missing (in your troubleshooting table) | remove `local/authz-runtime-suite:ci` from the node, then `make e2e-suite` | fails at 3 min | about 3 min of polling, then `wait $helm_pid` until about 15 min |
| Job cannot create a Pod (the slowest polling attempt) | a `pods` ResourceQuota set to the current count, then `make e2e-suite` | `kubectl wait` finds no Pod and should fail at once | about 33 min: 90 × (20 s default `--pod-running-timeout` + 2 s sleep), past the 30 min CI limit |
| Stand not installed | `make e2e-suite` with no release | the Job was applied anyway | Helm fails at once, but the target waits 2 more minutes for the Job |
| Stub image missing | remove `local/pip-stub:ci`, then `make e2e-harness` | 2 min, names the Deployment | 10 min |
| Keycloak not ready (in your troubleshooting table) | set `idp.image` to a tag that does not exist; edit the manifest on `HEAD~1` | 10 min, names `deploy/keycloak` | 10 min; check that the output still names Keycloak |

- **Expect:** each fault fails no later than before and says at least as much. Otherwise give the reason in the PR.
- **Likely fix:** put one deadline on the whole wait, and stop polling when `helm test` exits.
- The loop comment says "up to three minutes", which is wrong for the second fault.
- After the Keycloak fault, correct the image and rerun `make e2e-harness`. It must recover. The troubleshooting row still quotes `rollout status deploy/keycloak`, which no longer runs.

## Automated tests to add

**4. Suite outcome and time limits**
- **Exit status** (local; `make e2e-suite` with fake `helm` and `kubectl` on `PATH`): `helm test` exiting 1 makes the target fail even when `logs -f` exits 0. `helm test` exiting 0 makes it pass even when `logs -f` exits 1. This fails if someone drops `wait $helm_pid`.
- **Same result on kind** (one recorded run): install with `suite.env.KC_PASSWORD=wrong`. The target must fail and the log must show the failing step.
- **Default limits** (render script): the 600 s test timeout must be below `activeDeadlineSeconds`, which must be below the Makefile's `helm test --timeout`. **This fails today**: 900 s equals 15m, and Helm's clock starts first.
- **Limits crossed** (one recorded kind run): with `suite.args={sleep,600}` and `activeDeadlineSeconds=120`, call `helm test --timeout 1m`. Record which limit fires and what the user sees.

**5. Chart rendering** (render script, after `make test-stand-files`)

`helm lint` does not protect this. Without the generated files it logs the `fail` message as INFO and exits 0, so the workflow comment saying otherwise is wrong.
- Default values render no objects.
- Both harness values files render the expected set of kinds and names.
- Each missing input is refused with its own message, one case each: realm files, the stub rule file, `TAG`, `pipStub.instances.<name>.port`, tenant map, tenant-manager repository, username, password.
- The parity Secret password is exactly `ParityM2MSecret1!@#`.
- `E2E_BASE_URL` and `PARITY_AC_BASE_URL`, passed to the harness targets, reach the Job env.
- Changing one realm file changes `checksum/realms`; rendering again without a change does not.
- Every Pod template in the render, found by enumeration, has the restricted settings. Only Keycloak has a writable root filesystem.

**6. Generated files** (needs Docker; new script beside the render script, run in the `chart` job)
- **Realm sets:** compare the output with a directory listing of `test/k8s/authn` and `test/k8s/parity/idp-seed`. The Dockerfile lists the parity realms by hand, so a fourth would be dropped silently.
- **Stale file:** put an extra realm in `files/` first. It must be gone after `make test-stand-files` and absent from the transfer image.
- **User merge:** no user files exist yet, so CI never runs this path. Use a temporary build context:

| User file | Expect |
| --- | --- |
| none | parity realm unchanged |
| `parity-r29-level-m2m`, no profile | `Parity`, `R29LevelM2M`, `parity-r29-level-m2m@example.test` |
| user with its own `firstName` | value kept |
| username already in the realm, new id | build fails |
| new username, id already in the realm | build fails |

I ran the merge and duplicate checks with local `jq`, and all five rows behave this way. The test still has to run them through the Dockerfile.

**7. Transfer image** (needs Docker; same script)
- Build it and copy `/charts` out as the README says.
- `files/` must equal the `make test-stand-files` output.
- Render the copied chart with the README's edited parity values and `--set TAG=1.2.3`. The stub and suite images must be the `ghcr.io/netcracker/…:1.2.3` ones.

**8. pip-stub** (Go, in `main_test.go`)

The new tests write to `routes` directly. Add these through the handlers:
- `*` sent to `/pip-stub/configure` answers an unrouted path.
- `/pip-stub/calls` returns `requestUri` in its JSON.
- A matching rule still wins over `*`.

## Runs to record once

**9. Restricted Pod Security** (kind)
- Create the namespace with `pod-security.kubernetes.io/enforce=restricted`, then run the harness and the suite, for both e2e and parity.
- As a control, a Pod with no security context must be refused there.
- CI uses an unlabelled namespace, so nothing checks this claim now. Labelling it in the CI jobs would make the check permanent, if the two product charts are admitted too. If they are not, record that and check only the stand's Pods.

**10. Reruns on a stand from this commit** (kind)
- `make e2e-harness` with no change keeps the Keycloak Pod.
- Add a user to `authz-test-realm.json` and rerun: the Pod is replaced and the user gets a token. After the documented agent restart, the suite passes.
- `make e2e-suite` twice: the second run streams the new Job's log, not the old one.
- The documented subset command runs only `TestCheckResource`, and `make e2e-harness` then restores the full run.

**11. New parity identities** (kind)

No current case uses them. Request one token for each:
- **Clients** `parity-m2m-tenant-a`, `-b`, `-unknown` and `-empty`: check `tenant-id`. For `-empty`, record whether Keycloak sends an empty claim or none.
- **Users** `mt-a`, `mt-a-admin`, `mt-b`, `mt-b-admin`: check issuer and role.
- **One temporary merged user from item 6:** the password grant must not answer `Account is not fully set up`.

**12. Release and load stand** (GitHub Actions)
- Run `Docker Images Release` with `dry-run: true`. All five images must build, including the two that use the new `build_context` key.
- Run one `SVT load test` cell. That stand moved from Keycloak 26.0 to 26.3.5, and no pull request check covers it.

## No test needed

The label additions, documentation moves and deleted credential files need nothing beyond items 1 and 5.
