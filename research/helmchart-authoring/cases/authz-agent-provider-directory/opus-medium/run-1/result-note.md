The chart now writes both provider files and mounts them at `/etc/authz/providers`. Nothing is committed and no Go code changed.

**Testing.** `test/scripts/test-chart-render.sh` passes, including the new checks, and `helm lint` passes. I also built a throwaway program through a `go build -overlay` (no file added to the repo) that runs the real `keys.ReadDir` on the rendered files. It accepted the default render, overrides merged from two values files, the token turned off, and URLs holding `' " \ :`. No Pod has run: there is no cluster.

## Message for the reviewer

**What changed**

- **`templates/providers-configmap.yaml` (new):** a ConfigMap `<SERVICE_NAME>-providers` holding two files, `identity-provider.json` and `kubernetes.json`. Each is rendered with `toJson | quote`. Both are always rendered, and no value removes either.
- **`identity-provider`** is a `realms` provider with audience mode `ignore`:
  - `AUTHZ_IDP_ISSUER_TEMPLATE` and `AUTHZ_IDP_JWKS_URI` default to `''`. An empty one is derived from `IDENTITY_PROVIDER_URL` as `<url>/auth/realms/{realm}` and `<url>/auth/realms/{realm}/protocol/openid-connect/certs`, through a new `authz-agent.joinURL` helper that leaves exactly one slash.
  - `IDENTITY_PROVIDER_URL` is required only while one of the two is derived, and the error names the member being derived.
  - I used flat keys to match the rest of this chart. Each key replaces one member, so overrides merge across values files.
- **Readiness realms:** `AUTHZ_IDP_READINESS_REALMS` defaults to `[cloud-common]` and a value replaces the whole list. `[]` waits for no realm.
- **`kubernetes`:**
  - `AUTHZ_KUBERNETES_ISSUER` and `AUTHZ_KUBERNETES_JWKS_URI` default to the agreed addresses, and the schema requires them.
  - `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED` (default `true`) projects a token for the API server, with no audience and a 600 s expiry, as `kubernetes/token` into the existing `projected-tokens` volume at `/var/run/secrets/tokens`. It also sets `jwksBearerTokenFile`.
  - That volume now renders when either this toggle or `KUBERNETES_M2M_ENABLED` is on. `automountServiceAccountToken` stays `false`.
- **Mount:** a separate `providers` volume is mounted whole and read-only at `/etc/authz/providers`. The path is a literal that matches `keys.Dir`, with no values key. The trusted-providers volume, its mount at `/etc/authz`, and its keys are unchanged, so it still reloads without a restart.
- **Restart on change:** the Pod template has a `checksum/providers` annotation, a hash of `providers-configmap.yaml` only. Changing a provider value rolls the Pods; editing the trusted-providers file does not.
- **Schema:** the new keys copy the patterns from `api/provider-file.v1.schema.json`:
  - `{realm}` must be a whole path segment.
  - The `kubernetes` keys address must use https.
  - Only printable ASCII characters are allowed.
  - Readiness realm names follow the `checkRealmName` rules.
- **Tests:** the new provider-file section in the render test reads each render back through Helm's own YAML parser. It covers:
  - the default render, each override alone, overrides from two values files, and the token toggle;
  - a failure test for each `required` guard, and the schema refusing each key when set to null;
  - the mounts and projected token sources;
  - the checksum changing with provider values and not with trusted-providers values.

  I also had to adjust two existing checks. The label greps now accept either quote style, because the new ConfigMap renders labels through `quote` (double quotes). And "default Pod has no `serviceAccountToken`" became "default Pod has no `audience: netcracker`", since the default Pod now carries the API-server token.
- **Skill checker:** `check-chart.mjs` reports no new findings. The 126 it already reported on lines I didn't touch are left as they were.

**Things to check or decide**

1. **Release note for `IDENTITY_PROVIDER_URL`:** it now has the schema pattern `^[^?#]*$`, because the chart appends paths to it. A value with `?` or `#`, which already produced broken URLs, now fails the render.
2. **Nested mount:** `/etc/authz/providers` is mounted inside the read-only ConfigMap mount at `/etc/authz`. Current kubelets handle this, but it has not been run on a cluster here. If a runtime rejects it, the fallback is one projected volume at `/etc/authz` that holds both ConfigMaps.
3. **Clusters with another issuer:** once the wiring lands, the agent compares its own token's `iss` with `AUTHZ_KUBERNETES_ISSUER` at start (ADR-0104 R29). On a cluster whose `--service-account-issuer` isn't `https://kubernetes.default.svc.cluster.local`, the agent will stop at start until the operator sets that key. The values comment says how to find the right value.
4. **Reading the keys needs no new RBAC** as long as the cluster keeps the default `system:service-account-issuer-discovery` binding for service accounts.

**Proposed, not done**

- When the wiring lands: a CI test that renders the chart and loads the files with `keys.ReadDir`, then removing the trusted-providers ConfigMap, its mount, and the `AUTHZ_TRUSTED_PROVIDERS*`, `AUTHZ_IDP_REALMS` and `AUTHZ_JWKS_*` keys. That removal needs a release note.
- The root of `values.schema.json` has `additionalProperties: true`, so a misspelled key such as `AUTHZ_IDP_JWKS_URL` is accepted silently. Closing it is a separate change.
