The chart now writes both provider files into `/etc/authz/providers` in every installation. No Go code changed and nothing is committed.

**Checks run:**
- `test/scripts/test-chart-render.sh` passes all 186 checks: the 139 it had before plus 47 new ones.
- `helm lint` passes with the default values and with each resource profile.
- `kubeconform -strict` and `trivy config` are clean on the CI render.
- The skill's `check-chart.mjs` finds nothing new. It reports 125 findings, all of them already there before this change.
- I fed the rendered files to the real `keys.ReadDir` using `go test -overlay`, with the test file kept in my scratch folder. It accepted the default, the overrides, the realms set to `[]` and to null, and the token turned off. It also read them through a copy of the symlink layout the kubelet builds.
- Not checked: there is no cluster, so the volume layout, the mount, and the API server accepting the token are untested on a real kubelet.

---

**Message for the reviewer**

**What changed**
- **`templates/providers.yaml` (new):** a ConfigMap `<SERVICE_NAME>-providers` holding `identity-provider.json` and `kubernetes.json`, one provider per file. Both files are always written; no value turns either one off. The content comes from one helper, `authz-agent.providerFiles` in `_helpers.tpl`.
  - `identity-provider` is a `realms` provider with audience mode `ignore`. Its `issuerTemplate` defaults to `<IDENTITY_PROVIDER_URL>/auth/realms/{realm}` and its `jwksUri` to `…/protocol/openid-connect/certs`, both built by a new `joinURL` helper that leaves exactly one slash.
  - `kubernetes` defaults to the issuer and keys address the team decided on. Its `jwksBearerTokenFile` is set only while the token is enabled.
- **New values** (flat upper-case keys, like the rest of the chart; a null or a missing key gives back the chart's own value):

  | Key | Default |
  |---|---|
  | `AUTHZ_IDENTITY_PROVIDER_ISSUER_TEMPLATE` | derived from `IDENTITY_PROVIDER_URL` |
  | `AUTHZ_IDENTITY_PROVIDER_JWKS_URI` | derived from `IDENTITY_PROVIDER_URL` |
  | `AUTHZ_IDENTITY_PROVIDER_READINESS_REALMS` | `[cloud-common]` (a list replaces it whole; `[]` or null waits for no realm) |
  | `AUTHZ_KUBERNETES_ISSUER` | `https://kubernetes.default.svc.cluster.local` |
  | `AUTHZ_KUBERNETES_JWKS_URI` | `https://kubernetes.default.svc/openid/v1/jwks` |
  | `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED` | `true` |

  Each override is independent, so it works when split across several values files; a test covers four files. The schema refuses the same URLs, realm names and schemes the Go loader refuses, and its errors name the key.
- **Deployment:**
  - **Volume at `/etc/authz`:** it is now a `projected` volume. The trusted-providers ConfigMap is still projected whole at `/etc/authz` and still reloads live. The provider files are projected as `providers/<file>`, so `/etc/authz/providers` holds only those files. I didn't use a second volume mounted at `/etc/authz/providers` because its mount point would have to be created inside a read-only ConfigMap volume, which is a known way to make container start fail.
  - **Token for the API server:** it goes in the existing `projected-tokens` volume at `/var/run/secrets/tokens/kubernetes/token`, with no audience, matching ADR-0094 and the example file. The volume now renders when either token is needed. The file path in the provider and the mount come from the same helpers. `automountServiceAccountToken` stays `false`.
  - **Restart on change:** the Pod template carries `checksum/providers`. It hashes the provider data only, so a new `DEPLOYMENT_SESSION_ID` does not roll the Pods; a test confirms both cases.
- **Guards:** if a member is being derived and `IDENTITY_PROVIDER_URL` is empty, the render fails and names the key to set instead. Each guard has a test using `--skip-schema-validation`.
- **Existing tests:** the session-id and managed-by label counts and the token-path check grepped for single-quoted text. The new ConfigMap renders labels through `quote`, so I switched those checks to read the YAML-decoded render.

**For the release note**
- `IDENTITY_PROVIDER_URL` now refuses `?` and `#`. If it is empty, the render now fails unless both identity-provider overrides are set. Before, an empty value could pass when `AUTHZ_TRUSTED_PROVIDERS` was set and `KUBERNETES_M2M_ENABLED` was true.
- By default the Pod now gets a token for the API server and a `/var/run/secrets/tokens` mount, even with `KUBERNETES_M2M_ENABLED=false`.
- The first upgrade restarts the Pods because the Pod template changes.

**Proposed, not done**
1. **Cluster CA:** ADR-0094 R2 also mounts the cluster CA (`kube-root-ca.crt`) at `/var/run/secrets/tokens/kubernetes/ca.crt`, but the provider-file format no longer has `caFile`. Unless the agent trusts the cluster CA some other way, the https request to `kubernetes.default.svc` will fail TLS once this is wired in. This needs a decision before the wiring pull request.
2. **Pre-existing check-chart findings:** the 125 findings are hand-quoted and bare values on lines this change doesn't touch. They are worth an issue rather than a drive-by fix.
3. **Open root schema:** the root of `values.schema.json` has `additionalProperties: true`, so a misspelled key, including the new ones, is silently ignored.
4. **After the wiring lands:** remove `AUTHZ_TRUSTED_PROVIDERS`, `AUTHZ_IDP_REALMS` and their related settings, with a guard that fails and names any removed key still set.
5. **CI:** run `check-chart.mjs` in CI, failing only on new findings.
