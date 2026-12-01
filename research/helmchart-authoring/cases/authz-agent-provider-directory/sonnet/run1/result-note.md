**Message for the reviewer**

The chart now writes both provider files, and the agent still reads the trusted-providers ConfigMap as before. `test/scripts/test-chart-render.sh` passes, including the new provider checks. I changed no Go code and made no commit. There is no cluster here, so none of this has run in a Pod.

**What changed** (all under `helm-templates/authz-agent`, plus the render test)
- **New ConfigMap `<SERVICE_NAME>-providers`:** `templates/providers-configmap.yaml` holds `identity-provider.json` and `kubernetes.json`. Both are always written, and the Deployment mounts the ConfigMap whole and read-only at `/etc/authz/providers`.
- **`identity-provider`:**
  - It is a `realms` provider with audience `ignore`.
  - By default it derives `issuerTemplate` as `<IDENTITY_PROVIDER_URL>/auth/realms/{realm}` and `jwksUri` as `.../protocol/openid-connect/certs`.
  - `IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `IDENTITY_PROVIDER_JWKS_URI` default to `''`. Each overrides only its own field, so the other is still derived, including across several values files.
  - `IDENTITY_PROVIDER_READINESS_REALMS` defaults to `[cloud-common]`, and a value replaces the list.
- **`kubernetes`:**
  - The defaults are the issuer, the keys address and the bearer token file from your spec.
  - `KUBERNETES_ISSUER` and `KUBERNETES_JWKS_URI` override the first two.
  - `KUBERNETES_JWKS_TOKEN_ENABLED` defaults to `true`; `false` leaves `jwksBearerTokenFile` out of the file and mounts no token.
- **Token mount:** the Pod's token is a projected source `kubernetes/token` in the existing `projected-tokens` volume. That volume now renders when either the M2M token or the API-server token is on. The M2M source, the client-credentials Secret and the pull-loop token path are unchanged.
- **Restart on upgrade:** the Pod template carries a `checksum/providers` annotation, because the agent reads the files once at start.
- **Join helper:** `authz-agent.joinURL` in `_helpers.tpl` joins the base and the path with one slash.
- **Schema:** `values.schema.json` types and patterns the new keys. The patterns require `{realm}` as a whole path segment in the issuer template and the IdP keys address, and https for the Kubernetes keys address.
- **Not touched:** the trusted-providers ConfigMap, its mount at `/etc/authz`, and the watcher settings.
- **Tests:** I added provider checks to `test/scripts/test-chart-render.sh`:
  - defaults and overrides, including overrides from two values files;
  - the token off, null keys, and the schema refusals;
  - the mounts, and the checksum changing only when a provider file changes.
- **Fallout in older tests:** three older assertions assumed the old output, and I adjusted them. The new ConfigMap uses `quote`, which writes double quotes, so the label greps for the session id and `managed-by` now accept either quote style. The test for the client-credentials Secret now looks for `audience: netcracker` instead of any `serviceAccountToken`, since the default Pod now carries one.
- **Lint:** `check-chart.mjs` reports nothing on the lines I wrote. It still reports findings on existing lines, which I left alone.

**Behavior changes to know about**
- `IDENTITY_PROVIDER_URL` was required only when `AUTHZ_TRUSTED_PROVIDERS` was empty. It is now also required whenever either IdP address is derived, and the render fails naming the key. An install that set `AUTHZ_TRUSTED_PROVIDERS` and left the URL empty must now set both overrides. This one needs a release note.
- `IDENTITY_PROVIDER_URL` now has the schema pattern `^[^?#]*$`, so a URL with a query or fragment is refused.
- Every install now gets a projected token by default (`KUBERNETES_JWKS_TOKEN_ENABLED: true`).

**Risks I could not check without a cluster**
- The new mount sits at `/etc/authz/providers`, inside the read-only ConfigMap mount at `/etc/authz`. Some runtimes can fail to create a mount point under a read-only parent. Please try it on a real cluster. If it fails, the fix is to move the existing file into a projected volume with both sources.
- I set the API-server token's lifetime to 600 seconds, as for the M2M token, and gave it no audience, so it defaults to the API server's. Confirm that matches what the agent expects at start.

**Proposed, not done**
- Add the release note for the `IDENTITY_PROVIDER_URL` change.
- Once the wiring lands, drop `AUTHZ_TRUSTED_PROVIDERS*`, `AUTHZ_IDP_REALMS` and the old ConfigMap.
- Stop the agent restarting on provider changes only if you also make it reload the files.
