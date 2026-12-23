The chart now writes `identity-provider.json` and `kubernetes.json` into a new `<service>-providers` ConfigMap on every install. Nothing is committed and no Go code is touched. `test/scripts/test-chart-render.sh` passes (171 checks). `check-chart.mjs` reports the same findings as the base commit, none new. I haven't run the Pod in a cluster, and I haven't checked the rendered JSON against the Go reader or `api/provider-file.v1.schema.json`. That check failed because `jsonschema` isn't installed. I only compared the render by eye with `api/examples/provider-file/valid/`.

## Reviewer message

**What changed**
- **`values.yaml`, `values.schema.json`:** two new closed objects.
  - `AUTHZ_IDENTITY_PROVIDER` has `issuerTemplate`, `jwksUri` and `readinessRealms` (default `[cloud-common]`).
    - Both URLs default to unset. An unset one is derived from `IDENTITY_PROVIDER_URL` (`<base>/auth/realms/{realm}[/protocol/openid-connect/certs]`) independently of the other, so overrides can come from separate values files.
    - A list in a values file replaces `readinessRealms`.
    - The audience mode is always `ignore` and has no value.
  - `AUTHZ_KUBERNETES_PROVIDER` has `issuer` and `jwksUri` with the defaults you specified, plus `jwksBearerToken` (default `true`).
  - Both objects are in the root `required`, so a `null` on them fails the render naming the key instead of dropping a provider. `IDENTITY_PROVIDER_URL` now needs an http(s) URL with no `?`, `#` or braces.
- **`templates/providers-configmap.yaml`** (new) writes both files, built in `_helpers.tpl` and joined with one `joinURL` helper. It is separate from the trusted-providers ConfigMap, so editing that list does not restart Pods.
- **`deployment.yaml`:**
  - A `checksum/providers` annotation on the Pod template restarts the Pods when a provider file changes.
  - The `trusted-providers` volume is now a `projected` volume with both ConfigMaps, still mounted at `/etc/authz` with no `subPath`. The provider files land in `/etc/authz/providers/`, which holds only the two `.json` files that `ReadDir` accepts.
  - The Pod gets a projected token at `/var/run/secrets/tokens/kubernetes/token`, with the default audience of the API server. It shares one `projected-tokens` volume with the netcracker token. `jwksBearerToken: false` removes the token, and the volume if nothing else needs it.
- **`test/scripts/test-chart-render.sh`:** new checks for the defaults, overrides across values files, each guard, the checksum, the mount and the token. I changed three old checks that assumed any `serviceAccountToken` was the M2M one, or that labels use single quotes.

**Why the volume is projected.** A second ConfigMap mounted at `/etc/authz/providers` would nest under the read-only ConfigMap mount. The kubelet's atomic writer would then delete the nested directory on the next update. The ConfigMap, its name, its content and the mount path are unchanged.

**Upgrade notes**
- The new root `required` keys break `helm upgrade --reuse-values`. Use `--reset-then-reuse-values`.
- A non-http(s) or query-bearing `IDENTITY_PROVIDER_URL` now fails the schema. It is still concatenated without the join helper in `AUTHZ_M2M_TOKEN_URL`.
- The new keys have no effect on the agent until the wiring lands.

**Proposed, not done**
- Project the cluster CA (`kube-root-ca.crt`) to `kubernetes/ca.crt`, as ADR-0094 describes. The provider file has no member for it yet.
- Switch `AUTHZ_M2M_TOKEN_URL` to `joinURL`.
- Fold the old `AUTHZ_IDP_REALMS` and `AUTHZ_TRUSTED_PROVIDERS` into the new keys once the wiring replaces the old file.
- Add a release note for the `--reuse-values` and `IDENTITY_PROVIDER_URL` points.
