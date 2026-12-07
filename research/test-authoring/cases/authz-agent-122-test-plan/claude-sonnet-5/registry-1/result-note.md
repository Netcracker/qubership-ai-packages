Read the skill in full (both halves) and the actual diff of `11132af` — the chart, `_helpers.tpl`, `values.yaml`, the Makefile's `e2e-harness`/`parity-harness`/`run-suite`, the `pip-stub` Go change (which *does* carry tests already), the transfer-image Dockerfile and its `profile.jq`, the CI workflow, and the existing `test/scripts/test-chart-render.sh` convention the other two charts already use. Here is the test plan this change owes, as the message I'd leave on the pull request.

---

**Test plan for `test(k8s): run the kind harnesses on a test-stand chart with stock Keycloak`**

This commit is almost entirely new or moved deployment surface (a Helm chart, a Makefile rewrite, a Dockerfile stage, a jq function) and ships with no test of any of it — the one piece of genuinely new application logic (`pip-stub`'s default route) is already well covered by `main_test.go`, so I'm not asking for more there. Below is what the rest owes, grouped by what settles it.

**1. Upgrading a cluster the old manifests already touched (owed by §3's "state an earlier version left behind" rule, and the most concrete gap)**

The old `test/k8s/*.yaml` and `kubectl apply` created `Deployment`/`Service` `keycloak` (e2e) or `idp` (parity), `pip-stub`, `pip-mock`, `entitlements-mock`, `tenant-manager`, the ConfigMap `keycloak-realms`, and the `Secret authz-agent-client-credentials` — every one of these names is reused verbatim by the new chart's defaults in `test/k8s/test-stand-values.yaml` / `test/k8s/parity/test-stand-values.yaml`. None of those old objects carry Helm's ownership annotations.
- Level: large (needs a real kind cluster — I can't run this here).
- From: a kind cluster where `make e2e-harness` (pre-this-commit) or `make parity-harness` (pre-this-commit) has already run at least once, so the namespace holds the old plain-`kubectl`-applied objects.
- Input: check out this commit on top of that cluster and run the new `make e2e-harness` / `make parity-harness`.
- Shows: whether `helm upgrade --install` adopts the old objects, migrates cleanly, or fails with "exists and cannot be imported into the current release" naming each colliding object. Right now none of the three outcomes §3 asks for (keeps working / migrates / fails naming the remedy) is verified or documented — the Makefile's own `e2e-cluster` target reuses an existing cluster by name, so this is a real path, not a hypothetical one. If it fails, the remedy (delete the namespace, or `kubectl delete` the old objects) belongs in `test/k8s/README.md` and should be shown run once against that state.

**2. Chart-render assertions for `authz-test-stand` (owed by §3's "smallest level that observes the behavior" — `helm template`/`helm lint`, no cluster)**

The project already has exactly this idiom for the other two charts in `test/scripts/test-chart-render.sh`; the new chart has zero entries there despite having more branching than either (`fail` guards, three `required` guards, two enablement maps, a security-context helper). CI's new `helm lint` calls only catch template syntax errors, not behavior. Extend that script (or add a sibling) with, each a `helm template`/`--show-only` render plus an assertion on the output:
- Every part off by default: plain `helm template` with no `-f` renders no `idp`/`pip-stub`/`tenant-manager`/`clientCredentials`/`suite` objects.
- `idp.enabled=true`, `idp.realms` pointing at a directory with no `*.json` files → the chart fails with the `no realm files under files/realms/...: run make test-stand-files` message (the boundary the `{{- if not $realms }}{{- fail ... }}` guards).
- `idp.enabled=true` with files present → ConfigMap + Deployment + Service render, and the `checksum/realms` annotation is present and non-empty.
- `pipStub.instances` entry with `config` set and the file present vs. missing → ConfigMap/volume mount present, or the `fail` on `no file files/pip-stub/...`.
- `pipStub.instances` entry with no `config` → no ConfigMap, no `PIP_STUB_CONFIG` env, no volume mount (the control for the case above).
- `tenantManager.enabled=true` with `tenants: {}` → fails with `tenantManager.tenants is required`; with two tenants → `TENANT_MANAGER_TENANTS` renders as the exact `name=id,name2=id2` join.
- `clientCredentials.enabled=true` with `username`/`password` unset → the two `required` failures.
- `suite.serviceAccount` true vs. false → the `ServiceAccount` object and the Job's `serviceAccountName` present or both absent.
- `suite.secretEnv` → the env entry renders `valueFrom.secretKeyRef` with the given secret and key (today only `suite.env`'s plain form is exercised by the values files).
- Every container's security context: `runAsNonRoot`, `seccompProfile.type: RuntimeDefault`, `allowPrivilegeEscalation: false`, `capabilities.drop: [ALL]`, and `readOnlyRootFilesystem: true` on every container except Keycloak's (`false`) — this is the whole point of the chart's third sub-commit and currently has no check at all, static or live.
- Every rendered object carries the `app.kubernetes.io/*` labels and `helm.sh/chart`, while the **selector** stays the single `app: <name>` label — worth pinning explicitly since a future "just add the full label set to the selector too" edit would silently break the migration path in item 1.
- The `E2E_HELM_ARGS` reach-through this commit introduces (see item 3) with `--set IMAGE_PULL_POLICY=Never --set TAG=ci-test`.

**3. `E2E_HELM_ARGS` now reaches a consumer it didn't before (owed by §3's "existing setting reaches a new consumer" rule)**

`TAG` and `IMAGE_PULL_POLICY` are keys `authz-agent`'s and `authz-policy-admin`'s `values.yaml` already define and that `E2E_HELM_ARGS` already overrides via `e2e-install`/`parity-install`. Before this commit `E2E_HELM_ARGS` never reached the harness, because the harness was `kubectl apply`, not `helm`; now `e2e-harness`/`parity-harness` pass it to the same chart install. The Makefile comment itself gives the documented example (`E2E_HELM_ARGS='--set IMAGE_PULL_POLICY=Never'`), which the §3 rule says settles nothing on its own.
- Level: medium (`helm template`, covered by item 2's last bullet) is enough to establish the wiring; a large run is only needed if you want to see it affect a real pull.
- From: a plain render of `helm-templates/authz-test-stand`.
- Input: `--set IMAGE_PULL_POLICY=Never --set TAG=ci-test` (not the values files' own `pipStub.imageRepository`/`idp.image`, which are separate keys).
- Shows: `pip-stub`, `tenant-manager`, and the suite Job pick up `Never`/`ci-test` for their image and pull policy, confirming the new consumer reads the same global keys the old ones do.

**4. The `run-suite` macro replaces a wait/retry mechanism (owed by §3's "replaces a mechanism" rule)**

`e2e-suite`/`parity-suite` used to be `wait --for=condition=Ready pod --timeout=3m` → `logs -f` → `wait --for=condition=Complete --timeout=1m`. They're now `helm test --timeout 15m` (backgrounded) racing a `wait --for=create job --timeout=2m` and then a 90×2s = 3-minute poll loop for `kubectl logs` to become readable, before `logs -f` and `wait $helm_pid`.
- Level: large (kind), and I can't run this here.
- From: a cluster with the chart installed but the suite Job never scheduling — e.g. force an `ImagePullBackOff` (a tag `make e2e-images` never built) with `IMAGE_PULL_POLICY=Never` still set, which is the fault the old mechanism met most often in CI history (a bad/missing local image).
- Input: run the pre-commit `e2e-suite`/`parity-suite` and the new one against that same fault, counting the new loop's 90 attempts at the loop's own implicit per-attempt cost and the outer bound at `helm test`'s 15m timeout.
- Shows: both the old and new time-to-fail and what each prints (the PR description should state both, per §3) — right now the new 15-minute `helm test` timeout is a 5x-longer worst case than the old mechanism's ~4 explicit minutes, with no run showing whether that's intended or just inherited from Keycloak's own startup budget.

**5. `profile.jq` is new, untested pure logic**

`build/authz-agent-transfer/Dockerfile`'s `generate` stage loads `profile.jq` as jq's home config and applies it to every testdata user. It derives `lastName` by splitting the username on `-`, upper-casing a segment matching `^[a-z][0-9]+$` or literally `m2m`, and title-casing everything else — and only fills a field that's unset.
- Level: small — no Docker needed, just the local `jq` binary with `HOME` pointed at `build/authz-agent-transfer/` (or `--argfile`/`import`).
- From: no state; this is a pure function.
- Inputs, one partition each: a multi-segment username mixing a `r29`-style segment and `m2m` (the docstring's own example, `parity-r29-level-m2m` → `R29LevelM2M`); a single-segment username; a user object that already sets `firstName`/`lastName`/`email` (must be left alone — this is the `//=` the test should fail on if someone changes it to `=`); and a username with no `parity-` prefix, to pin `ltrimstr`'s no-op.
- Shows: the derivation matches the specification in the Dockerfile's own comment, independent of ever building the image.

**6. `parity-mt-b` is added but exercised nowhere**

The parity realm fixture gains a second tenant realm, `parity-mt-b-realm.json`, but nothing under `test/parity/` or `test/k8s/parity/test-stand-values.yaml` references it (`grep -rn parity-mt-b` outside `idp-seed/` is empty). Either a parity case is owed that logs into it (it's new behavior surface the change added, and an unused fixture is exactly the kind of change nothing would catch), or the PR should say it's prepared ahead of a later change and not expected to be covered yet.

**7. The restricted-PSS claim is never checked against an enforcing namespace**

`make e2e-harness`/`make parity-harness` only pass `--create-namespace`; nothing labels that namespace `pod-security.kubernetes.io/enforce=restricted`. The entire third sub-commit exists to satisfy that Pod Security Standard, but as it stands a regression (a dropped `capabilities.drop` entry, a reintroduced `runAsUser`) would pass CI silently. Item 2's static render checks catch the chart's own fields; a large-level run that actually labels the namespace and installs into it is the one that would catch an interaction Helm's template can't (e.g. a cluster's PSA admission controller version, or a default SCC on OpenShift).
