The chart now writes both provider files and mounts them at `/etc/authz/providers`. With default values they match the ADR-0104 example files exactly. The render suite passes (180 checks), and the agent's own `keys.ReadDir` accepts the rendered files. Nothing is committed and no Go code changed.

Message for the reviewer:

---

**What changed and why**

- **New ConfigMap `<SERVICE_NAME>-providers`** (`templates/providers-configmap.yaml`) holds `identity-provider.json` and `kubernetes.json`. Both are always written, and no value can remove either.
  - **`identity-provider`** is always `type: realms` with `audience: {"mode": "ignore"}`. If the values leave `issuerTemplate` or `jwksUri` unset, the chart derives it from `IDENTITY_PROVIDER_URL`:
    - `issuerTemplate` becomes `<url>/auth/realms/{realm}`.
    - `jwksUri` becomes `<url>/auth/realms/{realm}/protocol/openid-connect/certs`.
    - A trailing slash on the URL doesn't double up.
  - **`kubernetes`** uses `https://kubernetes.default.svc.cluster.local` and `https://kubernetes.default.svc/openid/v1/jwks` unless the values set them. When the token is on, it also gets `jwksBearerTokenFile: /var/run/secrets/tokens/kubernetes/token`.
- **New value `AUTHZ_PROVIDERS`**, a map so that several values files merge key by key:
  - `identity-provider`: `issuerTemplate`, `jwksUri`, `readinessRealms`.
  - `kubernetes`: `issuer`, `jwksUri`, `jwksBearerTokenEnabled`.
  - The four URL keys default to `null`, meaning "use the chart's value". Any of them can be set alone, in any values file, and a later `null` restores the chart's value.
  - `readinessRealms` defaults to `[cloud-common]`. A list replaces it whole; `[]` or `null` waits for no realm.
  - The schema closes both objects and checks each URL with the same patterns as `api/provider-file.v1.schema.json`.
- **Why one projected volume:** `/etc/authz` is now a single projected volume holding the trusted-providers ConfigMap (whole, as before) and the provider files under `providers/`. A separate volume mounted inside a ConfigMap volume needs a mount point in a read-only volume, which is unreliable. The mount path and read-only setting are unchanged, and a projected ConfigMap still updates in place, so the reload without a restart keeps working. Only the volume's name changed, from `trusted-providers` to `authz-config`.
- **The Pod's token for the API server** is mounted at `/var/run/secrets/tokens/kubernetes/token`, following ADR-0094's layout. It shares the `projected-tokens` volume with the netcracker token when `KUBERNETES_M2M_ENABLED` is on. `jwksBearerTokenEnabled: false` drops both the token and `jwksBearerTokenFile`. `automountServiceAccountToken` stays `false`.
- **Restarts on change:** a `checksum/providers` annotation on the Pod template hashes only the provider files. A new `DEPLOYMENT_SESSION_ID` or an edit of the trusted-providers file does not restart the Pods.
- **Render-time checks:** a URL derived from `IDENTITY_PROVIDER_URL` that a provider file would refuse fails the render, naming both keys. `IDENTITY_PROVIDER_URL` is required only while a URL is still derived.
- **Comments and descriptions:** each new key's comment in `values.yaml` and its schema description say when to change it and what goes wrong otherwise. They also say the agent does not read the files yet. The `IDENTITY_PROVIDER_URL` comment and description now mention the derivation.

**Tests** (`test/scripts/test-chart-render.sh`)

- **Existing tests adjusted:** three of them assumed only one projected token or matched single-quoted label text.
- **New section** decodes the render with Helm's YAML reader and parses each file as JSON. It covers:
  - the default files, and each file checked against the provider-file schema;
  - each key overridden alone, and across two values files, plus `null` restoring the chart's value;
  - a value containing quotes, a backslash and a colon reaching the file exactly as set;
  - `readinessRealms` replaced, empty, and `null`;
  - every combination of the two tokens, including that `jwksBearerTokenFile` matches the mounted path;
  - the `/etc/authz` layout;
  - when the checksum changes and when it doesn't;
  - the render-time failures and the schema refusals.
- **The tests catch breakage:** I broke the checksum, the URL check, the `providers/` paths and the token default one at a time, and each made a test fail.
- **The agent reads the files:** a throwaway program, since deleted, ran `keys.ReadDir` on the rendered files: defaults, a trailing-slash URL with the token off and no realms, and the overrides. All passed.
- **Chart checker** (`check-chart.mjs`): no new findings.

**Proposed, not done**

1. **Mount the cluster CA.** ADR-0094 R2 puts it at `/var/run/secrets/tokens/kubernetes/ca.crt`, from ConfigMap `kube-root-ca.crt`. The https request to `kubernetes.default.svc` needs it, but the provider-file format has no member naming a CA. The wiring pull request should decide where the agent finds it.
2. **Release note:**
   - The Pod now holds a token for the API server by default. It gives no access beyond what the ServiceAccount already has; reading `/openid/v1/jwks` relies on the standard `system:service-account-issuer-discovery` binding.
   - An upgrade with `--reuse-values` keeps the old values, so the new `AUTHZ_PROVIDERS` defaults are missing: no readiness realm is written. Operators should use `--reset-then-reuse-values` instead.
3. **Older problems I did not touch:**
   - About 60 checker findings remain in the chart, mostly hand-quoted labels and names.
   - `AUTHZ_M2M_TOKEN_URL` still appends its path with plain concatenation, so a trailing slash on `IDENTITY_PROVIDER_URL` doubles it there. `authz-agent.joinURL` would fix it.
   - Running `check-chart.mjs` in CI is also worth adding.
4. **After the wiring lands:** remove the "does not read these files yet" sentences from `values.yaml` and the schema.
