I've made the chart write both provider files to `/etc/authz/providers`. `test/scripts/test-chart-render.sh` passes, including about 60 new checks. Nothing is committed, Go code is unchanged, and none of this has run on a cluster, since there wasn't one.

**Message for the reviewer**

**What changed and why**

- **Provider files.** A new ConfigMap, `<SERVICE_NAME>-providers` (`templates/providers-configmap.yaml`), holds `identity-provider.json` and `kubernetes.json`. One helper in `_helpers.tpl`, `authz-agent.providerFiles`, builds both files. The ConfigMap and the restart checksum both use it, so they can't drift apart.
- **New values key `AUTHZ_PROVIDERS`.** It is a map, so overrides from several values files merge key by key:
  - `identity-provider.issuerTemplate` and `jwksUri` default to `null`. Each one left `null` is derived on its own from `IDENTITY_PROVIDER_URL`, as `<url>/auth/realms/{realm}` and `<url>/auth/realms/{realm}/protocol/openid-connect/certs`.
  - The type is always `realms` and the audience mode is always `ignore`; no value changes either.
  - `readinessRealms` defaults to `[cloud-common]`. A list replaces it whole, and `[]` waits for no realm.
  - `kubernetes.issuer` and `jwksUri` hold the decided defaults and can be overridden one at a time.
  - `kubernetes.jwksBearerTokenEnabled: true` projects a ServiceAccount token with no audience named, which makes it a token for the API server. It lands at `/var/run/secrets/tokens/kubernetes/token`, and the file's `jwksBearerTokenFile` is built from the same helpers as the mount. `false` drops both.
- **Neither provider can be removed.** `values.schema.json` closes and requires both maps and refuses what the provider format refuses, at the key's path. For renders that skip the schema, the template has matching `required` guards that name the key. An `IDENTITY_PROVIDER_URL` that is empty or holds `?` or `#` fails only when an address is derived from it.
- **`/etc/authz` is now one projected volume.** It holds the unchanged trusted-providers ConfigMap at the top, as before, and the provider files under `providers/`. The kubelet mounts ConfigMap volumes read-only, so as far as I know a second volume can't be mounted at `/etc/authz/providers` underneath it. The trusted-providers file keeps its path, its settings and its reload without restart. Only the volume's name changed, from `trusted-providers` to `authz-config`.
- **Restart on change.** The Pod template carries `checksum/providers`, a SHA-256 of the provider files only. It changes when a provider changes, and stays the same for a session-id label or a trusted-providers edit, which the agent reloads.
- **Tests in `test-chart-render.sh`:**
  - The default render matches `api/examples/provider-file/valid/{identity-provider,kubernetes}.json` exactly.
  - Each address can be overridden on its own and across two values files.
  - The token toggle works, both alone and together with `KUBERNETES_M2M_ENABLED`.
  - The volume items match the ConfigMap's keys.
  - Each null or wrongly typed value fails twice: once at the schema, and once at the template guard with the schema skipped.
  - Five existing checks read the render as text and had to be adjusted: two for the new quoting and annotations block, two because the default render now projects a token, and one for the M2M token's path and mount.
- **Other checks:**
  - I temporarily copied rendered files, including ones with quote and backslash characters and a non-ASCII realm, into `api/examples/provider-file/valid/`. `TestReadDir_AcceptsEveryValidExampleAndRefusesEveryInvalidOne` accepted them, and I then removed them.
  - Three deliberate breaks of the chart (removing the issuer guard, dropping the checksum, always deriving `jwksUri`) were each caught by a test.
  - `check-chart.mjs` reports nothing new: 125 findings, against 126 at the base commit.
  - `helm lint` passes, and the `test/k8s` values files still render.

**For the release note**

- An install that set `IDENTITY_PROVIDER_URL` to empty now fails to render unless it also sets both identity-provider addresses.
- By default the Pod now mounts a token for the API server.

**Proposed, not done**

1. **Check RBAC on a real cluster.** Reading `/openid/v1/jwks` relies on the default `system:service-account-issuer-discovery` binding for all ServiceAccounts. I expect that binding to exist but couldn't check it here. Hardened clusters and OpenShift, where the issuer also differs, need checking before the wiring PR.
2. **Close the root of `values.schema.json`** (it currently allows `additionalProperties: true`), so that a misspelled `AUTHZ_PROVIDERS` key is refused.
3. **Remove the old settings once the wiring lands.** These are `AUTHZ_TRUSTED_PROVIDERS*`, `AUTHZ_IDP_REALMS`, `AUTHZ_JWKS_BOOTSTRAP_REQUIRED` and the trusted-providers ConfigMap, each with a render guard that names its replacement.
4. **Fix the existing findings separately.** The 125 `check-chart.mjs` findings on lines I didn't touch are mostly hand-quoted values; they belong in an issue or a follow-up PR, not this change.
