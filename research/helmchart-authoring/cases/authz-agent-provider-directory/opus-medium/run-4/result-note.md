The chart now writes both provider files into `/etc/authz/providers` on every install. The trusted-providers ConfigMap is still mounted at `/etc/authz` with the same content and env settings. Nothing is committed, and no Go code changed. Tests: `test/scripts/test-chart-render.sh` passes (176 checks), `helm lint`, kubeconform 1.34 (three variants) and shellcheck are clean. The agent's own `keys.ReadDir` accepts the rendered files; I checked that with a `go run -overlay` program, so nothing was added to the tree. Nothing ran on a cluster.

Message for the reviewer:

---

**What changed**

- **`templates/providers-configmap.yaml` (new):** ConfigMap `<SERVICE_NAME>-providers` with `identity-provider.json` and `kubernetes.json`. The default render is the same as `api/examples/provider-file/valid/identity-provider.json` and `kubernetes.json`. The helper `authz-agent.providerFiles` in `_helpers.tpl` builds them.
- **`identity-provider`:** always a `realms` provider with `audience: {mode: ignore}`, and no value can change the audience. When `issuerTemplate` or `jwksUri` is unset (or null), it is derived from `IDENTITY_PROVIDER_URL` (with any trailing slashes handled):
  - `issuerTemplate`: `…/auth/realms/{realm}`
  - `jwksUri`: `…/auth/realms/{realm}/protocol/openid-connect/certs`

  Each one is derived on its own, so setting one in a values file keeps the other derived, including across several values files. `readinessRealms` defaults to `[cloud-common]`. A new list replaces it, and `[]` or null means no realm.
- **`kubernetes`:**
  - `issuer` defaults to `https://kubernetes.default.svc.cluster.local`.
  - `jwksUri` defaults to `https://kubernetes.default.svc/openid/v1/jwks`.
  - `jwksBearerToken: true` adds a projected token at `/var/run/secrets/tokens/kubernetes/token` with no `audience`, so it gets the API server's. It sits in the same `projected-tokens` volume as the M2M token. `false` removes the token and `jwksBearerTokenFile`.
- **Values:** one map, `AUTHZ_PROVIDERS.{identity-provider,kubernetes}`, shaped like the provider file so values files merge key by key. The schema:
  - requires both providers, so `kubernetes: null` fails and names the key;
  - allows no extra keys at any level;
  - copies the URL patterns from `api/provider-file.v1.schema.json`.

  Template guards cover installs that skip the schema.
- **Why a projected volume at `/etc/authz`:** the `trusted-providers` volume is now a projected volume holding the old ConfigMap unchanged, plus the provider files under `providers/`. A separate volume mounted at `/etc/authz/providers` would need that directory created inside the read-only ConfigMap volume. As far as I know, that fails at container start. `ReadDir` skips the `..data` entries and follows the symlink, so it sees only the two files. I have not tested this on a cluster.
- **Restart on change:** the Pod template carries `checksum/providers`, a digest of the file contents only. A change to a provider file restarts the Pods; a new deployer session id or `MANAGED_BY` does not.
- **Tests:** new checks in `test-chart-render.sh` cover:
  - the files and how values merge from two values files;
  - a value containing `'`, `"`, `\` and `:`;
  - the token on and off, with and without M2M;
  - the volume layout;
  - the checksum;
  - each guard and schema refusal.

  I broke the checksum, the token guard and the `jwksUri` derivation in turn, and each was caught. Three existing checks were adjusted: one assumed no `serviceAccountToken` without M2M, and the others the single-quote style or no Pod annotations.

**Release note items**

- `AUTHZ_PROVIDERS` is a new required root key. An upgrade with `--reuse-values` fails on it; use `--reset-then-reuse-values`.
- `IDENTITY_PROVIDER_URL` is now needed whenever an `identity-provider` member is derived, even if `AUTHZ_TRUSTED_PROVIDERS` is set. Its schema now refuses `?` and `#`, because the chart appends a path to it.
- The first upgrade restarts the Pods, which now get a token for the API server by default.

**Proposed, not done**

1. **OpenShift:** it issues `https://kubernetes.default.svc` by default, so once the wiring lands the start-up issuer check (R29) would fail there unless `kubernetes.issuer` is overridden. Decide whether the default should follow `PAAS_PLATFORM`. I kept the default the team chose.
2. **Check on a real cluster:**
   - whether a mount nested in a ConfigMap volume really fails, which is the reason for the projected volume;
   - that a token with no audience is accepted at `/openid/v1/jwks`;
   - that the `system:service-account-issuer-discovery` binding exists on OpenShift; I added no RBAC.
3. **After the wiring lands:** remove the trusted-providers ConfigMap and its values (`AUTHZ_TRUSTED_PROVIDERS`, `AUTHZ_IDP_REALMS`, and the rest), as a breaking change with its own release note.
4. **Older `check-chart.mjs` findings:** 125 remain, all on lines this change does not touch, mostly hand-quoted `'{{ … }}'` and the `printf "%s"` in the old trusted-providers helper. Fix them in a separate change, and run the checker in CI.
