The chart now writes both provider files, and `test/scripts/test-chart-render.sh` passes. It adds about 60 checks, and two existing checks needed updating (see below). I committed nothing, and I didn't change any Go code. I ran `check-chart.mjs` and added no findings. The 126 findings that were already there are untouched.

**What changed**
- **New ConfigMap `<SERVICE_NAME>-providers`** (`templates/providers-configmap.yaml`). It holds `identity-provider.json` and `kubernetes.json`, and `_helpers.tpl` builds them with `toPrettyJson`.
  - `identity-provider` is a `realms` provider with `audience: {mode: ignore}`. The issuer template and the keys address are derived from `IDENTITY_PROVIDER_URL` as `<base>/auth/realms/{realm}` and `.../protocol/openid-connect/certs`, joined with one slash.
  - `kubernetes` uses `https://kubernetes.default.svc.cluster.local` and `https://kubernetes.default.svc/openid/v1/jwks`, with `jwksBearerTokenFile` pointing at the Pod's token.
- **New values:**
  - `AUTHZ_IDENTITY_PROVIDER` takes `issuerTemplate` and `jwksUri`.
  - `AUTHZ_KUBERNETES_PROVIDER` takes `issuer`, `jwksUri` and `jwksBearerToken`, which defaults to true.
  - `AUTHZ_READINESS_REALMS` defaults to `[cloud-common]` and a later values file replaces it whole.
  - Each override is its own map key, so several values files merge member by member. A key set to `null` falls back to the default or the derived value.
  - Both provider objects are closed in `values.schema.json`, so setting `audience` fails. The schema also checks the `{realm}` and https rules.
  - I added `pattern: ^[^?#]*$` to `IDENTITY_PROVIDER_URL`. This is the one change to an existing key's validation.
  - The same checks run in the templates, so they hold under `--skip-schema-validation`.
- **Rolling on upgrade:** the Pod template carries `checksum/providers`, so an upgrade that changes a provider file replaces the Pods.
- **Mounting:**
  - The `trusted-providers` volume is now `projected`, still mounted at `/etc/authz`. It holds the unchanged trusted-providers ConfigMap plus the provider files at `providers/*.json`. I did this because a separate mount at `/etc/authz/providers` would nest inside a read-only ConfigMap mount, which I expect to fail. I couldn't test that without a cluster.
  - The rendered trusted-providers ConfigMap is identical to the base commit's, with and without M2M.
  - The Pod's API-server token and the cluster CA (`kube-root-ca.crt`) go into the `projected-tokens` volume at `kubernetes/token` and `kubernetes/ca.crt`. That volume now exists whenever M2M or the token is on. The token path in the provider file and the mount both come from one helper.

**Existing checks I changed**
- Four checks in `test-chart-render.sh` assumed the `serviceAccountToken` and `path:` strings appear only under M2M, or that a mount is single-quoted.
- I made them read the netcracker source and the mount path through `yq`.
- I made the label counts accept double quotes, because the new ConfigMap uses `quote`.

**Proposed, not done**
- **CA mount:** I mounted the CA (ADR-0094 R2) with the token because the token alone is not useful over https. `jwksBearerToken: false` drops both. Say so if you want the CA kept separate.
- **API-server token:** it has no audience and a 3600 s expiry.
- **Cluster issuer:** on a cluster whose service-account issuer isn't the default, the agent compares the token's `iss` with `issuer` at start, per the schema. Operators there must set `AUTHZ_KUBERNETES_PROVIDER.issuer` before the wiring lands.
- **Wiring PR:** it should decide whether the old `AUTHZ_TRUSTED_PROVIDERS` and `AUTHZ_IDP_REALMS` values go away. It should also drop the trusted-providers mount and its reload setting. Until then `IDENTITY_PROVIDER_URL` is still required by the old ConfigMap even when both addresses are overridden.
- **Release note:** none written. Upgrades add the `kubernetes.io` token volume and a new ConfigMap, and the Pods roll once.
