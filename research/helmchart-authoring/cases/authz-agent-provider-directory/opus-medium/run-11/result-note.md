The chart now writes both provider files and mounts them at `/etc/authz/providers`. `test/scripts/test-chart-render.sh` passes, with new checks added, and `helm lint` is clean. I also loaded the three renders (defaults, overrides, token off) with the agent's own `keys.ReadDir`, through a throwaway test that I deleted afterwards, and it accepted all three. There's no cluster here, so nothing was actually installed. Nothing is committed, and no Go code changed.

## Message for the reviewer

**What changed and why**

- **New ConfigMap `<SERVICE_NAME>-providers`** (`templates/providers-configmap.yaml`). It holds `identity-provider.json` and `kubernetes.json`, built by the `authz-agent.providerFiles` helper in `_helpers.tpl`. Both providers render in every installation, and no value removes either of them.
  - `identity-provider` is a `realms` provider with audience `{"mode":"ignore"}`.
  - Its issuer template and keys address are derived from `IDENTITY_PROVIDER_URL` by joining `/auth/realms/{realm}` (and `…/protocol/openid-connect/certs` for the keys). A new `joinURL` helper ensures a trailing slash on the URL doesn't produce `//`.
- **Six new values keys**, one per setting, so each can be set in any values file on its own:
  - `AUTHZ_IDENTITY_PROVIDER_ISSUER_TEMPLATE`
  - `AUTHZ_IDENTITY_PROVIDER_JWKS_URI`
  - `AUTHZ_IDENTITY_PROVIDER_READINESS_REALMS` (`[]` means wait for no realm)
  - `AUTHZ_KUBERNETES_ISSUER`
  - `AUTHZ_KUBERNETES_JWKS_URI`
  - `AUTHZ_KUBERNETES_JWKS_BEARER_TOKEN_ENABLED`

  The first five are `null` in `values.yaml`, and the defaults live in the template. So unset, `null` or `''` all give the default: `null` clears an earlier file's setting, and `helm upgrade --reuse-values` from an old release still works. An address you leave out is still derived.
- **Render-time refusal of bad values.** The schema copies the URL and realm-name patterns from `api/provider-file.v1.schema.json`, so a value the agent would refuse at start fails the render and names the key. If `IDENTITY_PROVIDER_URL` is empty while one of the two addresses still has to be derived from it, the render fails with a message naming the keys.
- **Deployment:**
  - The new ConfigMap is mounted whole at `/etc/authz/providers`. The agent skips dot-entries and follows symlinks, so a whole mount is safe.
  - Annotation `checksum/providers` hashes the provider data only, not the ConfigMap's labels. A change to a file restarts the Pods; a new session ID doesn't.
  - When the token toggle is on (the default), the Pod gets an API-server token at `kubernetes/token` in the existing `projected-tokens` volume. That volume, mounted at `/var/run/secrets/tokens`, now renders whenever M2M mode or this token needs it. The `jwksBearerTokenFile` path and the mount come from the same helpers.
- **Trusted-providers ConfigMap, its mount at `/etc/authz` and its settings are unchanged.**
- **Tests:** the new section covers the defaults, overrides across two values files (including quote and backslash characters), `null` and `''`, the guard, schema refusals, mounts and tokens in each mode, and the checksum. I deliberately broke three behaviours (address derivation, the checksum, the token toggle) and the tests caught each one. Three existing assertions were adjusted:
  - The default install now has a service-account token.
  - The label counts accept both quote styles.
  - The Pod-template label block now ends at `annotations:`.

**Not verified (needs a cluster)**

- The nested mount `/etc/authz/providers` inside the read-only trusted-providers ConfigMap volume relies on the kubelet creating the mount point. As far as I know it has done that since Kubernetes 1.10.
- The API-server token uses the default audience. I assumed `/openid/v1/jwks` accepts any service-account token through the default `system:service-account-issuer-discovery` binding.

**Release-note items**

- `IDENTITY_PROVIDER_URL` now refuses `?` and `#`.
- An empty `IDENTITY_PROVIDER_URL` now fails the render even when `AUTHZ_TRUSTED_PROVIDERS` is set, unless both identity-provider addresses are set.
- Every Pod now holds an API-server token by default; `AUTHZ_KUBERNETES_JWKS_BEARER_TOKEN_ENABLED=false` turns it off.
- Editing the provider ConfigMap on a live cluster takes effect only after the Pods restart.

**Proposed, not done**

- `check-chart.mjs` reports 126 findings, all in lines that existed before this change; the new lines add none. They are hand-quoted `'{{ … }}'` interpolations and `printf "%s"` in `trustedProviders` and `validateValues`. I suggest a separate cleanup, during which `AUTHZ_M2M_TOKEN_URL` and the trusted-providers helper should also use `joinURL`.
- `AUTHZ_PAP_CLIENT_TOKEN_FILE` and the `projected-tokens` mount path can drift apart; they should come from one source.
- The patterns copied from the provider-file schema can drift from it; a test could compare the two.
- Once the wiring lands, retire the trusted-providers ConfigMap, `AUTHZ_IDP_REALMS` and their reload settings.
