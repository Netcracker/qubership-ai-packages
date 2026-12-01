**Message for the reviewer**

The chart now writes the provider files `identity-provider.json` and `kubernetes.json` into `/etc/authz/providers` in every installation. No Go code changed and nothing is committed. `test/scripts/test-chart-render.sh` passes, `helm lint` is clean, and all four resource profiles render. I did not run the rendered files through `keys.ReadDir`, because that would have needed a Go program inside the module.

**What changed**
- **New ConfigMap `<SERVICE_NAME>-providers`** (`templates/providers-configmap.yaml`), with one JSON file per provider and the schema's `$schema`.
  - **`identity-provider`:** `realms`, audience `ignore`.
    - **Derived addresses:** an empty `IDENTITY_PROVIDER.ISSUER_TEMPLATE` becomes `<IDENTITY_PROVIDER_URL>/auth/realms/{realm}`. An empty `JWKS_URI` gets `/protocol/openid-connect/certs` added to that.
    - **Overrides:** the other value can be left empty and is still derived, including when the two come from different values files.
    - **Readiness:** `READINESS_REALMS` defaults to `[cloud-common]`, and a list replaces it whole.
  - **`kubernetes`:** `single`, with the issuer and keys address from your spec (`ISSUER`, `JWKS_URI`). `BEARER_TOKEN_ENABLED` defaults to `true` and `false` drops `jwksBearerTokenFile`.
- **`values.yaml`, `values.schema.json`:** the new keys are the maps `IDENTITY_PROVIDER` and `KUBERNETES_PROVIDER`. Maps merge key by key across values files. I also added `pattern: ^[^?#]*$` to `IDENTITY_PROVIDER_URL`, so a path can follow it.
- **`deployment.yaml`:**
  - **Projected volume:** `trusted-providers` is now a projected volume still mounted at `/etc/authz`. Its first source is the old ConfigMap, whole, with its settings and name unchanged. Its second source maps the new ConfigMap to `providers/*.json`.
  - **Why projected:** a second mount at `/etc/authz/providers` inside the read-only ConfigMap mount would probably fail, so I used one volume instead.
  - **Pod restart:** the Pod template carries `checksum/providers`, a digest of the new ConfigMap only. The ConfigMap holds no secret. An upgrade that changes a provider file restarts the Pods, and a trusted-providers change still reloads without one.
  - **Kubernetes token:** `projected-tokens` now also carries a token with no audience, which is the API server's, at `kubernetes/token`. The volume and mount exist when either `KUBERNETES_M2M_ENABLED` or `BEARER_TOKEN_ENABLED` is on. One helper supplies the path to both the volume and the file.
- **`test-chart-render.sh`:**
  - **New checks:** derivation, partial overrides across two values files, empty and null readiness realms, the token toggle, the mount layout, and the checksum. One check sets a realm name with quote characters and reads it back.
  - **Adjusted checks:** four existing assertions assumed things the change broke. The new ConfigMap renders with `quote` (double quotes) instead of the old single-quote style, and the default install now has a `serviceAccountToken`. I loosened the quote-style greps and anchored the token checks on the netcracker token.

**Behaviour changes to note**
- Every default install now mounts a projected token at `/var/run/secrets/tokens/kubernetes/token`. It is a new Pod volume, so it needs a release note.
- `IDENTITY_PROVIDER_URL` stays required, because the existing trusted-providers helper still requires it. Setting both overrides does not remove that.

**Proposed, not done**
- `check-chart` still reports older findings in other templates, mostly `quoted-interpolation`. Per the skill I left those alone, and the new file and my new lines have none.
- When the wiring PR lands, drop the old trusted-providers ConfigMap and the projected first source.
- Check on a real cluster that `keys.ReadDir` accepts the projected `providers/` directory. A projected volume with sub-paths exposes `providers` as a symlink to `..data/providers`.
