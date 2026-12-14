The chart now writes both provider files to `/etc/authz/providers` in every installation. `test/scripts/test-chart-render.sh` passes, `helm lint` is clean, and `check-chart.mjs` finds nothing on the lines I wrote. Nothing is committed, and no Go code changed. I couldn't test the nested mount or the API-server token on a cluster.

**Message for the reviewer**

**What changed**
- **Provider files.** A new `templates/providers-configmap.yaml` holds `identity-provider.json` and `kubernetes.json`, one provider each, mounted whole at `/etc/authz/providers`. The default render matches `api/examples/provider-file/valid/` except that `kubernetes` has no `$schema` member.
- **`identity-provider`.** It is a `realms` provider with audience `ignore`.
  - The chart derives `issuerTemplate` and `jwksUri` from `IDENTITY_PROVIDER_URL`. A trailing slash on the URL is handled.
  - `IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `IDENTITY_PROVIDER_JWKS_URI` override them independently. They are separate scalars that default to null, so they merge across several values files. The one left null is still derived.
  - `IDENTITY_PROVIDER_READINESS_REALMS` defaults to `[cloud-common]`, and a list from a values file replaces it.
- **`kubernetes`.** It uses `KUBERNETES_PROVIDER_ISSUER` and `KUBERNETES_PROVIDER_JWKS_URI`, defaulting to the two addresses you gave.
  - They override independently, in the same way.
  - `KUBERNETES_PROVIDER_TOKEN_ENABLED` defaults to true and sets `jwksBearerTokenFile` to `/var/run/secrets/tokens/kubernetes/token`. The Pod gets a projected token with no `audience`, so the API server takes it as its own.
  - Only an explicit `false` turns the token off, so `--reuse-values` keeps the default.
- **Restart on upgrade.** The Pod template carries `checksum/providers`, a hash of the provider files only. Editing the trusted-providers ConfigMap does not roll the Pods, and the DEPLOYMENT_SESSION_ID label is not part of the hash, so a new session alone does not roll them either.
- **Existing mounts.** The trusted-providers ConfigMap, its mount and its settings are untouched.
- **Token volume.** The `projected-tokens` volume now exists under M2M, under the Kubernetes token, or both. Without M2M the Pod therefore now has a projected-token volume at `/var/run/secrets/tokens`, though it holds only `kubernetes/token`.
- **Schema.** There are schema entries and patterns for the new keys. Render guards check that a template or jwks value holds `{realm}` and that the Kubernetes keys address uses https.
- **Tests.** About 40 new checks in `test-chart-render.sh` decode the rendered ConfigMap with `yq` and `jq`. They cover the defaults, each override alone and across two files, the readiness list, the token off, mounts under four M2M/token combinations, the checksum, and each guard.
- **Edited existing checks.** I changed two label checks and the token mount check to accept `quote`d values, and one check that the default install has no `serviceAccountToken`, which is no longer true.

**Things to know**
- I added `"pattern": "^[^?#]*$"` to `IDENTITY_PROVIDER_URL`, as the skill asks. An existing install with `?` or `#` in that URL now fails the schema. It would already have produced a wrong M2M URL.
- `/etc/authz/providers` is mounted inside the read-only `/etc/authz` ConfigMap mount, which the requirement forces. I expect this to work. Please check it on a cluster first.
- The Kubernetes token relies on the cluster's default RBAC. `system:service-account-issuer-discovery` is normally bound to service accounts, so the Pod can read the keys. A hardened cluster may need a binding.
- `IDENTITY_PROVIDER_URL` is still required by the legacy trusted-providers template. I could not make it optional while that file is generated, so I dropped the test that tried.

**Proposed and not done**
- Wiring `ReadDir` into the agent.
- Removing `AUTHZ_TRUSTED_PROVIDERS*`, `AUTHZ_IDP_REALMS` and the old ConfigMap once the wiring lands.
- Validating the rendered files against `api/provider-file.v1.schema.json` in CI.
- A release note for the new keys and the `IDENTITY_PROVIDER_URL` pattern.
- The 127 findings `check-chart.mjs` already reported on the base commit (the same count before and after my change), which I left alone as the skill asks.
