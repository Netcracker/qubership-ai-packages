The chart now writes the `identity-provider` and `kubernetes` provider files to `/etc/authz/providers` in every installation. `test/scripts/test-chart-render.sh` passes, including the new provider-file checks, and `check-chart.mjs` reports nothing on the lines I added. There is no cluster here, so none of it has run on a real kubelet, and I did not commit.

**What changed**

- **Provider files.** A new ConfigMap `<SERVICE_NAME>-providers` (`templates/providers-configmap.yaml`) holds `identity-provider.json` and `kubernetes.json`. With default values they are identical to the valid examples under `api/examples/provider-file/valid/`, and a test checks that.
- **`identity-provider`.** It is a `realms` provider with audience mode `ignore`.
  - **Derivation:** `IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `IDENTITY_PROVIDER_JWKS_URI` are derived from `IDENTITY_PROVIDER_URL` while empty. Each can be overridden alone, also across several values files, and the other stays derived from the URL.
  - **Required URL:** `IDENTITY_PROVIDER_URL` is required only when one of the two is derived. The existing trusted-providers ConfigMap still requires it when `AUTHZ_TRUSTED_PROVIDERS` is empty.
- **`kubernetes`.** It uses `KUBERNETES_PROVIDER_ISSUER` and `KUBERNETES_PROVIDER_JWKS_URI`, which default to the addresses you gave when empty. `KUBERNETES_PROVIDER_JWKS_TOKEN_ENABLED` defaults to true and adds `jwksBearerTokenFile`.
- **Readiness realms.** `IDENTITY_PROVIDER_READINESS_REALMS` defaults to `[cloud-common]`, and a values file replaces the list whole. A `null` value falls back to the default.
- **Restart on change.** The Pod template carries `checksum/providers`, a hash of the new ConfigMap only. An upgrade that changes a provider file restarts the Pods. Changing the trusted-providers list does not, because the agent reloads that file itself.
- **Token path.** The token is a projected service-account token with no audience set, so it is one the API server accepts. It is mounted at `/var/run/secrets/tokens/kubernetes/token`. The mount path and the path in the provider file come from one helper. It shares the `projected-tokens` volume with the existing `netcracker` token when `KUBERNETES_M2M_ENABLED` is true.
- **Schema.** The schema constrains the new keys. I also added a `pattern` to `IDENTITY_PROVIDER_URL` that refuses a query, a fragment, braces and whitespace, because the chart now appends paths to it. An install that set such a value will fail on upgrade; I did not add a release note.

**Needs your review**

- **`trusted-providers` volume type.** It changed from a plain `configMap` to a `projected` volume with two ConfigMap sources. Its name, the `/etc/authz` mount, the ConfigMap, its settings and its reload behavior are the same. Without the change, a second volume mounted at `/etc/authz/providers` would sit inside a read-only mount, and I expect some runtimes to fail creating the mount point there. I could not confirm that without a cluster. A projected volume puts the files in a real `providers/` directory with only `.json` files, which `keys.ReadDir` accepts.
- **Existing tests edited.** Four assertions in `test-chart-render.sh` assumed the old Deployment text:
  - The `netcracker` projected-token check, which now reads the `netcracker/token` entry.
  - The client-credentials Secret check, which now looks for `path: netcracker/token`.
  - The session-id label count, which now accepts a double-quoted value.
  - The managed-by label count, which now accepts a double-quoted value.

**Proposed, not done**

- **Release note.** Reusing old values on upgrade (`--reuse-values`) works: the new keys fall back to their defaults, apart from the `IDENTITY_PROVIDER_URL` pattern above. A short note would cover that change.
- **Existing `check-chart.mjs` findings.** The chart has many from before this change, such as the quoted interpolations in `configmap.yaml` and `deployment.yaml`. I left them alone.
- **RBAC.** With the token on, the key request relies on the default `system:service-account-issuer-discovery` role. I noted this in `values.yaml` but did not add RBAC.
