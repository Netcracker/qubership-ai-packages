# Test plan for 61b7921, "run the kind harnesses on a test-stand chart"

I changed no files, committed nothing, and ran nothing. There is no cluster or Docker daemon here. I read the commit, the chart, the Makefile, the removed manifests, `test/scripts/test-chart-render.sh` and the CI workflow. The repository has no test-stack line, so the nearest neighbour decides the form. That is `test/scripts/test-chart-render.sh`, which uses bash, `helm template`, `jq` and the `pass`/`fail` helpers.

## What exists today
- **`helm lint`** runs on both values files. It only shows that they render.
- **`kind-e2e` and `kind-parity`** run a fresh cluster and a fresh namespace. They cover the happy path of one install, and nothing else.
- **`test-chart-render.sh`** covers only `authz-agent` and `authz-policy-admin`.
- **`pipstub/main_test.go`** covers the pip-stub half of the commit. Nothing covers the chart, the generation stage or the new Makefile mechanics.

The change is configuration and build, so it can change behaviour (§3). A green CI over it covers only the fresh-install happy path on kind.

## A. Chart render tests (medium)
These go in `test/scripts/test-chart-render.sh`, run in the existing "Render assertions" step. That step already comes after `make test-stand-files`. Every failure message prints got and expected, as the neighbours do.

1. **Parts are off by default.** Render with default values and expect no objects. Then render each part alone and expect only its own kinds. The second render is the control that shows the first is silent for a reason.
2. **Each refusal, alone, names its key.** Each case fails with its key in the message, and the same input with the value supplied renders.
   - Empty `TAG` with a stub on.
   - Unknown `idp.realms`, which must name `make test-stand-files`.
   - A stub instance with no `port`.
   - A stub `config` file that does not exist.
   - `tenantManager` with no `tenants`.
   - `tenantManager` with no `imageRepository`.
   - `clientCredentials` with an empty `username`.
   - `clientCredentials` with an empty `password`.
3. **The realm ConfigMap holds exactly the realm files.** Render both values files and compare the ConfigMap keys with a second listing of the sources: `git ls-files` over `test/k8s/authn/*-realm.json` and `idp-seed/*-realm.json`.
   - This is §5's glob row. The Dockerfile selects by glob and the chart selects by glob, so both could miss a file together.
   - Also check that the listing is not empty.
   - Check that each value equals its file. The parity realm equals its source while `testdata/realm/` holds no user files.
   - Check the `realm` names as literals: e2e is `authz-test`, `cloud-common` and the two UUIDs. Parity is `cloud-common`, `parity` and `parity-mt-b`.
   - This is also the check that the realms the agent values name (`AUTHZ_IDP_REALMS`, the trusted-providers entry) exist.
4. **The restart annotation follows the realm files.**
   - Render twice from the same files and expect an equal `checksum/realms`.
   - Render from a scratch copy of the chart with one realm value changed and expect a different checksum.
   - This is the README's promise that a changed realm file restarts Keycloak and an unchanged one does not.
5. **The M2M Secret.**
   - The parity password `ParityM2MSecret1!@#` survives the YAML round trip as a literal.
   - Both pairs of credentials equal the M2M client in the realm JSON that Keycloak imports. The expected side comes from the realm file, not the chart. The e2e pair also equals the deleted `m2m-credentials` files, `test-app-client` and `test-app-secret`.
6. **Properties of every rendered Pod and Service (an open set, enumerated from the render).** Render with all parts on and expect:
   - Every container has `allowPrivilegeEscalation: false` and drops `ALL`.
   - Every Pod has `runAsNonRoot: true` and the `RuntimeDefault` seccomp profile.
   - `readOnlyRootFilesystem: true` everywhere except Keycloak.
   - No `runAsUser` anywhere, which the OpenShift SCC needs.
   - Every selector is `{app: <name>}` and is a subset of its Pod template labels.
   - Every Service `targetPort` names a container port.
   - The set of Deployment names equals a literal. For e2e that is `keycloak`, `pip-stub`, `entitlements-mock`, `tenant-manager`. For parity it is `idp`, `pip-mock`, `entitlements-mock`. The Makefile's `deploy/<name>` and `*_LOCAL_DEPLOYMENTS` rely on these names.
   - The pod count is greater than zero.
7. **The suite Job.**
   - It carries `helm.sh/hook: test`.
   - `--set suite.env.BASE_URL=http://other:9` replaces only `BASE_URL`.
   - `$(RUNTIME_SUITE_RUN)` in `args` has a matching `env` entry.
   - `serviceAccount` true and false: the first renders the account and `serviceAccountName`, the second renders neither.
   - The `/tmp` `sizeLimit` takes the `ephemeral-storage` limit when it is present (256Mi and 512Mi) and falls back to 256Mi when the limit is absent. The `dig` fallback is untested otherwise.

## B. Settings that now reach the test stand (medium, then kind)
`E2E_HELM_ARGS` used to reach two charts and now reaches three (`Makefile:86,92,93,150,154,155`).

**Names the three charts share:**

| Name | Read at |
| --- | --- |
| `TAG` | `authz-agent/values.yaml:5`, `authz-policy-admin/values.yaml:5`, `authz-test-stand/values.yaml` |
| `IMAGE_PULL_POLICY` | `authz-agent/values.yaml:88`, `authz-policy-admin/values.yaml:50`, `authz-test-stand/values.yaml` |

**Cases to render, with the effect asserted:**
- `--set TAG=1.4.0`, a value meant for the agent charts to pull the released images.
  - The stand's `tenant-manager` and `runtime-suite` images become `local/…:1.4.0`. Neither is published, so the kind run would hit ImagePullBackOff.
  - If that is intended, say so in the README. If not, the stand needs its own tag key. This is a probable defect in the change, not in the test.
- `--set IMAGE_PULL_POLICY=Always` against the side-loaded `local/*` images.
- Control: a value for the stand's own setting, such as `pipStub.imageRepository`, still reaches the stub.
- Control: the documented `--set IMAGE_PULL_POLICY=Never` renders `Never` on every container.

Then run `make e2e-harness E2E_HELM_ARGS='--set TAG=1.4.0'` on kind and record what the Pods do.

## C. Generation stage (medium; needs Docker for the full stage, `jq` for 1)
1. **`profile.jq` table, literals, one test each.** Run the filter on a user with no names and expect:
   - `parity-r29-level-m2m` → `Parity` / `R29LevelM2M` / `parity-r29-level-m2m@example.test`. This is the commit message's own example.
   - `parity-m2m` → `M2M`.
   - A username without the `parity-` prefix.
   - A multi-part name such as `parity-order-reader` → `OrderReader`, derived by hand from the comment.
   - Each of `firstName`, `lastName` and `email` already declared stays unchanged. Vary one at a time.
2. **The merge, run through `docker build --target chart-files` on a scratch copy of the context.**
   - Today's state, no user files, gives a parity realm equal to its source (`jq -S`).
   - One file of users is merged, with the fields filled in.
   - Two files merge.
   - A username duplicated across two files fails the build.
   - An id duplicated across two files fails the build.
   - A username duplicated between a user file and the base realm fails the build.
   - A file with a user that has no id passes. The `select(.)` in the id check is the boundary.
3. **The transfer image carries the generated files and no stale ones.** Build the final stage from a checkout that holds a stale `files/realms/e2e/old-realm.json` from an earlier `make test-stand-files`, and list `/charts/authz-test-stand/files`.
   - `.dockerignore` excludes `helm-templates/authz-test-stand/files/`, so the stale file should be absent.
   - A render of the extracted chart with the e2e values must also succeed.

## D. Runs on kind (large; owed, and I could not run them)
All of these are on a cluster created with `kind create cluster --name authz-e2e`, with images loaded by `make e2e-images`.

1. **Inherited state.** The earlier version left kubectl-applied objects in `authz-e2e` and `authz-parity`: Deployments, Services, the `keycloak-realms` and `pip-mock-config` ConfigMaps, the `authz-agent-client-credentials` Secret, and the `runtime-suite` ServiceAccount. None carries Helm's ownership annotations.
   - Create them from the previous commit: `git worktree` at `HEAD~1` and its `make e2e-harness`. Do not build a fixture from the new code.
   - Then run `make e2e-harness` and `make parity-harness` from HEAD.
   - Expect Helm to refuse to adopt `keycloak`, the Secret and so on with "invalid ownership metadata". The promised outcome must be one of three: it adopts them, it migrates them, or it fails naming a remedy (`make e2e-down`, or deleting the namespace).
   - Today I expect it to fail with Helm's own message and no remedy, and the README says nothing about it. That needs a documented remedy, shown run on this state, or an automated one.
2. **Fresh install passes.** This is the existing `make e2e` and `make parity`. State that this is the only path CI covers.
3. **Restart behaviour.**
   - Run `make e2e-harness` twice with no change and expect the same Keycloak Pod UID (the control).
   - Edit one realm file, for example a client secret, and run `make e2e-harness`. Expect a new Pod, and a token request with the new secret to succeed and one with the old secret to fail.
4. **Restricted Pod Security Standard.** Label the namespace `pod-security.kubernetes.io/enforce=restricted` and install both stands.
   - Expect every Pod to be created and ready, with no `violates PodSecurity` event.
   - This also shows that `runAsNonRoot` accepts every image. The four built images use `USER 10001:10001`, and Keycloak's user is numeric.
   - Expect the suite to write to `/tmp` and not fail on the read-only root filesystem.
5. **The suite Job is a hook.** After `make e2e-harness` there is no `runtime-suite` Job. After `make e2e-suite` there is one, and the log was streamed.

## E. The replaced waiting mechanism, failure runs (§3)
The old mechanism was `kubectl rollout status` with a 2 minute timeout per stub and 10 minutes for Keycloak. For the suite it was `wait --for=condition=Ready` for 3 minutes, then `logs -f`, then `wait --for=condition=Complete` for 1 minute. The new one is `helm upgrade --wait --timeout 10m`. For the suite it is `helm test --timeout 15m` in the background, `kubectl wait --for=create` for 2 minutes, a poll of up to 90 × 2 s, and then `logs -f`. For each fault below, run it on the old commit and on HEAD, then record both durations and both outputs in the PR.

| Fault | Old (from the old code) | New, to be run |
| --- | --- | --- |
| Image not side-loaded, the most common fault on kind (skip `kind load`, or a typo in the repository) | `rollout status` fails after 2 minutes | `--wait` runs to 10 minutes. That is **later than old**, so give it a bound at the old time (`--timeout 2m`, or a pre-check), or give a reason |
| The suite Pod cannot start (image missing for the suite only) | `kubectl wait` fails after 3 minutes | `helm test` waits up to 15 minutes, the longest attempt, since the Job deadline is also 900 s. Same remedy |
| The suite fails its tests | The log, then the `Complete` wait fails after up to 1 minute | The log, then `helm test` fails at once. Expect faster and a changed message. Check the `make` exit code is non-zero |
| `make e2e-suite` with no release installed | Applies the Job anyway | `helm test` fails at once, but `kubectl wait --for=create` blocks for 2 minutes before the recipe returns. Print what the user sees |
| Keycloak never becomes ready (a broken realm JSON, which the import rejects) | `rollout status` fails after 10 minutes | `--wait` fails after 10 minutes. Compare the output, since a quieter one must print what the old one printed (pod state and last event) |
| An older `kubectl` without `wait --for=create` (added in 1.31) | Not applicable | Run the recipe on the oldest `kubectl` that CI or the docs allow, and name the required version |

For the second row, one attempt is one `helm test` call, counted at its 15 minute timeout.

## Not owed
- Coverage numbers.
- A test of `values.yaml` constants against themselves.
- A test for the pip-stub default route. `main_test.go` already covers it.

## Questions for the author
- Is `E2E_HELM_ARGS` meant to reach the stand's `TAG`?
- Is the kubectl-applied inherited state meant to be migrated, or to be removed by hand with a documented remedy?

## Message for the pull request author
> The move from `kubectl apply` to the test-stand chart owes tests that the green `kind-e2e` and `kind-parity` runs don't give. Those runs start from a clean cluster and cover the success path only.
>
> **Owed in `test-chart-render.sh`:** defaults off; each refusal, alone, naming its key; the realm ConfigMap against a second listing of the sources; the checksum annotation; the Secret against the realm's client; the restricted-PSS fields, selectors and Deployment names over everything rendered; the suite Job and its `BASE_URL` override.
>
> **Owed for the generation stage:** a `profile.jq` table, and the merge and duplicate checks through `docker build --target chart-files`.
>
> **Two probable defects:**
> - **`E2E_HELM_ARGS` now reaches the stand.** `TAG` and `IMAGE_PULL_POLICY` are shared with the other two charts, so `--set TAG=<release>` now retags the unpublished tenant-manager and runtime-suite images.
> - **Clusters from before this commit.** Objects from the old `kubectl apply` have no Helm ownership annotations, so I expect `make e2e-harness` to fail on them with no remedy documented. Run it on a cluster built from `HEAD~1`, and document or automate the remedy.
>
> **Owed on kind:** the restart and no-restart runs, a restricted-PSS namespace, and the failure runs of the new wait. Old against new for an unloaded image shows 2 minutes against 10 for the stubs, and 3 minutes against up to 15 for the suite. Give the new wait a bound at the old time, or a reason, with both durations and outputs in the description.
